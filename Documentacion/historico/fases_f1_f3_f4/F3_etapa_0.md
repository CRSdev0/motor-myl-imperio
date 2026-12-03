# F3 etapa 0: efectos temporales, accesores efectivos y límite por defecto (DAR 7.5)

Sin commits. No se creó ningún CP (no se aplica ninguna interpretación en una resolución efectiva). Último CP: CP-043.

## Parte 1: `efectos_temporales`, `keywords_efectivas`, `tipo_efectivo`

**Cambios**
- `cards.py`: `EfectoTemporal` (clave, fuente, expiración, jugador, datos), expiraciones `EXP_FIN_TURNO`, `EXP_PROXIMO_TURNO` y `EXP_PERMANENTE`, claves `EFECTO_KEYWORDS` (`datos["flags"]`) y `EFECTO_TIPO` (`datos["tipo"]`), campo `CardInst.efectos_temporales` y función `keywords_efectivas(inst)`.
- `state.py`:
  - `agregar_efecto_temporal`.
  - `expirar_efectos_fin_turno`, llamado desde `Game._fase_final` junto a `limpiar_oro_virtual`.
  - `expirar_efectos_comienzo_turno(jugador)`, llamado desde `registrar_inicio_turno_oro_virtual`, el mismo punto en que vence el Oro «hasta el próximo turno».
  - `tipo_efectivo(inst)`: tipo impreso salvo una conversión vigente en juego. `CardDef` no se muta.
  - Purga en `_renovar_identidad_copia`: si la copia queda fuera del juego se vacía la lista. Todas las rutas de cambio de zona (`mover`, robo, botar y agrupar) pasan por ahí.
- **Purga según la adopción, no según el encargo literal.** Se aplicó ECL-008 P1 (`F3_adopciones.md`, que manda): los efectos se conservan al moverse dentro del juego, aunque `identidad_copia` se renueve (ECL-006) y se reinicie «una vez por turno» (D3), y se purgan solo al salir del juego. El encargo hablaba de «purgar en `mover`»; con la adopción, una purga en todo cambio de zona rompería Tetramorfo, Magog/Gog/Lanza y Azi.
- Keywords migradas a `keywords_efectivas` (todas las lecturas sobre instancias):
  - `Game.es_indestructible`, `es_indesterrable`, `es_imbloqueable`, `es_no_bloqueable`, `es_no_atacable` y `es_con_furia`.
  - `zones.py`: `_tiene_furia` y `_no_ataca`.
  - La captura de datos de salida (`"texto_flags"`).
- Quedan sin migrar las escrituras (creación de la instancia, `_limpiar_al_subir`) y las lecturas de `CardDef.texto_flags`, que son el dato impreso.
- Tipo migrado a `tipo_efectivo` en cartas en juego:
  - `Game`: Aliados controlados con Titán (2 sitios), portador y Arma en `portar`.
  - `continuas.py`: `_aliados_de`, `_oro_en_juego` y `_aliado_en_juego`.
- Tipo que **queda para F3 etapa 6**, con ~95 lecturas de `CardDef.tipo` donde la conversión importa:
  - ramas de desterrar, destruir y barajar de `game.py` que distinguen Arma y Aliado (arrastre de armas);
  - `_acciones_jugar` y el flujo de jugar (se leen de mano, no en juego);
  - los filtros (`filtros.py`);
  - `efectos.py` (45 sitios);
  - `costes.py:399` (Oro físico).

**Pruebas**
- Nueva `tests/test_efectos_temporales.py` (30 aserciones, registrada en `run_all`): lista vacía por defecto, keywords concedidas visibles en `keywords_efectivas` y en los predicados migrados, conservación dentro del juego, purga por mover/Castillo/robo, expiración por fin de turno, por inicio de turno del beneficiario y permanente, flujo real con `_fase_final`, `tipo_efectivo` solo en juego y validación de entradas.
- **Roja:** `ImportError: cannot import name 'EFECTO_KEYWORDS'`.
- **Equivalencia por huella:** `tools/auditar_partidas.jugar_partida` con semillas 0–79 (bots deterministas, `PYTHONHASHSEED=0`) y huella SHA-256 del log completo (tipo, jugador y datos), más ganador, turnos y número de eventos. Se generó con el código previo y se repitió tras la parte 1 y tras la parte 2: **80/80 idénticas** (`fc`: sin diferencias). Además pasan `test_determinismo_hashseed` y `test_regresion`.

