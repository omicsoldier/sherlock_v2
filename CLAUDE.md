# Instrucciones del repositorio

## Qué es esto

Pipeline de diseño de crRNA y partidores RT-RPA para detectar *C. difficile*
toxigénico con CRISPR-Cas13a. Reescritura del pipeline anterior, que produjo
diseños inválidos.

## Reglas

**Este repositorio es público.** No subir genomas, resultados, diseños de oligos,
datos clínicos, nombres de pacientes ni documentos del proyecto. Solo código y
documentación.

**Cada decisión de diseño se registra en `docs/DECISIONS.md`** con contexto,
evidencia y referencia bibliográfica verificada. No citar de memoria: comprobar la
referencia antes de escribirla, y guardar su DOI en `docs/REFERENCES.md`.

**Cada módulo valida su salida.** Las dos verificaciones que el v1 no hacía y que
invalidaron sus diseños son obligatorias:
1. El spacer debe hibridar en antisentido contra el CDS blanco.
2. El spacer debe quedar contenido entre sus partidores, sin solaparlos.
Un fallo detiene la ejecución; no se reporta como advertencia.

**Sin rutas absolutas** a una máquina concreta. Todo relativo a la raíz del
repositorio o configurable.

## Entornos

`sherlock` para alineamiento y estructura, `adapt` para el diseño de guías
(Python 3.8, aislado), `rpa` para partidores. Definidos en `env/`.
