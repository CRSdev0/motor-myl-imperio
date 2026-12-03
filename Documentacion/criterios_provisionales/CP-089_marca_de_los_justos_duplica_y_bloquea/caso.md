# CP-089 — Marca de los Justos: la ganancia de Fuerza por efecto se duplica (máx. 4) y toda otra modificación por efecto se bloquea (#057), F4 D.FUERZA / ECL-010 E.MARCAJUSTOS

Versión documental: **2026-10-31**. Procedencia: Especialista Claude (sub agente de IA; [ECL-010](../especialista_claude/ECL-010_dudas_catalogo_f4.md), E.MARCAJUSTOS) adoptado provisionalmente por el director el 2026-10-07 por delegación del usuario ([F4_adopciones](../../jugabilidad/F4_adopciones.md)). Confianza del Especialista: **baja** en la exclusión de las continuas, media en el resto. Interpretación de IA; no ruling oficial.

## Escenario

P0 juega #057 Marca de los Justos («Este turno, cada vez que un Aliado fuera a ganar Fuerza en vez de eso gana el doble, hasta un máximo de 4 de Fuerza por vez. No puede modificar su Fuerza de otra forma este turno»). Después, en el mismo turno, un efecto (de cualquiera de los dos jugadores) hace que un Aliado gane o pierda Fuerza.

## DAR literal citado

- `08_glosario.md` (Fuerza): la Fuerza de un Aliado en juego es la suma de su Fuerza base y los modificadores de Fuerza, positivos o negativos.
- `07_habilidades.md` 7.5: los efectos que modifican la Fuerza de los Aliados sin indicar duración son siempre por el turno.
- `08_glosario.md` (reemplazo): un efecto que reemplaza una acción por otra («en vez de eso») la sustituye; los reemplazos no se acumulan.
- `07_habilidades.md` 7.2/7.3: las habilidades continuas no se «usan» en un instante; no producen sucesos de ganar Fuerza.

## Interpretación adoptada (criterio aportado por el Especialista y adoptado por el director; no es literal del DAR)

1. Con una Marca resuelta este turno, **toda ganancia de Fuerza producida por un efecto** (Talismanes, activadas y disparadas, «por el turno» o «permanentemente») se convierte en `min(2·X, 4)`: +1 pasa a +2, +2 a +4, +3 y +5 a +4.
2. **Toda otra modificación de Fuerza por efecto queda bloqueada** durante ese turno: pérdidas («pierde X»), fijaciones e igualaciones.
3. Alcanza a todos los Aliados, de ambos jugadores, también a los que entren después en ese turno.
4. **Las continuas (auras) no se duplican ni se bloquean** (confianza baja): siguen aplicándose como siempre.
5. Dos Marcas en el mismo turno no se acumulan.
6. El reemplazo es obligatorio.

## Contrato técnico

Verbo `marca_justos` (programa del Talismán) → `GameState.marca_justos_turno = turno` (rige solo mientras `turno` coincida; sin limpieza). Todo cambio de Fuerza por efecto pasa por `efectos._aplicar_modificar_fuerza` (verbo `modificar_fuerza`), que llama a `efectos._delta_con_marca`: ganancia → `min(2X, 4)`; otro cambio → bloqueado (evento `fuerza_bloqueada_marca_justos`). La Fuerza efectiva (`Game.fuerza_efectiva`) sigue sumando las auras sin cambios. Aviso `CP-089` (solo auditoría, `destinatarios=()`) **una vez por modificación cuyo resultado cambia por la Marca** (duplicada con resultado distinto o bloqueada); nunca desde consultas ni cuando el resultado coincide con el que habría sin Marca (p. ej. +4).

## Ruta y pruebas

`tests/test_modificar_fuerza.py::MarcaDeLosJustos` (duplicar, tope 4, permanentes, bloqueo de pérdidas, dos Marcas, ambos jugadores y Aliados posteriores, solo el turno, continuas intactas, emisión y audiencia del aviso) y `tests/test_cartas_oleada3_fuerza.py::Marca057`. Registro: [F4_oleada3_fuerza](../../jugabilidad/F4_oleada3_fuerza.md).

## Dudas abiertas

- Exclusión de las continuas (confianza baja del Especialista): si el usuario decide que las auras también se duplican o se bloquean, cambia el punto único `Game.fuerza_efectiva`.
- No hay hoy otro efecto que fije o iguale la Fuerza («tenga Fuerza 0», #125): cuando exista deberá pasar por `_delta_con_marca` para quedar bloqueado.