## Parte 2: límite por defecto, DAR 7.5

**Texto literal (07_habilidades.md, 7.5):** «Todas las habilidades por regla general se pueden utilizar una vez por turno, a menos que se especifique lo contrario.»

**Estado previo.** El motor solo limitaba las activadas con `una_vez_por_turno: True`. Sin esa marca no se registraba el uso, así que eran ilimitadas. `limite` (`"por_turno"` o `"en_tu_turno"`) no es el contador: es una ventana de turno y no se tocó. Las 5 activadas del JSON declaran `una_vez_por_turno: true` y ninguna declara `limite`, así que la partida real no cambia (confirmado por la huella).

**Cambio.** `Game._una_vez_por_turno(declaracion)` devuelve `declaracion.get("una_vez_por_turno") is not False`. Reemplaza las 4 lecturas de la marca en `_activar_habilidad_en_marco`, que es el punto único de normalización: sirve igual a los programas del JSON y a los fixtures inyectados en `game.habilidades`, sin editar el JSON. La evaluación de legalidad (`_evaluar_activacion`) ya rechazaba la segunda activación del turno cuando hay un uso registrado, y sigue siendo pura.

**Pruebas.** Nueva `tests/test_limite_defecto_dar75.py` (8 tests, registrada en `run_all`):
- Una activada sin límite se usa una sola vez por turno, y la segunda se rechaza sin mutar nada.
- Se reinicia al turno siguiente.
- `False` explícito no tiene límite.
- `True` explícito conserva su límite.
- `limite: "en_tu_turno"` conserva su ventana y recibe el defecto.
- Un cambio de zona (copia nueva) reinicia el uso.
- `acciones_legales` y `puede_activar_habilidad` son puras antes y después del uso.
- Un valor no booleano se trata como limitado.
- **Roja:** 5 de los 8 fallaban antes del cambio. Los otros 3 (`False` explícito, `True` explícito y pureza) ya pasaban por diseño.

**Tests existentes ajustados** (`tests/test_coste_subir.py`, solo fixtures): `test_29` y `test_30` activaban dos veces la misma activada sin límite declarado. Contradice DAR 7.5, así que esas dos declaraciones llevan ahora `una_vez_por_turno: False` explícito. La intención de ambos tests se conserva (la marca se acota por clave y copia; una habilidad libre se repite).

## Resultados
- `python tests/run_all.py`: 86/86 (84 previas más 2 nuevas).
- `tests/test_costes.py`: 194 aserciones, 0 fallos.
- `unittest` de criterios y trazabilidad: 68 OK.
- Validador de matriz de avisos y `--self-test`: OK.
- `py_compile` de los archivos tocados: OK.
- `tools/auditar_partidas.py`: sin hallazgos.

## Dudas (sin decidir)
1. **Cómo se expresa «se especifique lo contrario».** Se asumió `una_vez_por_turno: False` explícito. En F4, cada activada cuyo texto no diga «una vez por turno» pero sea ilimitada por texto debe declararlo así. Decisión pendiente: si conviene un marcador más claro (p. ej. `"limite_uso": "ilimitado"`).
2. **Disparadas.** DAR 7.5 dice «todas las habilidades», pero el cambio cubre solo las activadas, como pedía el encargo. Hoy una disparada sin `una_vez_por_turno` se dispara cada vez que ocurre el evento, y el DAR no aclara si «una vez por turno» limita una habilidad disparada por evento. Necesita criterio del especialista.
3. **Habilidades de Oros y múltiples activadas de una misma carta.** El contador es por clave dentro de la copia, así que dos activadas distintas de la misma carta son independientes. Es la lectura habitual, pero DAR 7.5 no la fija expresamente.
4. **ECL-008 P1 frente al encargo.** Si el director prefiere purgar en todo cambio de zona (como decía el encargo), cambiaría una sola condición en `_renovar_identidad_copia`. Se mantuvo la adopción porque F3_adopciones manda.
