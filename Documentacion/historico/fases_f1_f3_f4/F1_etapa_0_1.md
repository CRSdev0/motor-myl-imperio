# F1 Etapas 0 y 1 — control y Talismán ordinario sin objetivos

Implementado el 2026-10-06 sobre `f6a7d84`+. Parte del intento interrumpido «F1 etapa 0 parcial» (`git stash`, no borrado): se reutilizaron, tras revisarlas, las partes de B2 y B4 y la base de B1.

## Alcance

- **Etapa 0:** defectos latentes B1–B4 (ver `F1_plan.md`). B5 queda para la etapa 6.
- **Etapa 1:** jugar Talismanes ordinarios sin objetivos desde la Mano en `VIGILIA_LIBRE`. Solo si tienen `resolucion_talisman` válida (programa no vacío, `objetivos_declaracion: []`) y el coste es pagable. No se amplía el catálogo (`datos/programas_6b.json` no contiene ninguna) ni se toca `completo_carta`. Las pruebas inyectan fixtures sobre definiciones reales (#169 Primer Sello).

## Cambios

**B1.** `Game.quien_decide()` devuelve el dueño de `elecciones[0]` si hay elección pendiente (y no hay mulligan). `Game.jugar()` ya no falla cuando la elección es del rival, porque pregunta a `quien_decide()`. No hizo falta `_actor_de()`; queda para la etapa 2 cuando exista la prioridad separada.

**B2.** `auto_avanzar()` retorna si hay elecciones pendientes, de modo que un TP no decisorio (p. ej. `ASIGNACION_DANO`) no avanza con un efecto a medio resolver.

**B3.** Una carta `jugandose=True` en la Mano no es candidata ni movible por:
- `descartar` (candidatas, resolución de la elección y `Game.descartar_varias`, que ahora rechaza con `GameError`);
- `barajar` desde Mano (candidatas, modo `carta=` y resolución de la elección);
- `desterrar` desde Mano (candidatas, modo `carta=` y resolución);
- `poner_en_juego` desde Mano (ya estaba protegido; queda cubierto por prueba);
- costes de Mano (`costes.py`): las candidatas ya filtraban; se corrigió la prueba de escasez, que revelaba y contaba la carta en juego;
- `GameState.mostrar_mano_publicamente` omite la carta jugándose (ya es pública por la declaración).

**B4.** `puede_activar_habilidad` es pura: nueva `_evaluar_activacion()` devuelve un tercer valor con la declaración no soportada. El log `habilidad_activacion_no_soportada` se escribe ahora solo en el punto de activación (`_validar_contexto_activacion`). Tampoco limpia ya `habilidades_usadas` de un turno anterior (se sobrescribe al reactivar).

**Etapa 1.**
- `_acciones_jugar()` ofrece Talismanes de la Mano con `resolucion_talisman` válida, coste efectivo pagable y sin `jugandose`.
- `_jugar_carta()` y `_validar_resolucion_talisman()` abren la ruta Mano (jugada ordinaria: sin `autorizado_por_efecto`, solo en `VIGILIA_LIBRE` y por el jugador del turno). Una autorización de efecto con origen Mano sigue rechazada; Buscar→jugar y desde Castillo no cambian (D25/CP-008/CP-039).
- La carta permanece en la Mano con `jugandose=True` mientras resuelve y cierra al Cementerio (o `destino_final`) por `_finalizar_talisman_jugado`, sin ETB.
- Evento público `jugada_declarada` (`carta`, `nombre`, `tipo_carta`, `origen`) en toda jugada, tras validar y antes del pago, junto al `carta_jugada_declarada` existente de Buscar.
- `PlayerState.jugadas_este_turno`: se incrementa justo tras el pago (final del Paso B) para toda carta jugada por la ruta común, y se reinicia al empezar el turno del jugador (junto a `jugadas_sin_coste_este_turno`).
- `tools/auditar_partidas.py` R20: un Talismán en `carta_jugada` ya no es error; lo es si queda en una zona de juego. Acepta `"talisman"` y `CardType.TALISMAN.value`.
- `tests/test_jugar_cartas.py` C7: ahora comprueba que un Talismán sin `resolucion_talisman` se rechaza (mensaje con `resolucion_talisman`) y no se ofrece. `tests/test_auditor.py`: el caso R20 sintético ahora mueve el Talismán a una zona de juego; se añade el negativo legal.

## Criterios aplicados

- **ECL-005 Q9 (confianza media, adoptado):** una carta cuenta como jugada desde el final del Paso B. El contador se incrementa tras el pago, aunque la partida termine o el efecto aborte; un pago rechazado no cuenta.
- ECL-005 Q10: ningún coste se devuelve (no hay anulación aún; el aborto de efecto no devuelve el coste).
- DAR 6.34-36 / AGENTS §2.4: carta jugándose no interactuable.
- No se aplicó ninguna interpretación fuera de F1_adopciones/ECL/CP, salvo las decisiones conservadoras de la sección «Dudas abiertas».

## Pruebas nuevas

- `tests/test_f1_control.py` (14): B1 (2), B2 (1), B3 (7: un test por verbo, costes y coste con suficientes elegibles), B4 (4, incluida pureza de `acciones_legales` en 3 partidas sembradas de 400 pasos).
- `tests/test_talismanes_ordinarios.py` (21): oferta, jugar desde Mano, sin ETB, `destino_final`, protección durante una elección propia, aborto, pago rechazado sin mutación, vetos (autorización de efecto, rival, fuera de Vigilia), Buscar→jugar intacto, evento y contador (incluido reinicio entre turnos), auditor R20.
- Registradas en `tests/run_all.py` como `f1_control` y `talismanes_ordinarios`.

## Roja resumida

Ejecutadas las pruebas nuevas contra `git archive HEAD` (sin cambios de motor): `test_f1_control` 8 fallos + 1 error de 14 (B1: `quien_decide` 0≠1 y «Sin acciones legales para P0»; B2: el TP avanzó a `PONER_ORO`; B3: descartar, barajar, desterrar y coste de barajar ofrecían/revelaban la carta jugándose; B4: la consulta escribía log y borraba `habilidades_usadas`); `test_talismanes_ordinarios` 1 fallo + 15 errores de 21 (no se ofrecía, `jugadas_este_turno` inexistente, la Mano estaba rechazada).

## Resultados finales

- `python tests/run_all.py`: 76/76 suites en 111,3 s, 0 FALLA (incluye fuzz y regresión).
- `python tests/test_costes.py`: 194 aserciones, 0 fallos.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 tests OK.
- `validar_matriz_integracion_avisos.py` y `--self-test`: OK.
- `py_compile` de los módulos y pruebas tocados: OK.

## Dudas abiertas / observaciones

1. **Alcance del evento `jugada_declarada`:** se emite para toda jugada (Aliado, Tótem, Arma, Talismán; ordinaria y por Buscar), no solo para Talismanes. Incluye `nombre` y `tipo_carta` porque declarar hace pública la carta (como `carta_jugada_declarada`).
2. **Alcance del contador `jugadas_este_turno`:** cuenta toda carta jugada por `_jugar_carta` (también Buscar→jugar), por el jugador que juega. Es la lectura más literal de Q9; si el especialista quiere solo jugadas ordinarias, es un cambio de una línea.
3. **Vigilia propia:** la jugada ordinaria de un Talismán exige `VIGILIA_LIBRE` y `jugador == turno_de`. Los Aliados no tienen esa guarda en `_jugar_carta` (solo en la oferta); no se tocó. Los Talismanes desde Mano en Guerra de Talismanes llegan en la etapa 2.
4. **Auditor `tipo_carta`:** el log escribe `CardType.value` (`"Talismán"`, `"Aliado"`), pero R19/R20/R21 comparan con minúsculas sin acento (`"aliado"`, `"oro"`); esas comparaciones no disparan con logs reales. Solo se corrigió la rama de Talismán de R20. Conviene normalizar el campo en una tarea aparte (podría destapar hallazgos en fuzz/regresión).
5. **Auditor R02:** marca cualquier `robar` con n>0 en el turno 1, también el de un efecto de Talismán (falso positivo con fixtures que roban). Hoy el catálogo no tiene Talismanes jugables, así que no aparece en las suites.
6. `mirar`/`mostrar` sobre toda la Mano rival siguen incluyendo una carta `jugandose` (no estaba en B3; se reporta, no se tocó).
7. El comportamiento «el límite de mano cuenta la carta jugándose» no se modificó: es inalcanzable en medio de una jugada.
