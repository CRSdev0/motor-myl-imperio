# ECL-018 — «Descartado por un Aliado»: coste frente a efecto y fuente de la acción
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: punto abierto de las adopciones de ECL-017 (`Documentacion/jugabilidad/F3_adopciones.md`, final).

## Pregunta
1. #009/#027 Satanás: ¿cuenta como «Descartado por un Aliado» un descarte pagado como coste de (a) una habilidad de un Aliado, (b) jugar el propio Aliado, (c) una habilidad de un Oro/Arma, (d) el efecto de un Talismán jugado por quien controla Aliados?
2. Regla general para las formulaciones «por un X» / «por efecto(s) de X» del catálogo.

## Fuentes consultadas
- `docs/dar/secciones/07_habilidades.md:3-10` (Condición, Coste, Efecto), `:50-65` (pasos A–E).
- `docs/dar/secciones/06_jugar_cartas.md:10-28` (pasos de jugar una carta).
- `docs/dar/secciones/08_glosario.md:133-134` (controlador de un efecto), `:160-164` (Coste Adicional), `:199-201` (Descartar), `:222-224` (Efecto), `:10-15` (Afectar).
- Cartas (`myl_vigilantes.sqlite`): #009/#027 Satanás («Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas»); #004/#054 Uriel («Cuando sea Desterrado por un Aliado…»); #156 Yomiel («Cuando sea Barajado desde tu mano por un Aliado…»); #008/#017/#035 Lucifer («puedes Descartar una carta para…»); #068 Baphomet («Puedes Descartar una carta de tu mano para reducir su coste en un Oro»); #067, #117, #126, #150, #152, #154, #246 (Aliados con descarte como coste o efecto); #021 Gran Diluvio, #106 Cuarto Sello (Talismanes); #141 Armadura Celestial (Arma); contraste: #213 Salmón del Saber («por efectos de Talismanes»), #255 Colmillo de Vampiro («por efectos de Aliados u Oros»), #262 Terminal P-12 («por habilidades y efectos oponentes»), #089 Abraham («por daño o efecto oponente»), #266 Jinete de la Peste («por efectos»), #254/#292 Fisión Nuclear y #045 Libro de Enoc (costes impuestos por otra carta).
- Motor: `myl/engine/game.py:2163-2205`, `:7395-7480` (`requiere_fuente_tipo`, fuente por tipo impreso); `myl/engine/game.py:5679-5681` (coste de habilidad con `fuente=inst`); `Documentacion/07_verbos.md:69,369`; `Documentacion/01_arquitectura.md:147`.

## DAR literal (citas breves)
- 7.1: una habilidad «se puede componer de tres elementos: Condición, Coste y Efecto» (`07_habilidades.md:4`).
- Efecto: «la acción producida por una habilidad resuelta o un Talismán resuelto» (`08_glosario.md:223-224`).
- Paso B paga los costes «asociados a la utilización de la habilidad» (`07_habilidades.md:55`); la habilidad se considera «siendo utilizada» de A a E (`:65`).
- El controlador de un efecto es quien «utilizó la habilidad o jugó el Talismán del que se desprende ese efecto» (`08_glosario.md:133-134`).
- El DAR no define «por un Aliado» ni la «fuente» de un descarte pagado como coste.

## Criterios del proyecto relacionados
- ECL-017 Q2 (usuario): las disparadas nacidas al pagar un coste se declaran en el paso C. Se respeta.
- `07_verbos.md:369` / `01_arquitectura.md:147`: Satanás dispara si él mismo es la carta descartada y la fuente causal (efecto **o coste**) es de tipo Aliado; el exceso de Mano no lo activa. Este dictamen lo **confirma**; no hay conflicto con criterios adoptados.

