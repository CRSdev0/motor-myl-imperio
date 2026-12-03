# F4 oleada 1: continuas, restricciones y condiciones (D.AURA2, D.REST2, D.COND)

Sin commits. **No se creó ningún CP** (no se conectó ninguna carta que aplique E.ADAN1 ni E.RAZAS; último CP: CP-043, y CP-050 a CP-055 siguen reservados). DAR 7.4 (07_habilidades.md; el encargo la citaba como 7.2) se aplica por su texto literal: entre continuas contradictorias prevalece el efecto en negativo; DAR 7.7 (bucles) guía la regla de «filtros de Fuerza solo en restricciones».

## Mecanismos

**D.AURA2 (`continuas.py`)**
- Ámbitos nuevos: `aliados_oponentes`, `aliados_todos`, `portador` (Aliado cuyo `armas` contiene la fuente), `oros_propios|oponentes|todos`; `excluye_fuente` («tus demás…») y `filtro` (`raza`, `nombre` arquetipo, `tipo`, `coste_min|max|igual`, `estado: bloqueando|atacando`, `portando_arma`). Clave de filtro desconocida: no se cumple.
- `auras_que_afectan` recorre las auras de **ambos** jugadores (`alcanza_aura`).
- Efecto `quita_keyword`; `keywords_con_auras = (impresas/efectos | concedidas) & ~quitadas` (DAR 7.4). Lo usan `es_indestructible`, `es_indesterrable`, `es_imbloqueable` y `es_con_furia` (ahora métodos de instancia; los tests de mutación siguen intactos). `PlayerState.puede_atacar(turno, game=None)` usa Furia efectiva y restricciones cuando recibe `game`.
- Contadores nuevos (`CONTADORES2`, firma `(game, aura, contar, inst)`): `oros_en_zona`, `aliados_en_juego` (con filtro), `cartas_en_mano`.

**D.REST2**
- `Restriccion` gana `alcance` (relativo al controlador de la fuente), `filtro` y `n`. `restricciones_sobre` aplica selector, alcance y filtro (aquí sí se admite Fuerza efectiva: las restricciones no modifican la Fuerza, no hay ciclo).
- Prohibiciones sobre cartas: `activar` (con filtro), `atacar`, `bloquear`, `ser_desterrado`, `ser_destruido` (inmunidad por verbo, solo en juego). Sobre el jugador (`objetivo: "jugador"`): `atacar`, `limite_atacantes` (n; con varias, el menor), `jugar` (con filtro de carta).
- Ganchos: `_declarar_ataque` (valida antes de mover), `_declarar_bloqueo`, `acciones_legales` (ataque, bloqueo y jugar, consultas puras), `_salir_de_vigilia`, `_jugar_carta`. API en `Game`: `puede_atacar_aliado`, `puede_bloquear_aliado`, `puede_declarar_ataque`, `limite_atacantes`, `puede_jugar_carta`, `atacantes_posibles`.
- Límites por turno de copias/usos: **no** hay contador nuevo; `limite_atacantes` es por declaración. D.LIMITE no necesita nada de esta etapa.

**D.COND (`condiciones.py`, registro único)**
- Tipos: `controlas_al_menos|exactos` y `no_controlas` (con `raza`/`filtro`), `solo_controlas_aliados`, `cartas_en_mano` (`cmp`, `de`), `fuente_entro_desde` (`negar`), `hecho_previo`.
- Se evalúan de forma pura desde continuas/restricciones (`_cumple`), `_evaluar_activacion`, `_tarea_disparador_legal`, `_validar_metadata_disparador` y el constructor `si` (`_evaluar_condicion`). Las condiciones históricas (`controlas_al_menos` sin raza/filtro) conservan su ruta.
- `CardInst.origen_entrada` (lo escribe `GameState.mover` al entrar en juego) da la «zona de entrada». `hecho_previo` lee `game._hecho_en_curso`; si el programa se reanudó tras una elección, el resultado previo se perdió y la condición falla cerrado.

**`barajar(..., de=)`**: `propio` (defecto, comportamiento anterior), `oponente`, `cualquiera` (los dos Cementerios, mezclables, cada carta a su dueño). `elegir` («un Cementerio», ECL-011 P1) lanza `ErrorDeEfecto`: adoptado pero **sin conectar**. #226/#233/#115/#062 siguen sin conectar.

**Catálogo: `extensiones`.** `base.json` está congelado para las referencias de Paso D, así que #171 y #281 se amplían con la clave `extensiones` de `oleada1_continuas.json` (`catalogo.cargar_extensiones`; sustituye campos de la entrada original, falla si la carta no existe o se extiende dos veces). `tools/metricas_catalogo.py` la cuenta.

## Cartas
| Carta | Estado |
|---|---|
| #281 Diadema Celestial | **completa** (ETB, 2 continuas, Escudo; 5 tests) |
| #051 Sariel | 4 cláusulas conectadas y probadas; no completa por duda 2 |
| #016 / #031 Semyazza | continua de Fuerza; activadas pendientes (duda 1) |
| #081 Ezequiel | 2 continuas; falta la activada (Buscar y jugar + Descartar rival) |
| #188 Hacha de Seth | continua del portador; activadas pendientes (duda 1) |
| #171 Alas de Angel | Imbloqueable al portador; partes «Ángel» pendientes (duda 3) |
| #249 Ángel Samyaza | restricción de ataque; faltan el Destierro ETB/salida y la inmunidad a Anular |

## Pruebas
- Nuevas: `test_continuas_ampliadas` (34), `test_condiciones_declarativas` (19), `test_cartas_oleada1_continuas` (21), registradas en `run_all`.
- Roja: las de continuas fallaron antes de implementar (14 FAIL y 19 ERROR de 34). Las de condiciones y cartas se escribieron junto con la implementación tras una interrupción de sesión: su roja es el `ImportError` de `myl.engine.condiciones` y la ausencia de las entradas del catálogo.
- Ajustes a tests existentes por datos nuevos: `test_cartas_botar_nivel1` (texto `pendiente` de #281), `test_mostrar` (#281 ya completa), `test_programas` (una carta puede ser solo de continuas).

## Dudas abiertas
1. **Origen de «Barajar una carta que no sea Oro / de coste 2 o menos»** (#016, #031, #188): el texto no dice zona. No se conectó.
2. **«No pueden utilizar su habilidad»** (#051): se implementó como prohibición de ACTIVAR (las disparadas siguen). Si abarca también las disparadas, basta añadir una segunda restricción `disparar`.
3. **«Ángel»** (#171, #249/#006…): no es Raza ni arquetipo registrado; hace falta decidir su pertenencia (¿nombre que contiene «Ángel»? ¿arcángeles?) antes de conectar sus cláusulas.
4. **`solo_controlas_aliados` con cero Aliados**: se eligió que NO se cumple (conservador).
5. **Una keyword quitada y concedida a la vez**: por DAR 7.4 prevalece quitarla; el resto de contradicciones no negativas («prevalece la que primero estaba en juego») no se necesitó.
