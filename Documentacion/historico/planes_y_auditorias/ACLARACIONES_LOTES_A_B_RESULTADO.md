# Resultado de los lotes A y B — portar Armas

**Fecha:** 2026-11-07. **Insumo:** `ACLARACIONES_LOTES_A_B_PORTAR_ARMAS.md`.
**Alcance ejecutado:** lote A y lote B. **Lote C intacto.**
**Commits:** `deb69b5` (A) y `ea3e9b0` (B).

## 1. Matriz de casos A/B

| Caso | Regla esperada | Resultado anterior | Resultado nuevo | Test de regresión | Commit | Estado |
|---:|---|---|---|---|---|---|
| 1 | Jugar un Arma ordinaria en Vigilia sobre Aliado propio o rival | Solo Aliados propios por defecto; rival solo con texto especial | La jugada ordinaria ofrece ambos; el rival entra conservando dueño y tomando el control del portador | `test_arma_ordinaria_sobre_aliado_propio_y_oponente` | `A1` | CERRADO |
| 2 | «Un Aliado» sin condición de controlador admite rival | No | Sí, salvo restricción escrita | `test_arma_ordinaria_sobre_aliado_propio_y_oponente` | `A1` | CERRADO |
| 3 | «Un Aliado que controles» rechaza rival | Sí (por defecto) | Se mantiene mediante declaración `portadores: "propios"` | `test_restriccion_escrita_solo_propios_rechaza_rival`; T1 previo | `A1` | CERRADO |
| 4 | «Juega un Arma sin pagar su coste» respeta el mismo alcance | Solo propios salvo Zadquiel | Usa la declaración de la carta; rival permitido si el texto no lo limita | `test_jugar_sin_coste_sobre_rival` | `A1` | CERRADO |
| 5 | Permiso temporal no amplía ilegalmente el momento ni restringe el portador | Alcance propio | Permiso temporal independiente; el portador rival es válido | `test_permiso_temporal_no_restringe_al_portador_rival` | `A1` | CERRADO |
| 8 | Requisito inicial de Fuerza/coste/raza al portar | No soportado | `requisitos_portador` declarativo, comprobado al portar | `test_requisito_inicial_de_fuerza_se_comprueba_al_portar`; `test_requisito_inicial_de_coste_se_comprueba_al_portar`; `test_requisito_inicial_de_raza_se_comprueba_al_portar` | `B1` | CERRADO |
| 9 | Al jugar A su Arma sobre un Aliado de B: dueño A, control del Arma = controlador del portador | Solo ruta Zadquiel | Igual en la jugada ordinaria | `test_arma_ordinaria...`; `test_control_y_disparada...` | `A1` | CERRADO |
| 10 | Portar no genera un evento ficticio de ganar control | No se confundía | Se mantiene: no hay `control_cambiado`; el controlador se fija al entrar | `test_control_y_disparada...` | `A1` | CERRADO |
| 11 | Activación y pago del Arma los hace su controlador, no su dueño | Correcto en la ruta Zadquiel | Correcto en la jugada ordinaria | `test_control_y_disparada_usan_al_controlador_del_portador` | `A1` | CERRADO |
| 12 | «Tu oponente Bota» usa el rival del controlador del Arma | Correcto internamente | Se conserva | `test_disparada_de_ataque_usa_al_controlador_del_portador` | `A1` | CERRADO |
| 13 | «Tus Aliados ganan 1» beneficia a los Aliados del controlador del Arma | Correcto internamente | Se conserva | `test_aura_continua_usa_al_controlador_del_portador` | `A1` | CERRADO |
| 14 | «Cuando el portador ataque, Roba» lo resuelve el controlador del Arma | Correcto internamente | Se conserva | `test_disparada_de_ataque_usa_al_controlador_del_portador` | `A1` | CERRADO |
| 15 | «En tu Vigilia» se lee desde el controlador del Arma | Correcto internamente | Se conserva | `test_control_y_disparada...` | `A1` | CERRADO |
| 16 | Si cambia el controlador del portador, el Arma lo acompaña | Correcto | Se conserva | `test_control_ganar::test_las_armas_siguen_al_portador` | `A1` | CERRADO |
| 18 | Recuperar control con prohibición deja el Arma sin portador y va al Cementerio de su dueño | No soportado | Implementado en la ruta de cambio de control | `test_recuperar_control_con_prohibicion_envia_arma_al_dueno` | `B3` | CERRADO |
| 20 | Sin permiso, una segunda Arma se rechaza | Sí | Se mantiene | `test_sin_permiso_la_segunda_arma_se_rechaza` | `B2` | CERRADO |
| 21 | Con capacidad 2, se permiten dos Armas y se conserva el orden | No soportado | Implementado; orden de anexión | `test_capacidad_dos_permite_segunda_arma_y_conserva_orden`; `test_poner_en_juego_lote_dos_armas_capacidad_dos_entran`; `test_poner_en_juego_lote_tres_armas_capacidad_dos_recorta` | `B2` | CERRADO |
| 22 | Al perder capacidad, permanece la última y las demás van al Cementerio de sus dueños | No soportado | Implementado; conserva las últimas | `test_perder_capacidad_conserva_la_ultima_y_excedente_al_dueno`; `test_revalidacion_aplica_limite_uno_sin_declaracion`; `test_poner_en_juego_lote_dos_armas_capacidad_uno_sin_exceso` | `B2` | CERRADO |
| 23 | «No puede portar Armas» se mantiene en jugar y poner en juego | Jugada ordinaria probada | Sin cambios de regla; el camino de efecto comparte `_validar_portador_arma` | T1 `test_aliado_atacante_con_prohibicion...` | `A1` | CERRADO (regresión) |
| 24 | Un requisito continuo se reevalúa; uno inicial no | No soportado | `requisitos_portador_continuos` reevaluado; el inicial no se deshace | `test_requisito_inicial_no_se_revalida...`; `test_requisito_continuo_se_reevalua...` | `B1` | CERRADO |
| 48 | La continua de Indestructible está activa antes de la disparada de entrada | No probado | La prueba confirma que el portador sobrevive al ETB | `test_continua_de_indestructible_actua_antes_del_etb` | `B4` | CERRADO |
| 17 | Prohibición de ganar control en el momento inicial de jugar el Arma | — | **No tocado (lote C)** | — | — | FUERA DE ALCANCE |

