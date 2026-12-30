"""Utilidades compartidas por los módulos del pipeline.

Sin rutas fijas: todo se resuelve respecto de la raíz del repositorio o de lo
declarado en config/config.yaml.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
import csv
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, NoReturn, Optional, Tuple

import yaml

# --------------------------------------------------------------------------
# Rutas y configuración
# --------------------------------------------------------------------------

def repo_root() -> Path:
    """Raíz del repositorio: el directorio que contiene config/ y workflow/."""
    here = Path(__file__).resolve().parent
    for cand in (here.parent, *here.parents):
        if (cand / "config").is_dir() and (cand / "workflow").is_dir():
            return cand
    return here.parent


def load_config(path: Optional[Path] = None) -> dict:
    """Carga la configuración y convierte las rutas en absolutas."""
    root = repo_root()
    cfg_path = Path(path) if path else root / "config" / "config.yaml"
    if not cfg_path.is_file():
        raise FileNotFoundError(f"No se encontró la configuración: {cfg_path}")
    cfg = yaml.safe_load(cfg_path.read_text())

    paths = cfg.setdefault("paths", {})
    for key, default in (("data", "data"), ("results", "results")):
        p = Path(paths.get(key, default)).expanduser()
        paths[key] = str(p if p.is_absolute() else root / p)
    cfg["_root"] = str(root)
    return cfg


def stage_dir(cfg: dict, name: str) -> Path:
    """Directorio de trabajo de una etapa, creado si no existe."""
    d = Path(cfg["paths"]["data"]) / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def die(msg: str) -> NoReturn:
    log(f"ERROR: {msg}")
    raise SystemExit(1)


# --------------------------------------------------------------------------
# Secuencias
# --------------------------------------------------------------------------

_COMPLEMENT = str.maketrans("ACGTUNacgtun", "TGCAANtgcaan")


def leer_tsv(p: Path, sep: str = "\t") -> List[dict]:
    """Las filas de un TSV como diccionarios, o una lista vacía si no está.

    Devolver [] en vez de fallar es deliberado: varios módulos leen salidas
    opcionales de otros módulos y deben poder seguir sin ellas (el 09 lee las
    del 10, el 11 y el 13, que corren después en la primera pasada). Para una
    entrada que SÍ es obligatoria, compruébalo con die() antes de llamar aquí.
    """
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter=sep))


def revcomp(seq: str) -> str:
    """Complemento reverso. Ver D01: el spacer es el reverso complementario."""
    return seq.translate(_COMPLEMENT)[::-1]


def read_fasta(path: Path) -> Dict[str, str]:
    """Lee un FASTA. La clave es el identificador hasta el primer espacio."""
    seqs: Dict[str, List[str]] = {}
    key: Optional[str] = None
    with open(path, "r", errors="ignore") as fh:
        for line in fh:
            if line.startswith(">"):
                key = line[1:].split()[0]
                if key in seqs:
                    die(f"Identificador repetido en {path}: {key}")
                seqs[key] = []
            elif key is not None:
                seqs[key].append(line.strip())
    return {k: "".join(v).upper() for k, v in seqs.items()}


def write_fasta(path: Path, seqs: Dict[str, str], width: int = 70) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        for name, seq in seqs.items():
            fh.write(f">{name}\n")
            for i in range(0, len(seq), width):
                fh.write(seq[i : i + width] + "\n")


def kmers(seq: str, k: int) -> set:
    return {seq[i : i + k] for i in range(len(seq) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


# --------------------------------------------------------------------------
# Marco de lectura abierto (código genético 11)
# --------------------------------------------------------------------------

START_CODONS = {"ATG", "GTG", "TTG"}
STOP_CODONS = {"TAA", "TAG", "TGA"}


@dataclass
class OrfCheck:
    """Resultado de validar un marco de lectura."""

    complete: bool
    reasons: List[str] = field(default_factory=list)


def check_orf(seq: str) -> OrfCheck:
    """Valida un CDS bajo el código genético 11 (bacterias).

    Un CDS completo empieza con ATG, GTG o TTG, termina en codón de parada, es
    múltiplo de tres y no contiene paradas internas.
    """
    reasons: List[str] = []
    if len(seq) < 6:
        return OrfCheck(False, ["demasiado corto"])
    if len(seq) % 3:
        reasons.append(f"longitud no múltiplo de 3 ({len(seq)})")
    if seq[:3] not in START_CODONS:
        reasons.append(f"codón de inicio inesperado: {seq[:3]}")
    if seq[-3:] not in STOP_CODONS:
        reasons.append(f"sin codón de parada final: {seq[-3:]}")
    internal = [
        i // 3 + 1
        for i in range(0, len(seq) - 3, 3)
        if seq[i : i + 3] in STOP_CODONS
    ]
    if internal:
        reasons.append(f"parada interna en el codón {internal[0]}")
    return OrfCheck(not reasons, reasons)


# --------------------------------------------------------------------------
# GFF
# --------------------------------------------------------------------------

@dataclass
class Feature:
    seqid: str
    kind: str
    start: int  # 1-based, inclusivo
    end: int
    strand: str
    attrs: Dict[str, str]
    source: str = "gene"  # "gene" si vino del atributo gene=, "product" si de un alias

    @property
    def gene(self) -> str:
        return self.attrs.get("gene", "")

    @property
    def product(self) -> str:
        return self.attrs.get("product", "")

    @property
    def is_pseudo(self) -> bool:
        return self.attrs.get("pseudo", "").lower() == "true"

    @property
    def is_partial(self) -> bool:
        return self.attrs.get("partial", "").lower() == "true"


def parse_gff(path: Path, kinds: Iterable[str] = ("CDS",)) -> Iterator[Feature]:
    """Recorre un GFF y entrega las características de los tipos pedidos."""
    wanted = set(kinds)
    with open(path, "r", errors="ignore") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9 or parts[2] not in wanted:
                continue
            attrs = {}
            for item in parts[8].split(";"):
                if "=" in item:
                    k, v = item.split("=", 1)
                    attrs[k] = v
            yield Feature(parts[0], parts[2], int(parts[3]), int(parts[4]), parts[6], attrs)


def extract(seqs: Dict[str, str], feat: Feature) -> str:
    """Extrae la secuencia de una característica, en el sentido del gen."""
    contig = seqs.get(feat.seqid)
    if contig is None:
        die(f"El GFF menciona el contig {feat.seqid}, ausente del FASTA")
    sub = contig[feat.start - 1 : feat.end]
    return revcomp(sub) if feat.strand == "-" else sub


# --------------------------------------------------------------------------
# Ensamblados en disco
# --------------------------------------------------------------------------

@dataclass
class Assembly:
    accession: str
    fna: Path
    gff: Path

    def sequences(self) -> Dict[str, str]:
        return read_fasta(self.fna)


def find_assemblies(root: Path) -> Dict[str, Assembly]:
    """Busca ensamblados de NCBI bajo un directorio.

    Espera la disposición de `datasets download`: .../data/<accession>/ con un
    *_genomic.fna y un genomic.gff. Solo devuelve los que tienen ambos.
    """
    found: Dict[str, Assembly] = {}
    for d in sorted(root.rglob("ncbi_dataset/data/GC*")):
        if not d.is_dir():
            continue
        fna = next(iter(sorted(d.glob("*_genomic.fna"))), None)
        gff = d / "genomic.gff"
        if fna is None or not gff.is_file():
            continue
        found.setdefault(d.name, Assembly(d.name, fna, gff))
    return found


def find_genes(
    gff: Path, wanted: Dict[str, List[str]], kinds: Iterable[str] = ("CDS",)
) -> Dict[str, List[Feature]]:
    """Localiza los CDS de los genes pedidos en un GFF.

    `wanted` asocia el nombre del gen con alias de su producto. Se busca primero
    por el atributo `gene`, que es inequívoco; los alias de producto solo se
    usan para los genes que no aparecieron por nombre, porque son más laxos y
    pueden coincidir con otras entradas.
    """
    by_name: Dict[str, List[Feature]] = {g: [] for g in wanted}
    leftovers: List[Feature] = []
    lowered = {g.lower(): g for g in wanted}

    for feat in parse_gff(gff, kinds):
        gene = feat.gene.lower()
        if gene in lowered:
            by_name[lowered[gene]].append(feat)
        elif feat.product:
            leftovers.append(feat)

    for gene, aliases in wanted.items():
        if by_name[gene] or not aliases:
            continue
        pats = [a.lower() for a in aliases]
        hits = [f for f in leftovers if any(p in f.product.lower() for p in pats)]
        for f in hits:
            f.source = "product"
        by_name[gene] = hits

    return by_name


def containment(seq: str, refs: List[set], k: int = 21) -> float:
    """Fracción de los k-meros de `seq` presentes en alguna referencia.

    Más tolerante que Jaccard ante diferencias de longitud, que son habituales
    entre alelos del mismo gen.
    """
    kk = kmers(seq, k)
    if not kk or not refs:
        return 0.0
    return max(len(kk & r) / len(kk) for r in refs)


def gene_profile(
    asm: "Assembly",
    wanted: Dict[str, List[str]],
    refs: Optional[Dict[str, List[set]]] = None,
    min_containment: float = 0.0,
    k: int = 21,
) -> dict:
    """Extrae los genes pedidos de un ensamblado, leyéndolo una sola vez.

    No relee el genoma completo para cada gen. Cuando un
    gen aparece más de una vez se toma la copia más larga.

    Si se pasan referencias, los candidatos hallados por alias de producto se
    validan por identidad antes de aceptarse (D09). Los hallados por el atributo
    `gene` no se filtran: esa anotación es curada, y un alelo muy divergente
    pero legítimo no debe perderse.
    """
    seqs = asm.sequences()
    feats = find_genes(asm.gff, wanted)
    out: dict = {"genes": {}, "pseudo": {}, "partial": {}, "feature": {},
                 "source": {}, "rejected": {}, "rejected_seq": {}}
    for gene, found in feats.items():
        if not found:
            continue
        best = max(found, key=lambda f: f.end - f.start)
        seq = extract(seqs, best)
        if best.source == "product" and refs is not None and min_containment > 0:
            score = containment(seq, refs.get(gene, []), k)
            if score < min_containment:
                out["rejected"][gene] = (best.product, score, len(seq))
                out["rejected_seq"][gene] = seq
                continue
        out["genes"][gene] = seq
        out["pseudo"][gene] = best.is_pseudo
        out["partial"][gene] = best.is_partial
        out["feature"][gene] = best
        out["source"][gene] = best.source
    return out


def mismatches(a: str, b: str) -> int:
    """Número de posiciones distintas entre dos secuencias del mismo largo."""
    if len(a) != len(b):
        raise ValueError("Las secuencias deben tener el mismo largo")
    return sum(1 for x, y in zip(a, b, strict=True) if x != y)


def best_match(probe: str, target: str) -> Tuple[int, int]:
    """Mejor alineamiento sin huecos de `probe` dentro de `target`.

    Devuelve (desajustes, posición base 1). Si `probe` no cabe, (len(probe), -1).
    """
    n, m = len(probe), len(target)
    if n > m:
        return n, -1
    exact = target.find(probe)
    if exact >= 0:
        return 0, exact + 1
    best, where = n, -1
    for i in range(m - n + 1):
        d = 0
        for x, y in zip(probe, target[i:i + n], strict=True):
            if x != y:
                d += 1
                if d >= best:
                    break
        if d < best:
            best, where = d, i + 1
            if best == 0:
                break
    return best, where


def sondas_del_panel(data: Path) -> Dict[str, Dict[str, str]]:
    """Del panel: por gen, el sitio del crRNA y un partidor, en DNA."""
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    sint = list(csv.DictReader(open(f_sint), delimiter="\t"))
    cfg = load_config()
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    t7 = cfg["oligos"].get("t7_promoter", "TAATACGACTCACTATAG").upper()

    sondas: Dict[str, Dict[str, str]] = {}
    for r in sint:
        gen = r["gen"]
        seq = r["secuencia"].upper().replace("U", "T")
        d = sondas.setdefault(gen, {})
        if r.get("tipo") == "crRNA":
            # El spacer es el complemento reverso del sitio en el RNA, de modo
            # que el sitio tal cual está en el genoma es su revcomp.
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            d["sitio"] = revcomp(spacer)
        elif r.get("tipo") == "crRNA_canal2":
            # Segundo canal: su propio amplicón y sus propios partidores, así
            # que se mide como una sonda aparte del gen, no como cóctel. Sin
            # esto el módulo volvería a medir un panel que no es el que se
            # sintetiza, que es el error de D48 (D50).
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            sondas[f"{gen}:canal2"] = {"sitio": revcomp(spacer)}
        elif r.get("tipo") == "partidor_fw_T7_canal2":
            sondas.setdefault(f"{gen}:canal2", {})["partidor"] = (
                seq.split(t7)[-1] if t7 in seq else seq)
        elif r.get("tipo") == "partidor_rv_canal2":
            sondas.setdefault(f"{gen}:canal2", {})["partidor_rv"] = seq
        elif r.get("tipo") == "crrna_coctel":
            # El segundo crRNA del cóctel, aparte. Se mide junto al primero para
            # saber qué añade de verdad a esta escala, sin mezclarlo con él: la
            # cobertura del panel que se sintetiza es la de los dos juntos, pero
            # conviene ver cuánto pone cada uno (D48).
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            d.setdefault("sitios_coctel", []).append(revcomp(spacer))
        elif r.get("tipo") == "partidor_fw_T7":
            d["partidor"] = seq.split(t7)[-1] if t7 in seq else seq
        elif r.get("tipo") == "partidor_rv":
            # Hace falta también el reverso: un amplicón necesita los dos, y
            # con uno solo se declaraba presente un gen que no está (D46).
            d["partidor_rv"] = seq
    return sondas


def busca(texto: str, sonda: str) -> bool:
    return sonda in texto or revcomp(sonda) in texto

def escribir_si_cambia(ruta: Path, texto: str) -> bool:
    """Escribe `texto` en `ruta` solo si difiere de lo que ya hay.

    Los informes de docs/ están versionados y tres módulos los regeneran, así que
    cada corrida los marcaba como modificados aunque el contenido fuera idéntico.
    Con dos máquinas eso hace fallar `git pull` en cada vuelta, por un cambio que
    no es un cambio. Devuelve True si tocó el fichero (D123).
    """
    ruta = Path(ruta)
    if ruta.is_file() and ruta.read_text() == texto:
        return False
    ruta.write_text(texto)
    return True

