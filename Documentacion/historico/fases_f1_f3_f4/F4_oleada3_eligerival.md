# F4 oleada 3 / D.ELIGERIVAL: elecciones del rival dentro de un efecto (2026-11-03)

Pieza `D.ELIGERIVAL`. Estado: **N1, N2 y N3 hechos (2026-11-03)**; quedan solo #229 (bucle por carta) y #021/#040 (mezclan respuesta y modos). Orden en
`F4_oleada3_estado.md` §4.

## 1. Qué pide el texto

| Carta | Cláusula |
|---|---|
| #154 Abadón | Al entrar, **tu oponente elige**: Descartar dos cartas de su mano o Desterrar una al azar de su mano |
| #020/#039 Caída del Alba | Nombra una carta y **tu oponente puede** Desterrar una carta de su mano con ese nombre |
| #021/#040 Gran Diluvio | «Cada jugador elige uno de sus Aliados y Baraja el resto» |
| #097 Pacto Sangriento | «Tu oponente convierte Aliados que controle…» (elección del controlador sobre cartas ajenas) |
| #104 Visión de Noé | «Cada jugador elige un Aliado de cada coste que controle» |
| #229 Santo, santo, santo | «tu oponente **puede** Desterrar cuatro cartas del tope de su Castillo» |
| #077 Moloch | «…como Oros controle **un jugador**» (elegir qué jugador se cuenta) |

## 2. Contrato técnico

### 2.1 Elección de modo/opción contestada por el rival

`elegir_entre` acepta `quien_elige`:

| Valor | Quién contesta | Quién ejecuta la opción |
|---|---|---|
| `controlador` (defecto) | el controlador del efecto | el controlador |
| `rival` | el rival del controlador | el controlador (`jugador_programa`) |

La elección se crea con `EleccionPendiente.jugador = elector` y
`jugador_programa = controlador`; `_resolver_eleccion` reanuda el
`paso_pendiente` a cargo del controlador. Así «tu oponente elige» no cambia de
dueño el efecto.

### 2.2 Elección de carta ajena

Los verbos con destinatario (`descartar`, `botar`, `desterrar`) ya aceptan
`a: rival` y `quien_elige`; el destinatario elige sus propias cartas salvo que
el texto diga que elige el controlador (`quien_elige: controlador`, #257).
`desterrar` admite `al_azar` para «Destierra una carta al azar de su mano»
(#154): no abre elección y usa RNG una sola vez (`rng.sample`).

`desterrar` admite además `nombre_nombrado` (índice del nombre que la fuente
nombró este turno): «una carta de su mano con ese nombre» (#020/#039). Para
las opciones del rival dentro de un Talismán, `_validar_constructores_talisman`
permite `elegir_entre` **solo con `quien_elige: rival`** (CP-081 sigue
prohibiendo la elección del controlador en el Paso E).

### 2.3 Cada jugador elige (N2, hecho)

`elegir_cada_jugador {por_coste}` abre una elección por jugador, empezando por el
del turno (APNAP). Cada jugador elige un Aliado que controla —uno por coste si
`por_coste`— y el resto de ese grupo se baraja en su Castillo (cada uno al de su
dueño). Al terminar, `game._cada_jugador_barajadas` guarda cuántas barajó cada
jugador y la condición `barajadas_cada_jugador {de, min, max}` lo consulta.

## 3. Ambigüedades

- **AMB-047** — #154 «tu oponente elige entre Descartar dos cartas o Desterrar
  una al azar»: ¿puede elegir una opción que no haría nada (p. ej. sin Mano)?
  Default: **se ofrecen las dos opciones**; la elegida se resuelve en la medida
  de lo posible y, sin cartas, no hace nada. Reversible en `elegir_entre`.
- **AMB-048** — `desterrar al_azar` con menos cartas que `n`: ¿falla o
  destierra las que haya? Default: **destierra las que haya** (regla de
  suficiencia solo para costes).
- **AMB-049** — #104 «un Aliado de cada coste que controle»: ¿el coste
  impreso o el coste en juego con modificadores? Default: **el impreso** (evita
  que un modificador de coste cree o elimine grupos).

## 4. Encargos

1. **N1 — Elección del rival.** Hecho: `elegir_entre.quien_elige: rival`,
   `desterrar.al_azar`; **#154 Abadón completa** (ETB que el rival contesta +
   respuesta que sube un Tótem para cancelar una habilidad).
2. **N2 — Cada jugador elige.** Hecho: constructor `elegir_cada_jugador`
   (`por_coste`), una elección por jugador en APNAP, baraja el resto del grupo y
   publica las barajadas por jugador; condición `barajadas_cada_jugador`.
   **#104 Visión de Noé completa**. #021/#040 siguen bloqueadas: mezclan un modo
   de respuesta (`anular` en el Paso D) con modos normales y su reducción de
   coste por descartes (D.COSTE), así que no se pueden declarar con `elige`.
3. **N3 — Elecciones de carta ajena.** Hecho para **#020/#039 Caída del Alba**
   (**completas**): el rival elige con `elegir_entre quien_elige: rival` si
   Destierra una carta de su mano con el nombre elegido (`desterrar
   nombre_nombrado`), y `si` con `hecho_previo negar` decide si el controlador
   busca dos. Pendientes #229 (bucle por carta con opción del rival) y #077
   (elegir qué jugador se cuenta).
   **#077 Moloch completa** (D.ELIGERIVAL/D.CANT): la activada declara
   `momentos: [vigilia_propia, fase_final_propia]` (excepcion expresa a
   ECL-020 Q3, AMB-051), pregunta que jugador cuenta sus Oros con
   `elegir_entre` (AMB-052) y baraja hasta N de ambos Cementerios con
   `barajar` + `conteo` y `de: cualquiera`.
   `tests/test_cartas_A4.py` deja de probar #020/#039 como parciales:
   comprueba que ya son jugables y que se Destierran al jugarlas,
   resolviendo la eleccion del nombre y la del rival.