## 2. Código cambiado

### Lote A — selección de portadores

- `myl/engine/game.py`
  - `_PORTADORES_ARMA`: nuevos alcances `cualquiera`, `propios`, `oponentes`,
    `fuente_y_oponentes`.
  - `_normalizar_portadores_arma`: `None` → `cualquiera`; alias `ambos`,
    `todos`, `rival`, `rivales`.
  - `_portadores_de_arma`: lee la declaración `portadores` del JSON de la
    carta; si no existe, `cualquiera`.
  - `_validar_portador_arma`: admite propios y rivales según el alcance;
    conserva la comprobación de colección física (controlador == colección),
    la prohibición de portar, el tipo Aliado y la línea.
  - `_portadores_legales_arma`: enumera propios, rivales o ambos según el
    alcance, con orden Defensa → Ataque.
  - `_jugar_carta`: `portadores=None` resuelve la declaración de la carta. La
    jugada ordinaria ya no exige `autorizado_por_efecto` para el alcance
    general.
  - `acciones_legales` y `puede_jugar_por_efecto` usan el mismo alcance
    declarado, de modo que la oferta y la ejecución coinciden.
- `myl/engine/efectos.py`
  - El verbo `jugar` y sus rutas de resolución usan `portadores=None` por
    defecto; la carta decide. Se mantiene `fuente_y_oponentes` para #007/#048.
  - `poner_en_juego` usa la declaración de la carta al capturar portadores.
- `myl/engine/marcos.py`
  - `MarcoJugada.portadores` puede ser `None` y conserva el alcance resuelto.

**Preservado:** dueño ≠ controlador; al entrar en un Aliado rival el Arma
conserva su dueño y toma el controlador del portador. No se reescribió esa
semántica.

