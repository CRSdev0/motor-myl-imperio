# Registro de cambios finales — Onyria Fase F4

Listado de **solo los archivos finales** modificados o creados en el proyecto durante la Fase F4 (F4-A a F4-D, cierre **384/384 — 100% de la edición Onyria**), agrupados por carpeta.

## `myl/engine/`
- `myl/engine/continuas.py` — Añadido contador genérico `cartas_en_zona` (`contar_cartas_en_zona`) en `CONTADORES2` (F4-A: `#3039`/`#3078`, `#3262`); soporte de `max_por_turno` en `_Declaracion`/`Restriccion` y alias `alcance: "rival"` en `_alcance_cumple` (F4-B: `#3003`/`#3163`); lectura de `GameState.nombres_sin_habilidad` y chequeo de `hasta_turno` en `_estado_silencio_calc` (F4-D: `#3337`).
- `myl/engine/efectos.py` — Añadido soporte de `cualquier_cantidad=True` en `barajar` cuando `objetivo == "cementerio"` (F4-A: `#3004`/`#3164`) o `objetivo == "mano"` (F4-C: `#3084`/`#3183`); `mismo_nombre_fuente: bool = False` en `buscar_castillo` (F4-A: `#3039`/`#3078`); consulta de `puede_entrar_en_juego` en `poner_en_juego` (F4-B: `#3003`/`#3163`); hook síncrono previo `antes_mover_cementerio` (`_toca_cementerio_antes`) antes de `barajar`/`desterrar` sobre `Zone.CEMENTERIO` (F4-B: `#3360`); verbo `mover_tope_castillo_a_mano` (F4-C: `#3084`/`#3183`) y soporte `carta="elegir"` en `cambiar_portador` (F4-C: `#3126`/`#3225`); fórmula `"fuerza_impresa"` en `_valor_de_carta`/`_resolver_cantidad_dinamica`, `hasta`/`suma_coste_max`/`ganar_control` en `convertir`/`_convertir_cartas`, generalización de `permitir_activar_fuera` (`tipo`, `coste_max: int | None`, `dueno_zonas_fuera`, `incluir_en_juego`), `silencio_persistente` en `nombrar`, `n` dinámico en `desterrar_tope_castillo_elegido` y nuevo verbo genérico `mirar_ambos_castillos` en `_VERBOS`/`VERBOS_CON_REF_OBJETIVO` (F4-D: `#3002`/`#3162`, `#3009`/`#3169`, `#3267`, `#3337`, `#3358`).
- `myl/engine/filtros.py` — Añadido fallback a `bool(getattr(d, "texto_flags", 0) & KW_IMBLOQUEABLE)` en `_con_imbloqueable` cuando `inst is None or game is None` y registrado el filtro `aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos` (F4-A: `#3262`); registrados los filtros `aliado_faerie` y `aliado_heroe` (F4-C: `#3375`, `#3273`).
- `myl/engine/cards.py` — Añadido soporte declarativo `sin_limite_copias` (`CardFlag.SIN_LIMITE_COPIAS`, `_RE_SIN_LIMITE_COPIAS`, `CardDef.sin_limite_copias`, y exención del tope de 3 copias por nombre en `Deck.validar`, F4-A: `#3326`).
- `myl/engine/movimientos.py` — Añadidos `coste_min`/`coste_max` en `CLAVES_CUANDO["jugada_anulada"]` (F4-B: `#3368`) y evento `antes_mover_cementerio` en `EVENTOS_CON_CUANDO` / `CLAVES_CUANDO` (F4-B: `#3360`).
- `myl/engine/state.py` — Añadido contador `entradas_no_oro_por_jugador_turno` por `(turno, jugador)` (F4-B: `#3003`/`#3163`) y lista `nombres_sin_habilidad` para silencio persistente por nombre (F4-D: `#3337`).
- `myl/engine/game.py` — Emitido `"coste": d.coste_oro` en `hecho` de `jugada_anulada` (F4-B: `#3368`); incremento de `entradas_no_oro_por_jugador_turno` y chequeo continuo `prohibe: "poner_en_juego_no_oro"` en `puede_entrar_en_juego` (F4-B: `#3003`/`#3163`); soporte `n: "todos"` (`minimo: 1`) en `_normalizar_ranura_prevenible`, `_umbral_declaracion` y selectores de `accion_prevenible` (F4-B: `#3003`/`#3163`); despacho de `disparar_observadores_antes_mover_cementerio` (F4-B: `#3360`); soporte de `minimo` opcional en `reduccion_por_mostrar` (defecto `1`, permite `0`, F4-C: `#3335`) y en `reduccion_por_descarte` (defecto `0`, permite `1`, F4-C: `#3001`/`#3161`); expiración de `nombres_sin_habilidad` en `_avanzar_turno`, generalización de `_permiso_activar_fuera`/`_acciones_activadas` (`tipo`, `coste_max`, `dueno_zonas_fuera`, `incluir_en_juego`) y soporte de `"fuerza_impresa"` en `_ref_en_cantidad` (F4-D: `#3267`, `#3337`, `#3358`).

