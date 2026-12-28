#!/usr/bin/env python3
"""Módulo 03 — Extracción y validación de los CDS blanco.

Extrae de cada ensamblado los genes declarados en la configuración, verifica su
marco de lectura con el código genético 11 y lo contrasta con la anotación del
GFF. Las secuencias que no superan la verificación quedan fuera del conjunto de
diseño, pero se registran en el informe con el motivo.

No se dan por completos los marcos de lectura sin
comprobarlos y releía el genoma una vez por cada gen.

En *tcdC* la verificación no excluye nada: en RT027 el marco interrumpido es
precisamente la señal que se busca (ver D05).

Uso:
    python workflow/03_extract_cds.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (Assembly, check_orf, die, find_assemblies, gene_profile,
                    kmers, load_config, log, stage_dir, write_fasta)


def read_typing(path: Path) -> Dict[str, str]:
    """Clado asignado por el módulo 02, para etiquetar cada secuencia."""
    if not path.is_file():
        die(f"Falta la tipificación del módulo 02: {path}. Ejecútalo primero.")
    with open(path, newline="") as fh:
        return {r["accession"]: r["clade"] for r in csv.DictReader(fh, delimiter="\t")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "03_cds")

    genes_cfg = cfg["genes"]
    wanted = {g: v.get("product_aliases", []) for g, v in genes_cfg.items()}
    clade_of = read_typing(data / "02_typing" / "typing.tsv")

    assemblies: Dict[str, Assembly] = {}
    for sub in ("filtered", "chilean", "anchors"):
        assemblies.update(find_assemblies(data / "01_download" / sub))
    log(f"Ensamblados: {len(assemblies)}")

    # Referencias de identidad (D09): se toman de las anclas por su nombre de
    # gen, sin alias, para que sirvan de patrón limpio.
    ident = cfg.get("identity", {})
    k = int(ident.get("kmer_size", 21))
    min_cont = float(ident.get("min_containment", 0.0))
    refs: Dict[str, List[set]] = {}
    for acc in cfg["typing"]["clade_refs"].values():
        asm = assemblies.get(acc)
        if asm is None:
            die(f"Falta la referencia {acc}, necesaria para validar identidad.")
        for gene, seq in gene_profile(asm, {g: [] for g in wanted})["genes"].items():
            refs.setdefault(gene, []).append(kmers(seq, k))
    log(f"Referencias de identidad: {len(refs)} genes, umbral {min_cont}")

    kept: Dict[str, Dict[str, str]] = defaultdict(dict)
    report: List[dict] = []
    rechazadas: Dict[str, Dict[str, str]] = {}
    tally: Counter = Counter()

    for i, (acc, asm) in enumerate(sorted(assemblies.items()), 1):
        if i % 50 == 0:
            log(f"  {i}/{len(assemblies)}")
        prof = gene_profile(asm, wanted, refs, min_cont, k)
        clade = clade_of.get(acc, "sin_tipificar")

        for gene, meta in genes_cfg.items():
            seq = prof["genes"].get(gene)
            if not seq:
                rej = prof["rejected"].get(gene)
                if not rej:
                    motivo = "no anotado"
                else:
                    # Distinguir un pseudogén de un gen distinto. No es lo
                    # mismo: un fragmento corto que comparte secuencia con la
                    # referencia es el gen degenerado, lo que en el CdtLoc
                    # está descrito —hay cepas que llevan pseudogenes de cdtAB
                    # (Carter et al. 2007, doi:10.1128/JB.00731-07)—, mientras
                    # que una secuencia de longitud normal y sin homología es
                    # otro gen al que la anotación dio el mismo producto.
                    # Decir "descartado por identidad" a las dos cosas hace
                    # pensar que se perdió un gen válido.
                    ref_lens = [len(x) for x in refs.get(gene, [])] or [0]
                    ref_len = max(ref_lens)
                    frac = (rej[2] / ref_len) if ref_len else 0
                    if frac < 0.60 and rej[1] >= 0.20:
                        motivo = (f"fragmento del gen, probable pseudogén: "
                                  f"{rej[2]} nt frente a {ref_len} de la "
                                  f"referencia ({frac*100:.0f} %), "
                                  f"identidad {rej[1]:.2f}: {rej[0]}")
                    else:
                        motivo = (f"otro gen con el mismo producto anotado "
                                  f"(identidad {rej[1]:.2f}, {rej[2]} nt): "
                                  f"{rej[0]}")
                report.append({"accession": acc, "clade": clade, "gene": gene,
                               "length": 0, "orf_completo": "", "anotado_pseudo": "",
                               "incluido": "no", "motivo": motivo})
                tally[(gene, "rechazado" if rej else "no anotado")] += 1
                # La secuencia de lo rechazado se guarda aparte en vez de
                # tirarse. Un fragmento de cdtA que comparte secuencia con la
                # referencia es el gen degenerado, y si un sitio del panel cae
                # dentro de lo que queda, el ensayo daría toxina binaria
                # positiva en una cepa que no la produce. Eso no se puede medir
                # sobre una secuencia que no se conservó (D95).
                if rej and prof["rejected_seq"].get(gene):
                    rechazadas.setdefault(gene, {})[acc] = prof["rejected_seq"][gene]
                continue

            orf = check_orf(seq)
            pseudo = prof["pseudo"].get(gene, False)
            partial = prof["partial"].get(gene, False)
            require = bool(meta.get("require_orf", True))

            reasons: List[str] = []
            if partial:
                reasons.append("anotado como parcial")
            if not orf.complete:
                reasons.append("; ".join(orf.reasons))
            # Discrepancia entre la anotación y la secuencia: se registra
            # siempre, porque indica un problema del ensamblado o de la
            # anotación, no del diseño.
            if pseudo and orf.complete:
                reasons.append("anotado pseudo pero el marco está intacto")
            if not pseudo and not orf.complete:
                reasons.append("marco interrumpido sin anotación de pseudo")

            include = True
            if require and (not orf.complete or partial):
                include = False
            if include:
                kept[gene][f"{acc}|{clade}"] = seq

            motivo = "; ".join(r for r in reasons if r)
            report.append({
                "accession": acc, "clade": clade, "gene": gene,
                "length": len(seq),
                "orf_completo": "si" if orf.complete else "no",
                "anotado_pseudo": "si" if pseudo else "no",
                "incluido": "si" if include else "no",
                "motivo": motivo,
            })
            tally[(gene, "incluido" if include else "excluido")] += 1

    for gene, seqs in kept.items():
        if seqs:
            write_fasta(out / f"{gene}.fasta", seqs)

    rep = out / "cds_report.tsv"
    with open(rep, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=[
            "accession", "clade", "gene", "length", "orf_completo",
            "anotado_pseudo", "incluido", "motivo"])
        w.writeheader()
        w.writerows(report)


    # Lo rechazado, por si hace falta medirlo: el módulo 39 lo usa para ver si
    # algún sitio del panel sobrevive en los pseudogenes de cdtAB.
    # En un subdirectorio, no junto a los genes. Mezclados, cualquier módulo que
    # recorra 03_cds/*.fasta los toma por genes: el 19 reportó «cdtA /
    # cdtA.rechazados, 93.7 % de identidad» como si fuera un parálogo, y el 21
    # midió la ortogonalidad del cóctel contra ellos. El defecto no estaba en
    # esos módulos sino en meter dos clases de fichero en una carpeta (D118).
    rech_dir = out / "rechazados"
    # Y se barren los de la versión anterior, que los dejaba sueltos aquí. Sin
    # esto el arreglo solo vale para una instalación nueva: en una que ya había
    # corrido, los ficheros viejos siguen en el directorio de genes y el módulo
    # 19 sigue reportando su falso parálogo. Verificar tras borrarlos a mano fue
    # verificar el caso que no era (D118).
    for viejo in out.glob("*.rechazados.fasta"):
        viejo.unlink()
    for gene, seqs in sorted(rechazadas.items()):
        if seqs:
            rech_dir.mkdir(parents=True, exist_ok=True)
            write_fasta(rech_dir / f"{gene}.fasta", seqs)
    if rechazadas:
        log(f"  secuencias rechazadas en {rech_dir.name}/: "
            f"{', '.join(f'{g} ({len(v)})' for g, v in sorted(rechazadas.items()))}")
    log(f"\nInforme: {rep}")
    log(f"\n{'gen':<8}{'rol':<9}{'incluidos':>10}{'excluidos':>11}"
        f"{'no anotado':>12}{'mal id.':>9}")
    for gene, meta in genes_cfg.items():
        log(f"{gene:<8}{meta.get('role',''):<9}"
            f"{tally[(gene,'incluido')]:>10}{tally[(gene,'excluido')]:>11}"
            f"{tally[(gene,'no anotado')]:>12}{tally[(gene,'rechazado')]:>9}")

    discrep = [r for r in report if "sin anotación de pseudo" in r["motivo"]
               or "marco está intacto" in r["motivo"]]
    if discrep:
        log(f"\nDiscrepancias entre anotación y secuencia: {len(discrep)}"
            f" (detalle en el informe)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
