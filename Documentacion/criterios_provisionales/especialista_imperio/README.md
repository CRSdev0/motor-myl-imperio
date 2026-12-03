# Registro del Especialista Imperio (EIM)

El **Especialista Imperio** es un sub agente de IA que resuelve dudas reglamentarias del
proyecto. Su definición está en
[`.claude/agents/especialista-imperio.md`](../../../.claude/agents/especialista-imperio.md).
Sus dictámenes son **interpretaciones de IA, no rulings oficiales**: no se les atribuye
verificación oficial, igual que a los informes de los Especialistas A (Gemini), C (GPT) y
Claude (ECL).

**Formato del juego.** El proyecto simula *Mitos y Leyendas* en **formato IMPERIO**,
edición *Ángeles y Demonios: Vigilantes*. No se mezcla con Primera Era, Primer Bloque,
Crónicas, Nueva Era ni Furia Extendido; los precedentes de esos formatos solo valen
rotulados como «PRECEDENTE HISTÓRICO — NO CONFIRMADO PARA IMPERIO».

## Por qué existe un segundo especialista

- El índice ECL llega a **ECL-030** y su carpeta es el registro histórico del especialista
  anterior. Este registro nace separado para no reescribir ese historial.
- El encargo es explícito: **no inventar**. El rol fija jerarquía de fuentes de Imperio,
  estados de certeza obligatorios y la obligación de declarar «NO DETERMINADO» cuando no
  haya texto.

## Ciclo de un dictamen

1. **EIM-NNN.** Cada consulta produce `EIM-NNN_<tema>.md`, escrito íntegro, y **no se
   corrige después**: las rectificaciones van en un EIM nuevo o en la ficha CP.
2. **Adopción.** El director adopta provisionalmente por delegación del usuario. Si el
   dictamen contradice un criterio adoptado, tiene confianza baja o pide una decisión
   estructural, **se eleva al usuario** antes de implementar.
3. **Canonización.** Cuando la interpretación se aplica en una resolución efectiva del
   motor, recibe un ID **CP** canónico: ficha `CP-NNN_<tema>/caso.md`, fila en la
   [matriz maestra](../matriz_integracion_avisos_maestro.md), actualización del validador
   y aviso `criterio_provisional_aplicado` (`solo_auditoria=True`). El código y los tests
   que la aplican citan el CP.

Un dictamen sin adoptar **no se implementa**.

## Reglas de convivencia con ECL

- ECL y EIM no se sustituyen entre sí por antigüedad: manda la adopción más reciente
  registrada en `F1/F3/F4_adopciones.md`.
- Si un EIM contradice un ECL ya adoptado, el EIM debe decirlo en su sección
  «Criterios del proyecto relacionados» y **no** implementar nada por su cuenta.
- La numeración **no se comparte**: `ECL-031` y `EIM-001` son dictámenes distintos.

## Índice

| EIM | Consulta | Tema | Certeza | Estado | CP |
| --- | --- | --- | --- | --- | --- |
| [EIM-001](EIM-001_dano_de_combate.md) | D.DANO (oleada 3 de F4) | Daño y su modificación: doble daño (#033), Aliados bloqueados (#077), escudo de turno (#218), supresión por duración (#149, #297) | Media (alta en Q2–Q4) | **Adoptado (2026-11-02)** con los 6 defaults conservadores; ver [F4_adopciones](../../jugabilidad/F4_adopciones.md) | — (pendiente de implementar) |

## Cómo se pide un dictamen

El director entrega al especialista, en el mismo mensaje: (1) la ruta de su definición,
(2) las preguntas numeradas, (3) el número que le asigna, (4) los textos literales de las
cartas implicadas si ya los tiene. El especialista no busca reglas fuera de las fuentes
listadas y no decide nada: solo dictamina.
