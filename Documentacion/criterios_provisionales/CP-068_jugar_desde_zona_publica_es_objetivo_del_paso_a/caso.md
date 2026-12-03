# CP-068 — La carta que un efecto juega desde una zona pública es un objetivo del Paso A, F3 ECL-021

Versión documental: **2026-10-12**. Procedencia: Especialista Claude (ECL-021, Q1 (media-alta)); decidido por el usuario (2026-10-12) ([ECL-021](../especialista_claude/ECL-021_jugar_sin_coste.md)); adoptado el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Criterio aportado por el usuario; interpretación de IA, no ruling oficial.

## Escenario

#094 Juramento: «Juega un Aliado de coste 2 o menos desde un Cementerio sin pagar su coste». ¿La carta se elige en el Paso A o en el E?

## DAR literal citado

- `08_glosario.md:67-70`: buscar en zona pública «requiere hacer objetivo a la carta que se seleccionará».
- `08_glosario.md:377-386`: es Objetivo lo elegido entre opciones, incluso si es la única.
- `08_glosario.md:646-651`: cambiar de zona una carta fuera del juego se resuelve en la medida de lo posible aunque haga objetivo en el Paso A.
- `06_jugar_cartas.md:10-12` y `07_habilidades.md:46-53`: objetivos en el Paso A; umbral del 0 %.

## Decisión adoptada

Desde un Cementerio o el Destierro la carta es un objetivo (ranura `jugable` de `objetivos_declaracion`): candidatas = cartas de la zona que cumplen el filtro y que el efecto PUEDE jugar ahora (consulta pura `puede_jugar_por_efecto`); se elige en el Paso A, es pública en el D y en el E se revalida (misma copia y zona, filtro, interactuable, jugable ahora). Si falla, esa parte no se aplica y no se cobra nada (CP-041). Aplican el umbral del 0 % y la excepción «fuera del juego» de ECL-019 Q1. Desde la Mano no hay objetivo (ECL-007 Q1).

## Contrato técnico

- Ranura `{"clase": "carta", "zonas": ["cementerio"], "jugable": {"sin_coste": bool}}` y paso `{"v": "jugar", "params": {"carta": {"ref": clave}, "sin_coste": bool}}` (Talismanes, activadas, disparadas y modos).
- `Game._candidatas_ranura_talisman` filtra con `_ranura_jugable_ok`; `efectos._aplicar_jugar_con_objetivo` revalida y llama al verbo `jugar` con `objetivo`.

## Emisor y audiencia

`efectos._aplicar_jugar_con_objetivo`, una vez por objetivo que se juega en el Paso E. Escenario `JUGAR-DESDE-ZONA-PUBLICA-ES-OBJETIVO-DEL-PASO-A`; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas. Una vez por aplicación efectiva.

## Pruebas

tests.test_ecl021; tests.test_cartas_F3_jugar. Registro: [F3_ecl021.md](../../jugabilidad/F3_ecl021.md).
