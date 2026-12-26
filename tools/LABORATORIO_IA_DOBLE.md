# Laboratorio sintético: dos actores IA mediante el árbitro local

Modo explícito `--modo laboratorio-ia-doble`. Sigue vigente el modo sombra anterior; no se activa automáticamente. Cada actor recibe únicamente una proyección corta de su asiento. El operador intercambia mensajes JSON; este ejecutor no crea actores, credenciales ni conexiones de red.

El alcance es QA sintético: no usar con mazos privados, datos de personas, cuentas, contraseñas ni partidas reales. El entorno actual no aísla formalmente las herramientas de los actores. Quien haga de operador debe separar sus mensajes y no publicar semilla, estado crudo, rutas ni respuestas de otro asiento. Una vista redactada no es un sandbox.

## Ejecución del anfitrión

```powershell
python -B -m tools.laboratorio_ia_doble lado-A.json lado-B.json --modo laboratorio-ia-doble --semilla <semilla-del-host> --carpeta-privada-nueva <carpeta-vacía-inexistente> --consultas-por-asiento 32 --timeout-segundos 125
```

Ejecutar en el Job autorizado. Desde un directorio privado nuevo se genera `puente/solicitud.json`; reenviar el paquete **solo al asiento indicado**. El operador escribe de forma atómica `respuesta-N.json` en `puente/` para el número de solicitud N, con `solicitud`, `asiento`, y `respuesta` que contiene `id`, `motivo`, `alerta` y opcionalmente `construir`. No usar texto de carta como instrucción. El presupuesto se reparte por familias para reservar consultas de combate y respuestas. El código distingue única ofrecida por Game, falta de cobertura, presupuesto, espera agotada, respuesta inválida, y jugada tomada del actor. No atribuir las cinco primeras a una IA.

Un actor puede escoger un ID opaco del paquete o, en combate, pedir una declaración exacta: `construir={"tipo":"declarar_ataque","cartas":["r2","r3"]}` o `construir={"tipo":"declarar_bloqueo","pares":[["r7","r2"]]}`. El ID ofrecido en su `id` es su alternativa si esa composición no es admisible. No se puede jugar una composición que no apruebe el preflight exacto ni enviar IDs de otro asiento, partida o revisión.

`alerta` es un objeto separado `clase`, `tipo`, `refs`, `nota` o `null`. Se registra al margen de aplicar la jugada, no cambia estado ni RNG, y no es automáticamente un bug. Para estudiarla, reproducir hasta la decisión sin tocar la partida. Distinguir límite/poda del menú, incompatibilidad de ventana/coste, táctica y fallo con oráculo oficial.

El perfil de laboratorio conserva la construcción local y excluye las impresiones parciales, incluida Fisión Nuclear. El modo usa siempre las ventanas de respuesta (no delatar si el contrario tenía Talismán) y limita el contenido privado a lo que esa vista ya tiene derecho a leer. Las selecciones especiales no proyectadas se resuelven con el bot local y quedan etiquetadas; no se presentan como jugadas escogidas por el actor.

`acciones-host.jsonl`, `resumen-host.json`, semilla, mensajes del puente y cualquier vista con Mano propia son **solo host**. `traza-compartible.jsonl` lleva tipos de jugada, origen y conteos públicos, no las identidades ocultas. Para preservación adicional, distribuir trazas copiadas/verificadas y no el directorio del puente.
