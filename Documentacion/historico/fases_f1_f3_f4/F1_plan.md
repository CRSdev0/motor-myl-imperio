# F1 — Talismanes ordinarios, Paso D / Guerra de Talismanes, `anular` y `cancelar`

Plan elaborado por un sub agente planificador (2026-10-06) y adoptado por el director. Las referencias `archivo:línea` corresponden al commit `f6a7d84`.

## Decisión central

El Paso D (ventana de respuesta) se modela como una nueva clase de `EleccionPendiente` (`TipoEleccion.RESPUESTA`). Su continuación (el Paso E y lo exterior) viaja en `programa_restante`; no se crea una pila paralela. El DAR (Anexo 2, `08_glosario.md:572-603`) describe una **secuencia anidada de procesos A–E**, no una pila de efectos.

- `Game.en_curso: list[Marco]`, con dos tipos: `MarcoJugada` y `MarcoHabilidad`. Un único `_cerrar_marco()` es el que modifica `jugandose`.
- Acción nueva `NO_RESPONDER`, distinta de `PASAR_PRIORIDAD`.
- `_actor_de(accion)`: si hay una elección pendiente, el actor es su dueño; si no, `quien_decide()`.
- Dos modos de ventana:
  - `solo_si_hay_respuesta`: se cierra sola cuando nadie tiene respuesta legal. Es el modo de simulación y exige consultas puras.
  - `siempre`: siempre pregunta, para no filtrar información al frontend.
- `anular`: marca el marco; en el Paso E la carta va al Cementerio sin programa ni ETB. Cuenta como jugada y su coste no se devuelve.
- `cancelar`: marca el `MarcoHabilidad`. El coste queda pagado y el uso, consumido.

## Defectos latentes a corregir primero (Etapa 0)

- **B1:** `quien_decide()` ignora las elecciones pendientes, y `Game.jugar()` falla si la elección es del rival.
- **B2:** `auto_avanzar()` avanza aunque haya elecciones pendientes.
- **B3:** las lecturas de Mano (descartar, barajar, desterrar, poner_en_juego) no excluyen cartas `jugandose`.
- **B4:** `puede_activar_habilidad` escribe en el log, así que `acciones_legales` no es pura.
- **B5:** `_disparar` sigue recorriendo disparadores aunque uno deje una elección pendiente.

## Etapas

| Etapa | Alcance | Criterio de cierre |
| --- | --- | --- |
| 0 | B1–B4 | Pruebas rojas previas: elección del rival dentro de `Game.jugar`, elección en `ASIGNACION_DANO`, carta jugándose en Mano por verbo |
| 1 | Talismán ordinario sin objetivos desde Mano en Vigilia; evento `jugada_declarada`; contador `jugadas_este_turno`; ajustar auditor R20 y prueba C7 | Permanece en Mano `jugandose` mientras resuelve; va al Cementerio sin ETB; un pago rechazado no muta nada |
| 2 | Guerra de Talismanes con jugadas; `guerra_tras_jugada`; 2b: activadas en Guerra con `momentos` | Empieza el defensor, se alternan y dos pases cierran; jugar reinicia los pases |
| 3 | Objetivos del Paso A (ranuras, captura uid/identidad, revalidación en E); `destruir.carta` | Un objetivo inválido solo hace fallar su parte; sin candidatas, la carta no se ofrece |
| 4 | Marcos y Paso D vacío (cambio estructural) | En modo automático, log y RNG idénticos en partidas sembradas antes y después |
| 5 | `anular`, inmunidades, `destino_si_anulado` | Matriz de anulación (Talismán, Aliado, Tótem, desde Castillo, contrarrespuesta) |
| 6 | `cancelar`; 6b: Paso D en disparadas (tras `pagar_coste_disparador`, corrigiendo B5) | Coste pagado y uso consumido; la matriz CP-001 sigue en PASS |
| 7 | Fuzz y regresión con fixtures de Talismanes en ambos modos | 0 bucles; auditor limpio |

## Formato JSON propuesto

Se amplía `resolucion_talisman` con:

- `objetivos_declaracion` (ranuras `clave`/`clase`/`zonas`/`de`/`filtro`/`n`/`minimo`);
- referencias `{"ref": "o1"}`, admitidas solo en una lista cerrada de verbos;
- `destino_final` y `destino_si_anulado`;
- `momentos`;
- `respuesta`;
- `inmunidades`.

Hasta que se autorice ampliar el catálogo, las pruebas inyectan fixtures sobre definiciones reales.

## Cartas de prueba

- #169 Primer Sello (etapa 1)
- #193 Expulsar del Edén (etapas 2/3)
- #273 Pecado Original (etapa 3)
- #041 Visión de Enoc (etapa 5)
- #275 Aniquilar Titanes (etapa 5)
- #195 Invocar Anfibios (etapa 6)

## Dudas reglamentarias

Q1–Q13 se envían al Especialista Claude como ECL-004–006. Q14–Q16 (respuestas a eventos que no son jugadas, la prevención y el umbral del 0 %) quedan fuera de F1.

| # | Duda |
| --- | --- |
| Q1 | ¿«Sólo una carta» en el Paso D significa una respuesta por jugador y ventana, o alternancia hasta dos pases? ¿Puede responder el controlador? |
| Q2 | En la Guerra, ¿jugar o activar cede la prioridad? |
| Q3 | ¿Qué cuenta como respuesta válida en el Paso D? |
| Q4 | ¿Puede usar activadas el jugador sin turno durante la Guerra? ¿Qué significa «una vez en tu turno»? |
| Q5 | ¿Una disparada puede anular en el Paso C? ¿Hay Paso D para una carta ya anulada? |
| Q6 | ¿Qué pasa con objetivos que desaparecen o vuelven como copia nueva? |
| Q7 | Si se anula un Talismán jugado desde el Castillo, ¿cuándo se produce la derrota? |
| Q8 | ¿Cuál es el destino al anular «cuando lo juegues, destiérralo» o «cuando se resuelva, barájalo»? |
| Q9 | ¿Una carta anulada cumple «juega X» para Buscar y para `luego`? |
| Q10 | ¿Se devuelve el coste al anular? |
| Q11 | ¿Se puede cancelar el efecto de un Talismán? ¿Qué es la habilidad de una carta fuera del juego (#195)? |
| Q12 | ¿Los ETB y demás disparadas tienen Paso D propio? ¿Cómo se combina con APNAP? |
| Q13 | ¿Cuándo se comprueban las inmunidades a anular o cancelar? |