## Interpretación y razonamiento
1. El coste es parte de la habilidad (7.1), y la habilidad se está utilizando mientras se paga (7.3, A–E). Un descarte pagado como coste de una habilidad de un Aliado lo produce esa habilidad del Aliado, aunque no sea su efecto.
2. El catálogo marca expresamente cuándo solo cuentan los efectos («por efectos de Talismanes», «por efectos de Aliados u Oros», «por daño o efecto oponente»). Satanás, Uriel y Yomiel dicen «por un Aliado», sin «efecto». No hay base para reducirlo a efectos. El texto más amplio obliga a incluir los costes.
3. La fuente es la carta cuya habilidad (o jugada) produce la acción, no el jugador que ejecuta el movimiento ni quién controla qué. Un Talismán produce su propio efecto (Glosario `:223`), así que su descarte es «por un Talismán», aunque quien lo juegue controle Aliados.
4. «Un Aliado» se refiere al tipo de la carta fuente. El DAR no exige que esté en juego: «Afectar» limita a cartas en juego las cartas *afectadas* (`08_glosario.md:14-15`), no la fuente. Por eso cuentan las habilidades de Aliado usadas desde la Mano (#117, #126) y el coste impreso al jugar el Aliado (#068).

## Respuesta
- **(a) Coste de una habilidad de un Aliado** (p. ej., Lucifer descarta Satanás): **sí**, cuenta. La disparada se declara en el paso C de esa habilidad (ECL-017 Q2).
- **(b) Coste de jugar el propio Aliado:** **sí** cuando el coste viene del texto de ese Aliado (#068 Baphomet descartando Satanás para reducir su coste). Un coste de Oro puro no descarta nada. Un coste adicional impuesto por otra carta: ver P1.
- **(c) Coste de una habilidad de un Oro o un Arma:** **no**. La fuente es el Oro o el Arma (#141). Tampoco cuenta el Arma portada por un Aliado: la fuente es el Arma.
- **(d) Efecto de un Talismán:** **no**, aunque su controlador controle Aliados. La fuente es el Talismán (#021, #106). Tampoco cuentan el descarte por exceso de Mano ni el descarte al azar sin fuente.
- **Efecto de un Aliado que obliga a otro jugador a descartar** (#154 Abadón, #072 Remiel): **sí**, cuenta, aunque sea el rival quien descarta.

**Regla general:**
- **R1.** «[acción] por un X», sin la palabra «efecto», se cumple si la acción la produce la utilización de una habilidad de una carta de tipo X (su coste en el paso B o su efecto en el paso E), o la jugada de esa carta X con un coste impreso en ella.
- **R2.** «por efecto(s) de X» o «por (habilidades y) efectos oponentes» cubre solo el efecto (paso E). Los costes no cuentan.
- **R3.** Las acciones de regla (exceso de Mano, daño de combate) no tienen carta fuente, salvo que el texto diga «por daño».

Esto se aplica igual a #009/#027 (Descartar), #004/#054 Uriel (Desterrar) y #156 Yomiel (Barajar desde la Mano).

## Confianza: media
La inclusión de los costes se apoya en el texto (7.1, 7.3 y el contraste con las cartas que dicen «efecto»). El DAR no define «fuente» ni «por un». Los casos (b) y P1 tienen confianza baja.

## Alternativas descartadas y riesgo si fueran las correctas
- **«Por un Aliado» = solo el efecto de un Aliado.** Se descarta por R2 y por el contraste del catálogo. Si fuera la correcta, el combo Lucifer/Baphomet + Satanás dejaría de existir y el motor tendría que filtrar por `origen != "coste"`.
- **La fuente es el jugador que controla Aliados.** No tiene base. Convertiría cualquier Talismán en «Aliado».
- **Exigir que el Aliado fuente esté en juego.** Excluiría #068, #117 y #126. No hay texto que lo exija.

## Contrato técnico sugerido para el motor (no normativo)
- Lo actual ya cumple lo esencial: el coste de una habilidad pasa `fuente=inst` y `requiere_fuente_tipo` excluye `exceso_mano` y la fuente nula. No hace falta cambiar el núcleo.
- **Verificar o ajustar:**
  1. Los costes impresos de jugar un Aliado (#068 Baphomet, Exhumar) deben pasar como fuente la carta que se juega.
  2. El tipo de la fuente debería ser el tipo actual en el momento del pago o del efecto, no el impreso (`fd.tipo`), por la conversión (D4/D5). Ejemplo: #152 Azi paga siendo Aliado y después se convierte.
  3. Uriel y Yomiel deben reutilizar `requiere_fuente_tipo` para Desterrar y Barajar cuando se conecten.
- Registrar R1–R3 en la documentación y cerrar el punto «Abierto» de ECL-017.

## Casos de prueba sugeridos
1. Lucifer (en juego) usa su habilidad descartando Satanás → Satanás dispara en el paso C y cada jugador Bota 3.
2. Lucifer descarta otra carta → Satanás no dispara.
3. Baphomet se juega descartando Satanás para reducir su coste → dispara (si se adopta (b)).
4. Arcanistas (#246) descarta Satanás como coste → dispara. Abadón (#154) obliga al rival a descartar su Satanás → dispara el del rival.
5. Gran Diluvio (#021) descarta Satanás para reducir su coste, o con su efecto «Tu oponente Descarta dos cartas» → no dispara.
6. Armadura Celestial (#141) descarta Satanás como coste → no dispara.
7. Descarte de Satanás por exceso de Mano → no dispara (ya cubierto).
8. Consulta `puede_pagar_accion` con Satanás en la Mano → sin eventos ni disparos (pureza).

## Preguntas que solo el usuario puede decidir
- **P1.** Un coste adicional impuesto por otra carta sobre la habilidad o la jugada de un Aliado (#254/#292 Fisión Nuclear: «debe Desterrar una carta de su mano»; #045 Libro de Enoc: «Barajen una carta de su mano» al exhumar un Aliado). ¿La fuente es el Aliado cuya acción se paga, o la carta que impone el coste? Default sugerido: el Aliado, porque el Glosario dice que el coste adicional se fija «para la acción de… utilizar una habilidad» (`08_glosario.md:160-162`). Confianza baja.
- **P2.** Confirmar el caso (b): un coste impreso en el propio Aliado mientras se juega cuenta como «por un Aliado».
