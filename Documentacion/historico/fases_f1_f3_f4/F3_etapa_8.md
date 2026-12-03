# F3 etapa 8 — prevenir (subconjunto coherente)

Fecha: 2026-10-18. Criterio: ECL-009 D8-D10, Q15-Q16 y su adopción (`F3_adopciones.md`); CP-078. Entrega un **subconjunto**: prevenir efectos sobre cartas en el Paso D (jugadas de Talismán, activadas y disparadas) más la inmunidad «no puede ser prevenido». La ventana de evento queda diseñada y pendiente.

## Alcance implementado

- Categoría de respuesta `prevenir` habilitada (`categorias_respuesta_aplicables`), también para activadas que se juegan desde la Mano (`zona: "mano"`, p. ej. #128).
- Ranura `accion_prevenible` (Paso A de la respuesta, pública): el objeto es una carta en juego que el marco respondido afectará con certeza; `minimo` siempre 1 (con «hasta N» hay que elegir al menos uno); `origen: oponente` por defecto; se excluye la propia fuente si su coste la mueve (ECL-019 Q3).
- `Game.acciones_previstas(marco)` (pura): objetivos del Paso A de pasos con `ref` (`destruir`, `desterrar`, `barajar`, `perder_habilidad`, `convertir`) y `destruir_en` global sin `n`; nada tras un `luego`; los pasos con elección en el Paso E no cuentan como certeros (Q16.2). Los marcos guardan `programa`, `objetivos`, `prevenciones` y `en_e`.
- Verbo `prevenir` con `ref`: añade una `Prevencion` al marco respondido; revalida al resolver (misma copia en juego, marco abierto y prevenible); si falla emite `prevencion_sin_efecto` y no se traslada a la copia nueva (caso 25).
- Efecto: en el Paso E del marco prevenido (solo mientras es el más interior) `Game.puede_ser_afectado` devuelve «no» para el objeto protegido; así se omite solo lo prevenido (destruir, desterrar, barajar, perder habilidad, convertir; dirigidos y globales), el resto se resuelve, un marco totalmente prevenido queda «sin efecto» (no anulado) y no se devuelven costes. Evento público `accion_prevenida` y aviso CP-078 (solo auditoría) una vez por objeto.
- `inmunidades: ["prevenir"]` (carta, Talismán o activada/disparada): la respuesta no se ofrece (D10).
- Consultas puras (`acciones_previstas`, `puede_prevenir_marco`, `respuestas_legales`, `acciones_legales`).

## Cartas (`datos/programas/F3_prevenir.json`)

| Carta | Estado |
|---|---|
| #128 Hijo de la bestia | completa (dos activadas: en juego, o pagar un Oro y Desterrarlo de la mano) |
| #008 / #035 / #017 Lucifer | completas (prevenir o generar Oro para Aliados; juega un Aliado del Destierro oponente, Destierra dos del fondo, Roba) |
| #022 / #044 El Arca | parcial: solo la activada de prevención |
| #245 Custodios | parcial: prevención pagando con un Arma de la Mano (extensión) |

## Pruebas

`tests/test_prevenir.py` (29, motor) y `tests/test_cartas_F3_prevenir.py` (33). Roja primero: la primera ejecución de `test_prevenir.py` dio 13 fallos y 10 errores. Se actualizaron los dos asertos de `categorias_respuesta_aplicables` (`test_anular`, `test_paso_d`) y `tests/test_programas.py` (cartas completas). Suites registradas en `tests/run_all.py`.

## Pendiente, con diseño

1. **(HECHO en 8B, ver [F3_etapa_8B](F3_etapa_8B.md))** **Ventana de evento (ECL-009 D8, adoptada)** para acciones sin marco: daño de combate entre C4.b y C4.c (empieza el defensor), efectos diferidos, acciones de regla; `TipoEleccion.RESPUESTA` con un `MarcoEvento{evento, causante, objetos}`, modo `solo_si_hay_respuesta` sin evento sintético ni RNG. Desbloquea #088 (daño), #268 (Jinete sale del juego), #276/#291 (mirar mano/buscar), #131 (Oro puesto en juego, evento `oro_puesto_en_juego`).
2. **(HECHO en 8C-2, ver [F3_etapa_8C2](F3_etapa_8C2.md))** Eventos `anular`/`cancelar` de #228 (Serafín); falta nombrar (D.NOMBRAR).
3. **(HECHO en 8C-1, ver [F3_etapa_8C1](F3_etapa_8C1.md))** Respuesta de Talismán con modos (#041 parcial, #280) y jugada gratuita condicionada a la respuesta (#023/#059).
4. **(HECHO en 8C-2 para #192)** Prevenciones diferidas («el próximo daño»); las continuas siguen pendientes.
5. **(HECHO en 8C-2)** `inmunidades` condicional (#136, con un historial mínimo de ataques) y #278/#295.
6. **(HECHO en 8C-3 para disparadas con `modos_declaracion`, ver [F3_etapa_8C3](F3_etapa_8C3.md); los pasos con elección en el Paso E siguen sin preverse)** Predicción de disparadas con `modos_declaracion` (#032) y de pasos elegidos en el Paso E; hoy no se ofrece prevención contra ellos.
7. **(HECHO en 8C-3)** Hueco de costes: Barajar como coste solo admite la Mano (falta «Barajar un Arma que controles», #245).
8. **(HECHO en 8C-3)** #102 Dos de cada uno (Talismán con activada desde la Mano) conectada y completa.

## DUDAS

- Ninguna regla nueva decidida. Conservador: la prevención no cubre efectos con elección en el Paso E ni disparadas con modos (no se ofrece).
- Dos activadas separadas de #128 (en juego / Mano) comparten texto pero no el límite «una vez por turno»; irrelevante porque la carta sale de la zona al pagar.
- Evento público `accion_prevenida` revela solo la carta en juego protegida y la fuente (información ya pública).