### Lote B1 — requisitos de portador

- Campos declarativos nuevos en la entrada de la carta:
  - `requisitos_portador`: se comprueban al portar.
  - `requisitos_portador_continuos`: se reevalúan al cambiar el estado.
- Claves soportadas: `fuerza_min`, `fuerza_max`, `coste_min`, `coste_max`,
  `raza`, `raza_slug`, `filtro` (nombre o filtro declarativo). Una clave
  desconocida falla cerrado.
- `_revalidar_armas` se ejecuta tras cada acción. Si un requisito continuo
  falla o el portador deja de ser Aliado, el Arma se desanexa y va al
  Cementerio de su dueño. Los requisitos iniciales no se revalidan.

### Lote B2 — múltiples Armas

- `Aura.capacidad_armas` y efecto declarativo `{"tipo": "capacidad_armas",
  "n": 2}`.
- `Game.capacidad_armas(portador)`: máximo entre 1 y las auras aplicables.
- `_validar_portador_arma`: usa la capacidad efectiva, no un límite fijo.
- `_revalidar_armas`: aplica **siempre** el límite por defecto 1, aunque
  ninguna declaración conceda capacidad. Si la capacidad baja, conserva las
  **últimas** Armas anexadas y envía las sobrantes al Cementerio de sus
  respectivos dueños.
- `poner_en_juego` en lote: usa la capacidad real del Portador (1 por
  defecto). Si varias Armas compiten por el mismo Portador, se abre una
  elección por el número exacto de huecos; las no elegidas van al
  Cementerio de su dueño **sin anexarse**. La validación previa al
  movimiento lleva además un contador de Armas previstas por Portador, de
  modo que ningún paquete puede exceder la capacidad de forma transitoria.
- Las Armas pueden tener dueños distintos; el arrastre usa `owner`.

### Lote B3 — control que invalida al portador

- `_mover_control`: antes de mover un Arma con el portador, consulta
  `prohibe_ganar_control(arma, nuevo)`. Si el nuevo controlador no puede ganar
  el control del Arma, la desanexa y la envía al Cementerio de su dueño.
- Sin prohibición, el Arma sigue al portador como antes.

### Lote B4 — continua antes de la entrada

- No fue necesario reescribir el motor: la continua ya está activa antes de
  resolver la disparada de entrada. Se añadió la prueba persistente con un
  Arma sintética que otorga Indestructible y tiene un ETB que destruye al
  portador.

#### B4.2 - fuente silenciada al entrar

La segunda comprobacion minima queda cubierta por
`test_fuente_silenciada_al_entrar_no_aplica_la_continua`:
`entrada_sin_habilidad` hace que el Arma entre sin habilidad antes de capturar
su ETB y de presentar su continua. La prueba verifica que el portador no gana
Indestructible y que puede ser destruido; no se modifico el motor ni se fijo
una regla nueva de disparadas pendientes. El caso de una fuente silenciada
despues de una disparada ya declarada sigue siendo materia del criterio C3-50
del bloque C aceptado.

## 3. Pruebas realizadas

### Nuevas

- `tests/test_portar_armas_ab.py`: **28 pruebas** (A, B1, B2, B3, B4).
  Nuevas en esta revisión: requisito inicial por **coste** y por **raza**
  (`raza` y `raza_slug`), límite por defecto 1 sin declaración, lote de
  `poner_en_juego` con dos Armas y capacidad 1 (sin exceso transitorio),
  lote con capacidad 2 (entran las dos) y lote de tres Armas con capacidad 2
  (recorta a dos y la tercera va al Cementerio de su dueño).
- `tests/test_buscar_jugar_armas.py`: se actualizaron las expectativas del
  portador rival y se añadieron dos pruebas de restricción escrita.
- `tests/paso_d_referencia.json`: regenerado por el cambio deliberado de la
  jugada ordinaria (A1) y la nueva revalidación de Armas. La referencia
  anterior era del comportamiento «solo propios».

### Comandos y resultados

