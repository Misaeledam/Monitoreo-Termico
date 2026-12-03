# Especificaciones para el uso de IA

El código de este repositorio se escribió con asistencia de IA generativa: Claude (Anthropic),
de la familia Claude Opus, usado desde claude.ai. El uso está declarado en la Tabla 2 del documento
del Proyecto de Grado. Estas son las reglas que se le dieron a la IA en cada pedido.

## Context Spec

- La IA actúa como asistente de codificación del servicio de monitoreo.
- Conoce la arquitectura modular (adquisición, análisis, clasificación, persistencia,
  notificación y publicación), el stack aprobado (Python 3.11, SQLite, Flask, Net-SNMP) y las
  reglas de negocio RN-01 a RN-15.

## Boundary Spec

- No modifica los umbrales normativos, la lógica de histéresis ni el árbol de OID sin
  revisión del autor.
- No agrega dependencias que no estén aprobadas.
- No pone credenciales, tokens ni claves en el código ni en el repositorio.

## Quality Spec

- El código respeta Ruff y la nomenclatura PEP 8.
- Maneja de forma explícita las excepciones de lectura del bus I²C.
- Antes de integrarse, pasa las pruebas de los cálculos de ΔT, punto de rocío y tasa de
  variación, y el check automático completo (Ruff, pytest y pip-audit).

## Validación humana

El autor revisa el código, decide el diseño y ejecuta las pruebas. Ningún cambio llega a
`main` sin pasar por un pull request con el check automático en verde.