## `myl/bot/`
- `myl/bot/deckbuilder.py` — Respetada la exención `d.sin_limite_copias` en `construir_mazo` (tope `Deck.TAMANO` en lugar de `Deck.MAX_COPIAS`, F4-A: `#3326`).

## `datos/programas_onyria/`
- `datos/programas_onyria/onyria.json` — Implementadas y marcadas completas (`completo: true`, `completo_carta: true`) las 16 fichas del Sublote F4-A (`#3204`, `#3205`, `#3004`, `#3164`, `#3005`, `#3165`, `#3039`, `#3078`, `#3142`, `#3241`, `#3145`, `#3244`, `#3262`, `#3326`, `#3351`, `#3366`), las 10 fichas del Sublote F4-B (`#3003`, `#3163`, `#3049`, `#3063`, `#3064`, `#3321`, `#3360`, `#3363`, `#3368`, `#3374`), las 12 fichas del Sublote F4-C (`#3001`, `#3161`, `#3006`, `#3166`, `#3022`, `#3084`, `#3183`, `#3126`, `#3225`, `#3273`, `#3335`, `#3375`) y las 9 fichas del Sublote F4-D (`#3002`, `#3162`, `#3009`, `#3169`, `#3020`, `#3267`, `#3324`, `#3337`, `#3358`), alcanzando **384/384 (100%)**.

## `tests/`
- `tests/test_sublote_onyria_f4a.py` *(nuevo en F4-A)* — Suite dedicada del Sublote F4-A con 43 pruebas cubriendo las 16 fichas.
- `tests/test_sublote_onyria_f4b.py` *(nuevo en F4-B)* — Suite dedicada del Sublote F4-B con 27 pruebas cubriendo las 10 fichas (representantes, variante `#3163`, casos límite/negativos y dictámenes F4B-1/F4B-2/F4B-3).
- `tests/test_sublote_onyria_f3b.py` — Alineado helper `_neutralizar` con `neutralizar_onyria`.
- `tests/test_sublote_onyria_f3g.py` — Alineado helper `_neutralizar` con `neutralizar_onyria`.
- `tests/test_sublote_onyria_f4c.py` *(nuevo en F4-C)* — Suite dedicada del Sublote F4-C con 30 pruebas cubriendo las 12 fichas (representantes, variantes `#3161`/`#3166`/`#3183`/`#3225`, casos borde y dictámenes `AMB-457`/`AMB-458`).
- `tests/test_sublote_onyria_f4d.py` *(nuevo en F4-D)* — Suite dedicada del Sublote F4-D con 23 pruebas cubriendo las 9 fichas (representantes, variantes `#3162`/`#3169`, casos borde y dictámenes `AMB-459`/`AMB-460`/`AMB-461`).
- `tests/test_lote_onyria_13.py`, `tests/test_sublote_onyria_f3e.py`, `tests/test_sublote_onyria_f4a.py`, `tests/test_sublote_onyria_f4b.py` — Neutralizados fixtures inertes que empleaban `#3001` o `#3022` (F4-C).
- `tests/run_all.py` — Registradas las suites `onyria_sublote_f4a`, `onyria_sublote_f4b`, `onyria_sublote_f4c` y `onyria_sublote_f4d` (`test_sublote_onyria_f4d.py`, timeout 120s) bajo `--perfil onyria` (**35 suites**).

## `Documentacion/`
- `Documentacion/EDICION_ONYRIA_TERRENO.md` — Registrados cierres, primitivas y verificaciones de los Sublotes F4-A, F4-B, F4-C y F4-D (cierre 100% Onyria: `384/384`).
- `Documentacion/CAMBIOS_FINALES_ONYRIA_F4.md` — Este registro de archivos finales por carpeta.

## `Documentacion/jugabilidad/`
- `Documentacion/jugabilidad/ONYRIA_COBERTURA.json` — Manifiesto regenerado (`384/384` completas, `0` parciales, `0` pendientes, `757` cláusulas, `932` tests, `0` completas sin test por cláusula, `0` textos divergentes).
- `Documentacion/jugabilidad/ONYRIA_COBERTURA.md` — Resumen Markdown regenerado del manifiesto de cobertura.
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` — Registrados los dictámenes `AMB-453` (F4A-1), `AMB-454` a `AMB-456` (F4B-1/F4B-2/F4B-3), `AMB-457`/`AMB-458` (F4C-1/F4C-2) y `AMB-459`/`AMB-460`/`AMB-461` (F4D-1/F4D-2/F4D-3).
