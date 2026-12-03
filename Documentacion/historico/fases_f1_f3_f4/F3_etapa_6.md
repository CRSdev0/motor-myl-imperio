# F3 etapa 6: convertir en juego y filtro `sin_habilidad`

Sin commits. Criterios: ECL-008 D4/D5 (`F3_adopciones.md`, que manda) y CP-025. CP nuevos: **CP-071** (D4) y **CP-072** (D5). Último CP usado: CP-072. La conversión temporal, la habilidad concedida y la conversión al resolver son la etapa 7 y no se hicieron aquí.

## Alcance y cambios

**Modelo (`cards.py`, `state.py`)**
- `EFECTO_CONVERSION` en `CardInst.efectos_temporales` (datos: `tipo`, `fuerza`, `habilidad`, `raza`, `raza_slug`) y vista `Conversion`. `CardInst.conversion` (propiedad) y `conversion_de(inst)` devuelven la conversión vigente (la última aplicada) solo en juego; `None` fuera. Así se reutilizan, sin código nuevo, la purga al salir del juego (ECL-008 P1) y la expiración por turno de la etapa 0; `CardDef` nunca se muta.
- `GameState.tipo_efectivo` lee también `EFECTO_CONVERSION` (la última entre `tipo` y `conversion`).
- `GameState.definicion_efectiva(inst)`: copia derivada de `CardDef` (`dataclasses.replace`) con el tipo, la Fuerza (solo Aliado), la raza y `habilidad == ""` si la carta está sin habilidad (conversión o silencio de instancia). Es lo que ven los filtros.
- `GameState.convertir(inst, tipo, ...)`: añade el efecto, silencia si `sin_habilidad`, envía al Cementerio las Armas de un Aliado que deja de serlo (`portador_deja_de_ser_aliado`) y reubica con `mover` si el tipo cambia y la zona no es la de su nuevo tipo (Aliado→Línea de Defensa, Tótem→Línea de Apoyo, Oro→Reserva). Conserva `turno_entrada_juego`. No dispara ETB ni salida (`mover` solo los dispara al cruzar el límite del juego).
- `Game.fuerza_efectiva`: un Aliado convertido usa la Fuerza expresa, la impresa si la tiene o 0 (`GameState.fuerza_base_convertida`); una carta convertida en no-Aliado devuelve 0. Los `fuerza_mod` se conservan (vuelven al reconvertir).

**Verbo `convertir` (`efectos.py`)**
- `convertir(game, jugador, carta=None, n=1, filtro=None, de="cualquiera", a="mismo_tipo", sin_habilidad=False, fuerza=None, raza=None, duracion="permanente")`. `a` ∈ `aliado`, `totem`, `oro`, `mismo_tipo`. `duracion` distinta de `permanente` se rechaza (etapa 7).
- Entra en `VERBOS_CON_REF_OBJETIVO`: el objetivo se elige en el Paso A de activadas, disparadas y Talismanes (`_VERBOS_REF_HABILIDAD`, validación de `resolucion_talisman`), se ve en el Paso D y se revalida en el E (CP-041). `_inmunidad_ante_verbo` recibe ahora el paso (`paso=`) y aplica el umbral del 0 % de ECL-007 Q2: no es objetivo útil una carta cuya conversión no cambia nada (`_puede_convertirse`, pura).
- Legalidad (`_puede_convertirse`): carta en juego e interactuable, `puede_ser_afectado`, prohibición por verbo `ser_convertido` (genérica, `continuas.prohibido_por_verbo`; ninguna carta del catálogo la usa aún) y que cambie el tipo, la caja de texto, la Fuerza fijada o la raza.
- `sin_habilidad` usa `state.silenciar` (mismo silencio que `perder_habilidad`). Una carta protegida por «no puede perder su habilidad» sí cambia de tipo pero conserva su caja de texto (CP-048; ver DUDA 2).
- Extensiones menores para conectar cartas: `perder_habilidad(todas=True)` («las cartas de ese tipo») y `conteo` con `multiplicador` («dos cartas por cada Tótem»). No son reglas.