```text
test_portar_armas_ab                28/28 OK
test_buscar_jugar_armas             30/30 OK
test_nombrar                        26/26 OK
test_control_ganar                  58/58 OK
test_arrastre_armas                 35/0 OK
test_armadura_celestial             12/12 OK
test_espada_divina                   8/8 OK
test_cartas_oleada1_continuas       49/49 OK
test_programas                    2701/0 OK
test_costes                        242/0 OK
test_paso_d                         73/73 OK
test_auditor                        81/0 OK
test_convertir                      38/38 OK
test_auditoria_habilidades          16/16 OK
test_auditoria_habilidades_catalogo 13/13 OK
test_cartas_A1                      38/38 OK
30/30 suites dirigidas              OK
```

**L3 completa** (308 suites, jobs 6): **308/308, EXIT=0**, 1235,6 s.
**L4 completa** (`--perfil completo`, jobs 10): **309/309, EXIT=0**, 2986,1 s;
incluye `determinismo_hashseed`, `fuzz` y `robustez_f1` (440,4 s).
**Auditoría semántica:** **150/150 partidas, SIN HALLAZGOS**.
**Métricas:** `metricas_catalogo --estricto` **EXIT=0, 302 entradas, 294
completas**.

Además se actualizaron:
- `tests/test_coste_poner_en_castillo.py`: el fixture de arrastre de dos Armas
  declara `capacidad_armas: 2`; sigue probando el arrastre y respeta el límite.
- `tests/test_poner_en_juego_etapa5.py`: el control posterior al pago en un
  portador rival es legal; el caso de capacidad sigue desviando el Arma.
- `tests/test_verificacion_fc274ea.py`: la oferta del Arma calcula el coste con
  el portador del Paso A; antes ofrecía con el coste sin objetivo y el ejecutor
  lo rechazaba.
- Rendimiento: caché de restricciones activas por hipótesis y por versión de
  estado, y caminos rápidos en `_revalidar_armas`; `f3_cierre` bajó a ~60 s y
  `robustez_f1` a ~130 s en L3 (382 s en solitario), sin timeouts.

## 4. Pendientes y límites

- **Lote C intacto.** No se modificaron los casos 6, 17, 35, 36, 39, 50, 54,
  55, 56, 57, 58, 59 ni 60.
- **Caso 17** (jugar un Arma sobre un jugador que tiene prohibido ganar control
  de cartas ajenas) sigue abierto y no se resolvió por analogía con B3.
- **B4.2** (fuente silenciada antes de la continua): cubierta por
  `test_fuente_silenciada_al_entrar_no_aplica_la_continua`. No se fijo una
  regla nueva de disparadas pendientes ni de fuentes silenciadas.
- **Requisitos iniciales** se leen de campos declarativos; las cartas actuales
  no los usan. Los fixtures sintéticos son solo de prueba.
- **Múltiples Armas** se limita a la capacidad declarada; no se implementó
  cambio voluntario de portador, intercambio de Armas ni inmunidad del Arma a
  la salida (fuera del alcance).
- No se añadieron cartas al catálogo. Sigue limitado a Ángeles y Demonios.

## 5. Confirmación de alcance

> Se trabajó únicamente en los lotes A y B. No se añadieron cartas ajenas a
> Ángeles y Demonios. No se fijaron nuevas reglas ni se implementaron
> correcciones de los casos del lote C.


## 6. Auditoria posterior a C (2026-11-08)

La auditoria de interacciones A/B posterior al bloque C confirmo:

- las 19 Armas siguen ofreciendo portador propio y oponente cuando su texto no
  restringe el controlador;
- A/B se mantiene con `test_portar_armas_ab` 28/28 y `test_portar_armas_b5`
  10/10;
- los criterios C aceptados no reabren A/B: el caso 17 fue adoptado
  posteriormente como C1-17 y se prueba en `test_c_bloque_aceptados`;
- L3 final 310/310 (1341,5 s), L4 final 311/311 (3286,4 s), auditoria
  150/150 sin hallazgos, metricas 302/294.

La referencia `tests/paso_d_referencia.json` no se modifico.
