# F3 etapa 7B: conversión con habilidad concedida

Sin commits. Criterios: ECL-008 D1/D4/D5 y P1 (`F3_adopciones.md`, que manda), ECL-013 (silencio), ECL-014 (momentos por defecto), ECL-022. CP nuevos: **CP-075** (la habilidad concedida se añade a la caja de texto y dura la conversión, ECL-008 D4) y **CP-076** («Fuerza igual a su coste» se fija al resolver, ECL-008 D5/P3). Último CP usado: CP-076.

## Alcance y cambios

- **Verbo `convertir` (`efectos.py`):** nuevos parámetros
  - `habilidad`: el **nombre** de una entrada de la sección `concedidas` de la carta que convierte (lo normal: el texto concedido es suyo, definido en su programa) o una declaración directa (fixtures). Claves admitidas: `activadas`, `programa` (disparadas; sin `etb`, porque convertir no es entrar en juego), `continuas`, `restricciones`, `keywords`, `texto`. Se valida entera **antes** de convertir (`_validar_habilidad_concedida`) y las `concedidas` del catálogo se validan al cargar la partida. No se admiten: activadas con `respuesta`, continuas que silencian o protegen la habilidad, `costes_adicionales`, y combinarla con `sin_habilidad`.
  - `zona: "oro_pagado"` (con `a: "oro"`): «ponlo en tu Oro Pagado» (#151). Una sola reubicación; conserva el turno de entrada (CP-071).
  - `fuerza: "coste"`: «de Fuerza igual a su coste» (#143), fijada al resolver (CP-076).
- **Modelo (`cards.py`, `state.py`):** la habilidad concedida vive en el efecto `conversion` (`datos["concedida"]`), así que **hereda duración, purga al salir del juego (ECL-008 P1) y conservación al moverse dentro del juego**. `Conversion.concedida` la expone; `conversiones_con_habilidad(inst)` lista los efectos vigentes. Las palabras clave concedidas se añaden como un efecto de palabras clave con la misma duración (`keywords_efectivas`, que ya las anula con el silencio y respeta la protección).
- **Rutas comunes (`game.py`, `continuas.py`):**
  - `Game.entrada_concedida(inst)` (pura) reúne las `activadas` y `programa` concedidos. `_activadas_de` las suma a las impresas (la impresa gana si repite clave) y `registrar_habilidades_de` registra las disparadas concedidas; se re-sincroniza al conceder y al expirar (callback `GameState._callback_concesion_cambia`).
  - `continuas.declaraciones_concedidas` añade las continuas y restricciones concedidas a `_auras_de_calc` y `restricciones_activas` (se construyen una vez por efecto).
  - El silencio y la protección «no puede perder su habilidad» actúan por las consultas habituales (`puede_activar_habilidades`, `puede_disparar_habilidades`, `silenciada`, `keywords_efectivas`), sin código nuevo: la habilidad concedida desaparece con el silencio y vuelve al terminar.
  - `_declaraciones_continuas` y `_declaraciones_restricciones` se extrajeron de los cargadores (misma lógica, ahora reutilizable).
- **Catálogo (`datos/programas/F3_convertir.json`, `extensiones`):** **#143 Puerta del Firmamento pasa a `completo_carta: true`** con su segunda activada («Una vez por turno, puedes convertir un Tótem en un Aliado de Fuerza igual a su coste y con la habilidad “Furia”, por el turno»): objetivo Tótem en el Paso A (cualquier controlador), `fuerza: "coste"`, `duracion: "fin_de_turno"` y `habilidad: "furia"` (entrada `concedidas.furia`). La primera activada (A7) no se tocó. `tests/test_cartas_A7.py` y `tests/test_programas.py` actualizados a «completa».

## Selección de cartas (texto leído en `myl_vigilantes.sqlite`)

| Carta | Estado |
|---|---|
| #143 Puerta del Firmamento | **Conectada y completa** (palabra clave concedida + Fuerza = coste + «por el turno») |
| #151 Azi Demoniaco | **No conectada.** Mecanismo cubierto con fixture (Oro Pagado, disparada de Fase Final concedida, expiración). Falta «No puede salir del juego» como continua (hoy solo existe el marcador de instancia `no_puede_salir_hasta_turno`; las 5 cartas #085, #134, #151, #213, #244 lo piden) y que la activada «convierte este Aliado» no sirva a un Oro (tipo requerido) |
| #152 Azi del Abismo | **No conectada.** Falta «Reduce el daño recibido por tu Castillo» (D.DANO) y el coste «Descarta una carta de tu mano para convertir» (D.COSTEDECL); la habilidad concedida y la expiración se cubren con fixture |
| #288 Lucha Celestial | **No conectada.** Falta la continua desde el Cementerio («Si está en tu Cementerio y controlas dos o más Tótem…», D.CONTCEM). Palabra clave + activada concedidas probadas con fixture |
| #289 Los Olvidados | **No conectada.** Falta «Cuando se resuelva, conviértelo en un Tótem sin habilidad…» (etapa 7C). La disparada concedida («Al comienzo de tu Vigilia…») probada con fixture |

Ninguna otra carta cambia de `completo_carta`.

## Pruebas

- `tests/test_convertir_concedida.py` (40, motor + escenarios de #151, #152, #288, #289): palabras clave, activadas (oferta, resolución, una vez por turno, expiración, silencio, protección, se añade a la impresa, clave repetida, salir del juego purga, mover dentro del juego conserva), disparadas (Fase Final concedida, expira, silenciada, salió del juego, solo en mi Fase Final), continuas y restricciones concedidas, parámetros y validación (por nombre, inexistente, `etb`, `respuesta`, silencia/protege, `sin_habilidad` + habilidad, zona), dos conversiones, definición intacta, CP-075 solo auditoría, consultas puras y flujo de punta a punta (activada con objetivo del Paso A que concede una habilidad de su propia entrada).
- `tests/test_cartas_F3_convertir_concedida.py` (11): una prueba por cláusula de #143 (`test_c143_*`).
- Ambas registradas en `tests/run_all.py`.
- **Roja:** contra el motor previo (`git stash` de `myl/`), `test_convertir_concedida` falla 38 de 40 (el resto no usa el mecanismo) y `test_cartas_F3_convertir_concedida` 10 de 11.

## Resultados

- `python tests/run_all.py`: **141/141** suites (139 previas más `convertir_concedida` y `cartas_F3_convertir_concedida`), 859,2 s, ejecutado una vez al final sin cambios posteriores en el motor.
- `tests/test_costes.py` OK (194 aserciones); `unittest` de criterios y trazabilidad: 68 OK; validador (133 filas, 103 enlaces) y `--self-test` OK; `py_compile` de los archivos tocados OK; `tools/auditar_partidas.py` sin hallazgos; `tools/generar_reimpresiones.py --check` OK; `tools/metricas_catalogo.py --estricto` OK.
- Huellas de referencia: sin cambios, no se regeneró nada. Documentación de CP-075/CP-076 actualizada (fichas, matriz, plan de trazabilidad, registro de eventos, README, índice ECL, `CONTEXTO_AGENTES.md`, `01_arquitectura.md`; constantes del validador 133 filas y 103 enlaces).

## DUDAS (sin decidir; conservador aplicado) — para el Especialista junto con las de 7A

1. **Dos conversiones.** Se aplicó: cada concesión dura lo que su conversión; una conversión posterior no retira la concesión de la anterior (coherente con 7A: la permanente subyacente se conserva al expirar la temporal). Alternativa: la última conversión sustituye también las habilidades concedidas.
2. **Concesión sobre una carta silenciada o protegida.** Se concede igualmente y el silencio la suprime mientras dure; con «no puede perder su habilidad» se conserva. No hay dictamen específico (ECL-008 D1 solo habla de las ya concedidas).
3. **Tipo requerido por la habilidad concedida o impresa.** Convertir dice que la carta «no podrá utilizar sus habilidades que requieran un tipo diferente» (`08_glosario.md:141-142`), pero el motor no tiene hoy una marca de tipo requerido en las activadas: p. ej. la activada de #151 «convierte este Aliado» seguiría ofrecida siendo un Oro. Es un hueco, no se resolvió; bloquea conectar #151.
4. **«No puede salir del juego» concedido** (#151): no existe como continua. Si se implementara como restricción, hay que decidir su interacción con las que ya usan el marcador `no_puede_salir_hasta_turno`.
5. **Habilidad concedida con objetivos de Paso A y `ref`.** La declaración inline en los parámetros del verbo no puede llevar `ref` (los validadores recorren el programa entero); por eso el texto concedido se declara en `concedidas` y se cita por nombre. No es una regla, solo un límite de formato.
6. **«Su coste» en «Fuerza igual a su coste».** Se toma el coste efectivo (impreso más modificaciones vigentes) sin el recargo de jugar la carta, mínimo 0 (ECL-008 D5, media-baja). Hay dudas si un recargo o una reducción concurrente cuenta.
7. **Tótem convertido que ya estaba en la Línea de Apoyo con Armas anexadas:** el comportamiento de Armas es el de la etapa 6 (ninguna carta del catálogo lo usa con esta concesión).
8. **«Cualquier controlador» en #143:** «un Tótem» se modeló como de cualquier jugador (también del oponente) por el principio «sin indicación, propio o rival» (ECL-014 Q1); la carta convertida sigue bajo su controlador.
9. **Propiedad de la concesión (quién es «tú» en el texto concedido).** Se deja que la habilidad concedida se lea como cualquier otra de la carta: «tu» es su controlador **actual**, no quien convirtió (#289 concede «Al comienzo de tu Vigilia, tu oponente Roba…» a una carta oponente; solo se probó que la disparada queda registrada bajo ese controlador, no su despacho en la Vigilia). No hay dictamen.

> **Nota (2026-10-18):** las dudas de este registro quedaron resueltas por ECL-023 (adopción en `F3_adopciones.md`); aplicación y pruebas en [F3_ecl023.md](F3_ecl023.md).