**Filtros (`filtros.py`)**: `sin_habilidad` (caja de texto vacía ahora: impresa sin texto, o `definicion_efectiva` con `habilidad == ""`), `oro_sin_habilidad`, `oro_o_coste_2_o_menos`, `coste_4_o_menos`.

**Migración de lecturas del tipo impreso a `tipo_efectivo` / `definicion_efectiva`** (en las rutas que una carta convertida atraviesa):
- Reemplazo mecánico de `db.get(inst.def_id).tipo` por `state.tipo_efectivo(inst)` en `game.py` (11 sitios: Armas y portadores en destruir/desterrar/poner en Castillo, mano, Oro), `efectos.py` (16 sitios: poner en juego, Armas, conteo de Totems y Armas de la Línea de Apoyo, Reserva), `costes.py` (Oro físico elegible: un Aliado convertido en Oro paga) y `condiciones.py`.
- `Game.puede_ser_afectado` (fuente Oro), la planificación de `poner_en_castillo` (portador Aliado y Armas), la restricción de «controlas al menos N Aliados» y la coherencia Reserva/Oro de `efectos` leen el tipo actual.
- Filtros aplicados a cartas en juego usan `definicion_efectiva`: `modcoste.def_filtrable` (y con él `pasa_filtro_coste`, ranuras de objetivo, conteos), `modcoste` (conteos y coste de un Oro), `continuas.cumple_filtro`, contadores de razas/Azi y de Aliados, `costes` (cartas elegibles en juego) y `efectos` (conteos de `conteo`, candidatas de zona).
- **Quedan sin migrar** (documentadas): lecturas de cartas FUERA de juego, donde el tipo efectivo es el impreso (jugar/exhumar/jugables desde Mano, Cementerio o Destierro en `game.py` ~12190-13920; Buscar/Mostrar/poner en juego desde el Castillo en `efectos.py`; `filtros.py`, que opera sobre `CardDef`; `deckbuilder`); `GameState.tipo_efectivo` de cartas con `def_id < 0` (Oro de prueba), que ya fallaba antes; los registros de log (`tipo_carta`) de la jugada.

## Cartas conectadas (`datos/programas/F3_convertir.json`)

| Carta | Estado | Cláusulas |
|---|---|---|
| #181 Sibila Saint Germain | **completa** | ETB convierte un Oro oponente en Oro sin habilidad (objetivo en el Paso A); activada modal «elige un tipo» (perder habilidad hasta tu próximo turno + Roba dos) |
| #180 Shango | **completa** | Indesterrable; activada de Vigilia con «sólo controlas Eternos» que convierte un Aliado en Tótem sin habilidad; Fase Final propia: el oponente Bota dos por cada Tótem |
| #090 Juan de Patmos | **completa** | ETB opcional (Desterrar una carta de la mano para convertir un Oro o carta de coste ≤ 2 sin habilidad y Robar); comienzo de tu Vigilia: Baraja o Destierra una carta de un Cementerio |
| #232 Mano de Destrucción | parcial | solo el primer modo; falta el segundo modo (un Talismán aún no admite modos) y la activada desde el Cementerio |
| #143 Puerta del Firmamento | sin tocar | falta convertir «por el turno», con la habilidad Furia y Fuerza igual al coste: etapa 7 |
| #097 Pacto Sangriento | sin tocar | el oponente elige cuántos Aliados convierte «hasta tener la misma cantidad» y gana su control si son tres o menos: no expresable hoy |
| #067 Behemot Colosal | no conectada | «poner en juego un Aliado de cualquier Cementerio como un Aliado Bestia sin habilidad» exige entrar ya convertido y sin habilidad antes del ETB (etapa 7); CP-025 se prueba con el motor (`test_convertir`) |

