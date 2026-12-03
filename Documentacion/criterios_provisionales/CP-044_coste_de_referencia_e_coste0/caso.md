# CP-044 — E.COSTE0: un Oro no tiene coste; en juego, el coste es el impreso más los modificadores continuos (F4 / ECL-010 y ECL-012 Q8)

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-010](../especialista_claude/ECL-010_dudas_catalogo_f4.md), E.COSTE0; [ECL-012](../especialista_claude/ECL-012_dudas_oleada1.md), Q8); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media.

## Escenario

Un efecto elige cartas con un filtro de coste («de coste 2 o menos», «de coste 0»): Barajar o Destruir en juego (#188 Hacha de Seth, #233 Miguel Grau), Desterrar, o los costes de Barajar/Desterrar. Dos situaciones cambian el resultado respecto del coste impreso de la base:

1. **Un Oro no tiene coste.** La base lista 24 Oros con coste «0» (por ejemplo #190, #215, #224) y 29 sin coste. Con E.COSTE0 ningún Oro coincide con «coste 2 o menos» ni con «coste 0», aunque la base diga 0.
2. **Cartas en juego con modificadores.** Con un modificador continuo de coste (#013 Asmodeus: «Tus cartas en juego aumentan su coste en un Oro») un Aliado de coste impreso 2 cuenta como coste 3 y deja de ser «de coste 2 o menos».

## DAR literal citado

- Glosario, «Coste» (`08_glosario.md:145-186`): el coste de una carta lo da su caja de coste y los efectos lo modifican; los Oros se ponen en juego y no se juegan (`03_tipos_de_carta.md:24-28`).
- Glosario, «Afectar» (`08_glosario.md:14-15`): sin zonas expresas, el alcance es solo cartas en juego.
- El DAR no dice qué «coste» tiene un Oro ni si el coste en juego incluye los modificadores continuos; es la interpretación del dictamen.

## Decisión adoptada

1. **Oro sin coste.** Para los filtros de coste de los verbos que usan `Game.def_filtrable` (Barajar, Desterrar y Destruir en juego, y los costes de acción) un Oro tiene `coste_oro = None`, tenga o no «0» en la base.
2. **Coste en juego.** Una carta en juego se evalúa con su coste impreso más los modificadores continuos (`modcoste.coste_en_juego`, con `prohibe_reducir_costes`). Fuera de juego es el impreso.
3. **Para anular** se usa el coste B1 de la jugada (ECL-005 Q13); no cambia.

## Contrato técnico

- `modcoste.def_filtrable` devuelve la definición con el coste de referencia; `modcoste.coste_en_juego` devuelve `None` para un Oro.
- `Game.pasa_filtro_coste(filtro, carta, contexto)` aplica el filtro con ese coste. Si hay una resolución efectiva en curso (`Game._coste0_registro` es una lista) y el resultado difiere del que daría el coste impreso, lo anota.
- `efectos.aplicar` abre ese registro alrededor de cada verbo y, si quedó alguna divergencia, emite CP-044. Fuera de `aplicar` el registro es `None`: las consultas (`acciones_legales`, `puede_pagar_accion`, `puede_*`) no escriben nada.

## Emisor y audiencia

`efectos._emitir_cp044`, una vez por verbo resuelto en el que E.COSTE0 cambió el resultado del filtro. Escenario `COSTE-DE-REFERENCIA-ORO-SIN-COSTE-Y-COSTE-EN-JUEGO`; `destinatarios=()`, `solo_auditoria=True`. Nada oculto se infiere. No se emite desde consultas, ni cuando el coste de referencia coincide con el impreso en el resultado del filtro.

## Pruebas

`tests/test_ecl012_adopciones.py` (`Coste0Cp044`): un Oro de coste «0» en la base no entra en «coste 2 o menos» y emite una vez; Asmodeus saca a un Aliado de coste 2 y emite; sin divergencia no emite; las consultas no emiten ni dejan rastro; `coste_en_juego` y `def_filtrable` de un Oro son `None`. `tests/test_cartas_ecl012.py` (#188): el mismo caso en una activada real.

## Fuera de alcance (no decidido)

Los filtros de coste de Buscar y de Poner en el Castillo siguen leyendo el coste impreso de la base (no pasan por `def_filtrable`); #206 y #272/#290 («carta de coste 0») no están conectadas todavía.
