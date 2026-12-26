# Contrato JSONL de laboratorio para agentes

Versión 1. La autoridad sigue siendo Game. El transporte no es un árbitro, no certifica Imperio de torneo y no habilita una IA en vivo. La CLI anterior y sus perfiles conservan sus valores por defecto.

## Repetir por la CLI

```powershell
python -B -m tools.laboratorio_agentes guerrero.json sacerdote.json --semilla 1023511 --asiento 1 --ventanas 6 --ventanas-siempre --redactada observaciones.jsonl
```

- Ejecutar con los mazos de laboratorio y los límites de CPU autorizados. Valida las mismas restricciones de mazo local, raza y cartas parciales del piloto acotado; no admite Fisión Nuclear parcial en principal ni banquillo.
- Sin `--stdio-sombra` no espera interacción. Con `--stdio-sombra` escribe cada decisión de ese asiento y recibe una solicitud JSON por línea. `{"v":1,"tipo":"continuar"}` avanza con el bot anterior. EOF desactiva las pausas. Este modo exige `--ventanas-siempre`. El modo legado rápido con saltos queda solo para comparación observacional offline.
- `--redactada` es una proyección **por asiento**, no una vista para compartir con el otro jugador: incluye su Mano legítimamente visible y su menú. Una salida de resumen/tabla para compartir no contiene la Mano de ninguno. Si se establece `--replay-privado-host`, su semilla y secuencia de acciones son material de reproducción exclusivamente del host; no copiar a ningún jugador, STDOUT del cliente, otro agente ni una carpeta compartida. El puente no es un sandbox.

## Paquetes v1

- `observar`: solo `v` y `tipo`. Responde `decision`, `espera`, `fin` o `rechazada`. Una decisión tiene `partida`, `asiento`, `revision`, `decision`, `vista`, `alcance` y `opciones`; puede agregar `etapa` para combate o `responde_a` para Paso D. La referencia de una carta es local a la vista. No es un UID ni un hash de estado. Los IDs aleatorios son del transporte y no tocan el RNG del juego.
- Todo comando de una decisión debe devolver `partida`, `asiento`, `revision` y `decision` sin cambios. El operador fija el asiento al crear la sesión. Interacciones entre asientos, sesiones, revisiones o tokens usados no tienen efecto. La ausencia de un hash público es intencionada: no vincularlo al orden del Castillo ni a eventos ocultos.
- `preparar`: `intencion={"tipo":"declarar_ataque","cartas":["r2","r3"]}` o `intencion={"tipo":"declarar_bloqueo","pares":[["r8","r2"],["r9","r3"]]}`. Devuelve el ID temporal de esa declaración si el validador exacto del motor la permite. `en_muestra` indica si ya estaba en la muestra del transporte, **no** si el motor la permite ni un veredicto del DAR. La muestra es deliberadamente pequeña. `etapa` muestra piezas de una futura selección, no garantiza que toda combinación sea legal. Una declaración grande escoge el conjunto y lo valida sin recorrer 2^N combinaciones.
- `reportar`: `clase` en `omision`, `ilegal`, `tactica`, `duda` e `intencion={"tipo":"responder","refs":[]}`. Es un ticket del prefijo de la partida, no una jugada ni un fallo confirmado. Un ticket se resuelve con reprise en copia y fuente de reglas. No permite consultar una carta no visible.
- `elegir`: `id` de una opción ofrecida o preparada. Siempre retorna `solo_sombra` por la CLI anterior. La sesión anfitriona usada por tests comprueba de nuevo la misma revisión, asiento y acción y consume el token en cuanto aplica. Si Game contradice una opción verificada, se congela el caso (no se intenta una segunda jugada ni se promete revertir un efecto a medio resolver).

## Alcance y privacidad establecida

- Mesa y zonas públicas, Mano propia y Mano ajena cuando oficialmente revelada, cantidades públicas e historial acotado a clases/campos conocidos. No se muestran el contenido/orden del Castillo, UID, claves de programa, hooks, motivos privados ni trazas crudas. El alcance no pretende proyectar todos los efectos que conceden mirar/ordenar un Castillo o seleccionar a ciegas. Los casos no adaptados quedan sin proyectar, no se presentan como inexistentes en Game.
- Paso D se proyecta solo entre impresiones publicadas y auditadas de Titanes en esta versión: marcos públicamente declarados de Pulso #4046, Colapso #4052 y Escudo #4053, y las vías de respuesta verificadas de Colapso/Escudo desde Mano. No se publica el número de respuestas descartadas por perfil. Combate ofrece la declaración normal de ataque/bloqueo; las consultas de ataque que puedan depender de peajes de Botar desde un Castillo no se exportan en v1. Se preservan el ejecutor del motor, los catálogos y las reglas del bot anterior.
- La disciplina de sesión serial obliga a que toda acción y avance automático de este Game pase por su anfitrión. Transportes interactivos deben usar `modo_ventana_respuesta="siempre"`; el modo legacy puede saltar la respuesta de un asiento según su contenido privado. Nunca comparar las trayectorias de ambos modos como si fueran la misma configuración.
- Los límites iniciales son 16 KiB por mensaje, 24 preparaciones por decisión, 12 alertas por sesión y ocho opciones de muestra. La CLI interactiva es una pausa explícita de operador con ocho mensajes por ventana, no un trabajador remoto con SLA. La IA futura necesita timeout real, presupuesto y fallback local del host. No usar una sesión conversacional con acceso a consola/archivos o capacidad de adjuntar el PC de la partida como jugador. Aislar esas capacidades antes de darle observaciones vivas.

## Oráculo de la auditoría

- DAR abril 2026: §2 para zonas, §5 C1/C2 para decisores y combate, §6 D para respuestas. La prueba de cinco atacantes en mesa de catorce separa legalidad de poda; la prueba de Elías y un bloqueo obligado separa una multi-asignación legal de un pase prohibido. Colapso usa sus vías de la impresión Titanes; pagar se comprueba por cambios reales de zona y prevención/robos separados. No se reevalúan dictámenes ambiguos.
- Un acuerdo entre preflight y aplicación prueba coherencia técnica, no exhaustividad del DAR. Una alerta por acción ausente debe distinguir recorte deliberado, límite de esta interfaz, defecto de regla, evidencia ambigua y táctica del bot. El jugador no puede declarar qué categoría es correcta mediante el protocolo.