`completo_carta: true` solo en #181, #180 y #090, con un test por cláusula (`python tools/metricas_catalogo.py --estricto` verde).

## Pruebas

- `tests/test_convertir.py` (29): `CardDef` intacto, `CardInst.conversion`, reubicación sin ETB ni salida, Armas al Cementerio, purga al salir, solo permanente, CP-025/CP-072 (Fuerza conservada, 0, expresa, Aliado→Oro→Aliado, Behemot, #143), `sin_habilidad` y filtros, protección, `ser_convertido`, pureza de la consulta, migración (filtros, Oro por Aliado, Armas, continuas).
- `tests/test_cartas_F3_convertir.py` (30): una prueba por cláusula de #181, #232, #180 y #090.
- Ambas registradas en `tests/run_all.py`.
- **Roja:** las dos suites fallan contra `0fbf9e7` con `ImportError: cannot import name 'EFECTO_CONVERSION'` (comprobado en un worktree temporal de ese commit).

## Resultados

- `python tests/run_all.py`: **137/137** suites (135 previas más `convertir` y `cartas_F3_convertir`). Una primera pasada falló solo en `test_programas` (#181, #180 y #090 no estaban en `CARTAS_COMPLETAS`); corregido y repetido completo.
- `tests/test_costes.py`: 194 aserciones, 0 fallos. `unittest` de criterios y trazabilidad: 68 OK. Validador (129 filas, 95 enlaces) y `--self-test` OK. `py_compile` de los archivos tocados OK. `tools/auditar_partidas.py`: sin hallazgos. `tools/generar_reimpresiones.py --check` y `metricas_catalogo.py --estricto` OK.
- Huellas (`paso_d_referencia.json` y similares): sin cambios, no se regeneró nada.

## DUDAS (sin decidir; conservador aplicado)

1. **`sin_habilidad` como filtro.** Se entiende «caja de texto vacía ahora»: incluye la carta impresa sin texto y la que ha perdido su habilidad (conversión o silencio de instancia). No cubre el silencio continuo ni por nombre. Alternativa: solo la impresa sin texto.
2. **«No puede perder su habilidad» frente a «sin habilidad» de una conversión (#046).** Se aplicó CP-048: la carta cambia de tipo pero conserva su caja de texto. No hay dictamen específico.
3. **Objetivo que no cambiaría nada.** Se aplica el umbral del 0 % al Paso A (una habilidad sin objetivo útil no se utiliza), pero una carta ya sin habilidad sigue siendo elegible si hay otra candidata; al resolver se omite (`objetivo_no_vigente`, motivo `inmunidad`, que es genérico).
4. **Aliado atacante o bloqueador convertido en la Batalla.** ECL-008 D4 lo deja como caso límite de confianza baja; no se modeló que salga del combate. Se reubica y puede quedar en las estructuras de combate.
5. **Oro (o cualquier carta sin turno de entrada en Línea) convertido en Aliado.** Conserva `turno_entrada_juego` (0 por defecto): podría atacar el mismo turno. D4 (no entra en juego) lo avala, pero no se probó en combate.
6. **Restricciones de estado al convertir** («solo puedes controlar una copia», Única): solo se modela la prohibición por verbo `ser_convertido`; el límite de copias no se comprueba al convertir en Aliado.
7. **Armas enviadas al Cementerio por conversión** pasan por `mover` (sin disparar «cuando salga» de Armas); ninguna carta del catálogo lo necesita hoy.
8. **#181:** «elige un tipo de carta» se modeló con cinco opciones, incluida Talismán (nunca está en juego: solo se roba). **#180:** «si sólo controlas Eternos» reutiliza la convención `solo_controlas_aliados` (todos tus Aliados son Eternos; con cero Aliados no se cumple); «un Aliado» es de cualquier jugador, también el propio Shango.
9. **Fuerza de un Tótem convertido en Aliado y bonos permanentes en pausa** (D5, confianza baja): se conservan los `fuerza_mod` de la copia y vuelven al reconvertir.
