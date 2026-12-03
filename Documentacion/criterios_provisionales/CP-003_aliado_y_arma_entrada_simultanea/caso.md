# CP-003 — Aliado y Arma desde Mano en el mismo lote

Fecha de registro: 2026-10-04. Relación: etapa 5 de `poner_en_juego`, P5-33. Especialista: **Especialista C**, identificado por el usuario.

## Pregunta recibida

> Caso aún distinto: P y su única Arma W están en Mano y entran juntos. ¿Puede designarse P como Portador en la validación previa al lote, o P debe estar ya en Defensa/Ataque? El criterio previo resolvió dos Armas compitiendo por P, no este caso.

## Respuesta inicial del Especialista C — sustituida el 2026-10-04

> Respuesta corta: no. P en Mano no cuenta todavía como Portador válido de W.
>
> Para que un Arma entre desde fuera del juego, el DAR exige que tenga un Portador válido para intentar portarse; además, la Mano es una zona fuera del juego y los Aliados normales pasan a estar en juego al entrar en Línea de Defensa.
>
> Así que, si P y W entran simultáneamente y no existe otro Portador válido ya en mesa: P entra en Defensa → W no puede usar a P retroactivamente como Portador → W es enviada al Cementerio por intentar entrar sin Portador válido.
>
> No encontré un ruling oficial que plantee exactamente P + W entrando juntos, así que la prohibición de usar al P “futuro” es una interpretación derivada, reforzada por aclaraciones oficiales que exigen validar una jugada con el estado disponible antes de realizarla.

Referencia aportada: [DAR agosto 2024 en Scribd](https://es.scribd.com/document/761187300/01-DAR-Revision-Agosto-2024). No verificada en esta actualización; no sustituye automáticamente el DAR local de abril 2026.

## Estado y confiabilidad

**Criterio provisional final adoptado por el usuario el 2026-10-04 tras rectificación del Especialista C; no confirmación oficial específica.** La respuesta inicial transcrita arriba fue sustituida: P entra en Defensa y W permanece en Mano si el efecto admite resolución parcial, incluso si el programa designa `portador=P.uid`. La designación no crea legalidad ni convierte la falta inicial de Portador en pérdida posterior. Véase [rectificación adoptada](rectificacion_especialista_C_adoptada.md). La regresión encontró que el motor aplicaba una interpretación sustituida en las variantes con Portador explícito; la corrección y la evidencia ejecutada se registran en [la matriz de corrección de etapa 5](matriz_correccion_etapa5.md).

Se archivó sin modificaciones el [Markdown mencionado por el usuario](informe_aportado_especialista_C.md), desde `C:/Users/Zek/Downloads/myl_dos_armas_un_portador.md`. No se revisó su contenido en esta actualización ni se certifica que corresponda exactamente a esta nueva respuesta; la transcripción anterior es el respaldo directo del mensaje recibido.

## Interpretación histórica sustituida — resuelta por rectificación

La respuesta inicial del Especialista C indicó que P entraba y W iba al Cementerio en el lote simultáneo. Esa lectura fue rectificada y adoptada por el usuario: sin Portador legal al comenzar, W no inicia un intento, y P no puede servir como Portador futuro del mismo lote. En resolución parcial, P entra y W permanece en Mano, tanto si se omitió el campo como si `portador=P.uid` fue designado. La designación expresa no altera la legalidad inicial.

Esta corrección no afecta CP-002: dos Armas que compiten por la capacidad de un Portador ya existente siguen otro caso y su criterio no se modifica.

## Historial

- 2026-10-04: respuesta y archivo recibidos, atribuidos al Especialista C y registrados por petición del usuario. Informe preservado, sin auditoría de fuentes ni cambios al motor. Discrepancia con el criterio de falta inicial de Portador registrada para conciliación.

## Rectificación adoptada (2026-10-04)

El usuario adopta la [rectificación del Especialista C](rectificacion_especialista_C_adoptada.md) como provisional final. A: W sin Portador permanece en Mano. B: P + W simultáneos sin Portador previo: P entra y W permanece en Mano si se admite resolución parcial; la designación explícita de P no cambia este resultado. C: intento iniciado con Portador válido que después pierde legalidad: W va al Cementerio de su dueño. La discrepancia queda resuelta documentalmente. La corrección del motor se comprobó mediante las pruebas enumeradas en la matriz adjunta; no es un ruling oficial ni cierra la auditoría del verbo.
