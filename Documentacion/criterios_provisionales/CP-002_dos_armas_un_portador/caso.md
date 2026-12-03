# CP-002 — Dos Armas simultáneas y un Portador con un cupo

Fecha: 2026-10-04. Relación: etapa 5 de `poner_en_juego`, P5-32.

## Procedencia y estado

Respuesta transmitida por el usuario: **«no deberías designar a P para ambas si ya sabes que sólo puede portar una»**. Se registra como criterio provisional recibido, no como regla oficial exacta. El [informe completo](justificacion_especialista_dos_armas_un_portador.md) se conserva sin modificaciones, desde `C:/Users/Zek/Downloads/myl_dos_armas_un_portador.md`.

El usuario confirmó posteriormente que el autor del informe es el **Especialista C**. Esta identificación procede del usuario; no acredita un cargo arbitral ni autoridad oficial. El informe original se conserva intacto.

Estado de implementación: no certificado en esta actualización documental. P5-32 no pasa a PASS por recibir una respuesta. P5-33 (Aliado y Arma entrando juntos) es otro caso y no queda resuelto por este informe.

## Escenario y problemática

Un efecto pone simultáneamente W1 y W2 desde Cementerio en juego. P está en juego, sin Armas, y tiene capacidad disponible de un Arma. Ambas Armas intentan usar ese mismo Portador.

Validar cada pareja Arma/Portador aisladamente sería insuficiente: las dos asignaciones juntas exceden la capacidad conocida. Tampoco hay fundamento para escoger automáticamente W1 por el orden de selección ni para entrar ambas y expulsar después una como si hubiera ocurrido una pérdida sobrevenida de capacidad.

## Criterios recibidos

1. **Respuesta breve aportada:** no designar conscientemente P para ambas desde el inicio; comprobar capacidad conjunta antes de mover.
2. **Propuesta completa del informe:** el controlador del efecto elige cuál ocupa el cupo; solo esa Arma entra, la otra permanece en Cementerio; no impedir todo el efecto ordinario si una parte puede resolverse legalmente.
3. La elección propuesta es anterior al movimiento; no usar azar ni prioridad implícita por orden de UID o selección.
4. Si un Arma tenía asignación legal al iniciar el intento y pierde su Portador después, se distingue de la incompatibilidad inicial y se aplica la ruta de pérdida sobrevenida al Cementerio del dueño.

La respuesta breve y la propuesta completa se distinguen para no ampliar inadvertidamente el compromiso del usuario. El desempate por el controlador y la resolución parcial son interpretaciones propuestas en el archivo recibido, no rulings oficiales exactos. Antes de implementar, el agente debe hacer explícito ese alcance provisional.

## Resultado concreto propuesto

Si el controlador elige W2, W2 entra portada por P; W1 permanece en su Cementerio. Solo W2 genera entrada y ETB. Elegir W1 produce el resultado simétrico. No cobrar costes impresos de juego y no declarar jugada por poner mediante efecto.

En el supuesto ambas ya están en Cementerio: **permanecer allí no es un nuevo movimiento al Cementerio** ni genera una salida o entrada ficticia. El informe usa «permanece/termina», pero aquí deben distinguirse ambas operaciones.

No extrapolar sin revisión el destino de la Arma no elegida desde Mano, Destierro o Castillo. El criterio previo de falta inicial de Portador apunta a conservar el origen, pero este informe analiza concretamente Cementerio. Un coste indivisible o un texto que exija poner ambas necesita su análisis particular; no generalizar esta resolución parcial a pagos estrictos.

## Confiabilidad y fuentes

| Afirmación | Evidencia | Confiabilidad |
| --- | --- | --- |
| Portar desde fuera del juego exige Portador válido; no equivale a jugar | DAR local, glosario Portar | Texto verificado localmente |
| Arma que queda sin Portador válido va al Cementerio | DAR local, glosario Portar | Texto verificado; separar imposibilidad inicial y pérdida posterior según criterio previo |
| Pérdida posterior de capacidad conserva última Arma y elimina anteriores | DAR local + aclaración oficial Levisterio | Verificado para ese supuesto, no para un empate simultáneo conocido de antemano |
| Abu Simbel puede dejar un Arma sin Portador y enviarla al Cementerio | Artículo oficial | Verificado para ese supuesto específico |
| Prohibir asignación conjunta imposible; escoger una y resolver parcialmente | Informe recibido | Interpretación propuesta, sin ruling exacto encontrado en esta revisión |
| El controlador del efecto decide cuál ocupa el cupo | Informe recibido | Interpretación para el desempate; no demostrada literalmente por definir controlador |

- [DAR local, Portar](../../../docs/dar/secciones/08_glosario.md), apartado Portar, líneas 393–409 en la revisión local.
- [Últimas aclaraciones para Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/), consultado 2026-10-04: verificados los apartados Levisterio y Abu Simbel. Son precedentes de invalidez posterior, no una respuesta directa W1/W2/P.
- En el mismo artículo aparece un ejemplo de Napoleón/Yelmo de Mambrino que establece orden para cartas **jugadas** al mismo tiempo. No se traslada automáticamente a `poner_en_juego` ni resuelve por sí solo la capacidad de P.
- El informe aporta un enlace al DAR en Google Drive; se conserva como referencia del autor sin verificar aquí ese archivo remoto.

El informe reconoce expresamente que no encontró aclaración del caso exacto. Nivel de respaldo: parcial y derivado. No se asigna porcentaje de certeza y aprobar un test no convierte la interpretación en normativa oficial.

## Pruebas futuras y preguntas delimitadas

Probar capacidad conjunta antes de mover; elección W1/W2; ambos jugadores activos; ausencia de prioridad por selección; ninguna entrada/ETB de la no elegida; movimientos efectivos sin duplicación; Portador que pierde legalidad durante la elección; copia obsoleta; continuación exterior una vez.

Distinguir una propuesta inválida de asignación de una imposibilidad reglamentaria parcial: no resolverlo borrando silenciosamente una Arma de la selección del jugador. Si se adopta el desempate del informe, debe existir una elección explícita o una asignación final autorizada por quien decide.

Quedan fuera de este caso: capacidades ampliadas; Armas que no consuman cupo; Aliado y Arma que entren juntos; destinos desde otros orígenes; requisitos indivisibles; destinatario y controlador distintos si generan dudas sobre el elector.

## Historial

- 2026-10-04: usuario aporta respuesta y archivo. Informe archivado intacto; respaldo de DAR local y precedentes oficiales comprobado parcialmente. Sin cambios al motor ni certificación de pruebas nuevas.

- 2026-10-04: el usuario identifica expresamente al autor como Especialista C; actualizada la atribución en el caso y el registro maestro.
