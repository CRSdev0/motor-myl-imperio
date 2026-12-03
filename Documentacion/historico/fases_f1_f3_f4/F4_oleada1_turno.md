# F4 oleada 1: turno, límites y zonas (D.FASE, D.LIMITE, D.ACTFUERA)

Sin commits. No se creó ningún CP (CP-056 a CP-061 quedan sin usar): no se aplicó ninguna adopción de `F4_adopciones.md` en una resolución efectiva (#088 Matusalen no se conectó, ver pendientes).

## D.FASE: ventanas de turno y retardados
- Eventos nuevos en `EVENTOS_CONOCIDOS`: `comienzo_juego` (DAR 4.3, en `_arrancar_juego`), `comienzo_turno` (DAR 5.A.2, tras agrupar), `comienzo_vigilia` (5.B.1) y `fase_final` (5.D.a, antes de expirar efectos, robar y límite de Mano).
- `Game._disparar_ventana(evento)` captura las tareas (`_preparar_ventana`) y usa el coordinador APNAP existente (`_continuar_disparadores_entrada`, verbo `ventana`): declaración de opcionales, orden, Paso D. El punto de temporización avanza ANTES de disparar, así que una elección pendiente no repite la ventana al reanudar. Limpia marcos huérfanos como `aplicar`.
- Declaración: `turno: propio|oponente|ambos` (defecto `propio`), `desde_zonas` (ya existente; fuente en Cementerio/Mano, efecto atribuido al dueño), `opcional`, `condiciones`.
- El primer turno omite «comienzo del turno» (DAR 4.3 omite la Agrupación) pero sí tiene «comienzo del juego» y Vigilia.
- Retardados: verbo `retardar` (`evento`, `cuando` = `este_turno|siguiente_turno|proximo_propio|proximo_oponente`, `programa`). Se guardan en `Game.retardados` con la copia de la fuente capturada; se disparan una sola vez, a cargo de quien los programó, aunque la fuente haya salido de juego; los vencidos se descartan con evento `retardado_vencido`.

## D.LIMITE
- `veces_por_turno: N` en activadas (contador por copia, se reinicia con el turno y con el cambio de zona) y en disparadas `etb/entrada/ataque/descarte` y ventanas. `salida` y `jugada_sin_coste` lo rechazan al cargar (no hay contador). Sin límite declarado, las disparadas siguen ilimitadas (ECL-011 pendiente); el defecto de DAR 7.5 en activadas no cambia.
- Observadores `descarte` ahora aplican `una_vez_por_turno` (hueco de #072). Se corrigió además que `descarte_efecto` registraba objetos de elección con direcciones de memoria (rompía el determinismo por hash).
- Clave de carta `limites` (`poner_en_juego_por_turno`, `jugar_por_turno`, `controlar_copias`, con `n`): `Game.puede_entrar_en_juego(inst, jugador, via)` (pura) filtra `_acciones_jugar` y las acciones de Oro, y se valida en `_jugar_carta` y `_poner_oro`. Las puestas en juego se cuentan por nombre desde `GameState.mover` (callback `_callback_entrada_juego`); las jugadas, al abrir el marco.
- «Única» es habilidad de construcción de mazo (DAR 7.2): no es una regla de juego y no se declara.

## D.ACTFUERA
- Activadas: clave `zona` (nombre o lista entre `en_juego`, `mano`, `cementerio`, `destierro`); sin ella, solo en juego. Activa el titular físico (`_titular_de`); una carta con `jugandose` no es activable; consulta pura. Se tocaron `_evaluar_activacion`, `_acciones_activadas`, `_activar_habilidad_en_marco` y `_validar_contexto_activacion` (zona/titular, mínimo).
- Disparadas: `desde_zonas` (ya existía) ahora lo respetan las ventanas. Continuas desde otra zona (D.CONTCEM): no tocadas (`continuas.py` es de otro agente).

## Cartas
- `datos/programas/oleada1_turno.json`: #072 Remiel y #257 Carcosa, ambas `completo_carta: true`. El fragmento declara `"reemplaza": ["0257"]` (nuevo en `catalogo.py`) porque #257 ya existía parcial en `base.json`; la copia de `base.json` se conserva para el catálogo congelado de `paso_d_escenarios`.
- Para Carcosa se añadió a `desterrar`: filtro por nombre, `a: "ambos"` (candidatas de los dos jugadores) y `quien_elige: "controlador"` («mira la mano… y Destierra un Talismán de ahí» lo escoge quien mira).
- #237 Belial NO se conectó: su activada necesita Botar 2 como coste declarado y «subirlo» a sí misma (D.COSTEDECL/D.AUTOCOSTE, agente de costes). El mecanismo de zona está probado con fixtures.

## Pruebas
`test_ventanas_turno.py` (35), `test_limites_actfuera.py` (26), `test_cartas_oleada1_turno.py` (14, un test por cláusula). Roja: ventanas 26 fallos y 6 errores contra el código previo (escritas primero); límites y cartas se escribieron junto con la implementación (no hubo roja previa registrada). Ajustes a pruebas antiguas por cambio real de estado: conteos de disparadores de Carcosa (4), `CARTAS_COMPLETAS` de `test_programas`, clave de salida en `test_cartas_botar_nivel1`. Auditor `R22`: una respuesta jugada antes de la Vigilia (Agrupación) ya no cuenta como primera acción de la Vigilia.

## Dudas y pendientes
1. Los límites de copia no filtran aún las rutas de efecto (`poner_en_juego`, `poner_en_oro_pagado`, Buscar→jugar sí pasa por `_jugar_carta`); cartas con `limites` no están conectadas todavía.
2. «Al comienzo del turno» en el turno 1: se omite (DAR 4.3). Sin dictamen.
3. Remiel: «busca… un Aliado y un Arma» se programó como dos búsquedas, cada una con elección de origen Castillo/Cementerio.
4. Carcosa: «Destierra una carta que no sea Oro» se leyó como cualquier carta en juego de ambos jugadores (incluida la propia Carcosa).
5. #088 Matusalen (retardado con conjunto fijado) no se conectó: depende también de `prevenir`.
