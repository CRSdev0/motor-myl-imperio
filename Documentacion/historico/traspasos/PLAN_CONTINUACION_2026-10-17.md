# Plan de continuación — 2026-10-17

Plan de trabajo propuesto a partir de `traspaso/README.md`, las adopciones de F3 y los planes existentes. No adopta reglas nuevas ni certifica etapas pendientes.

## Punto de partida

- Rama: `jugabilidad-y-especialista-claude`. Trabajar en serie, sin worktrees ni implementadores en paralelo.
- Catálogo observado: 125 cartas con entrada y 30 marcadas completas sobre 302. La métrica por nombres de tests no demuestra cobertura semántica por cláusula.
- 137 suites registradas. La verificación general en verde es la documentada en el traspaso; la revisión inicial de este agente ejecutó únicamente comprobaciones específicas.
- F1 cerrada; F3 etapas 0–6 implementadas, con ECL-022 adoptado pendiente de aplicar; F4 parcialmente implementada.
- Fuentes de trabajo: traspaso reciente, adopciones F1/F3/F4 y código. Los documentos históricos conservan estados anteriores.
- Siguientes identificadores disponibles según el traspaso: CP-073 y ECL-023. Comprobar disponibilidad antes de asignarlos.

## 1. Aplicar ECL-022

Primer encargo, acotado a conversión y sus interacciones. Leer el dictamen íntegro y su adopción antes de diseñar el cambio.

Trabajo:
1. Reproducir con pruebas rojas el filtro `sin_habilidad` bajo silencio continuo y por nombre; comprobar la protección contra pérdida de habilidad.
2. Hacer que el filtro utilice el estado efectivo de silencio sin introducir mutaciones, eventos o consumo de RNG en consultas, ni recursiones entre filtros y continuas.
3. Retirar del combate a una carta que deja de ser Aliado; comprobar atacante, bloqueador y daño completo del atacante cuyo bloqueador se convirtió.
4. Registrar `turno_entrada_juego` en entradas desde fuera del juego a Líneas, Reserva y Oro Pagado. Probar conversión de Oro en Aliado, Furia, antigüedad y ausencia de un nuevo ETB por convertir. Evitar reiniciar la antigüedad por movimientos internos del juego.
5. Probar que la protección «no puede perder su habilidad» se evalúa sobre el tipo resultante y conserva la habilidad cuando corresponde.
6. Canonizar la interpretación de salida del combate con el siguiente CP disponible (previsto CP-073), con documentación y aviso de aplicación efectiva solo para auditoría.

Cierre: casos adoptados de ECL-022 cubiertos, consultas puras, verificación completa y registro `F3_ecl022.md`. No ampliar catálogo en este encargo.

## 2. Completar F3 etapa 7: conversión avanzada

Dividir en encargos verificables, manteniendo las dependencias:

| Encargo | Alcance | Cierre |
| --- | --- | --- |
| 7A | Conversión temporal y expiración | Recupera las características correctas al expirar y limpia efectos al cambiar de copia; respeta los momentos ya adoptados |
| 7B | Conversión con habilidad concedida | La habilidad funciona por las rutas comunes; respeta silencio, protección, identidad de copia y duración |
| 7C | Conversión al resolver un Talismán | Cierre del marco y destino correctos, incluida anulación; sin duplicar entradas, pagos o disparadas |

Usar las cartas #151, #152, #288, #289, #275, #263, #087 y #136 como escenarios, con fixtures sobre definiciones reales. La asignación de cada carta a un encargo se hace después de leer su texto y las adopciones. No conectar programas reales fuera de F4.

Si alguna interacción no está decidida, agrupar las preguntas y preparar consulta al Especialista antes de implementar esa parte. Registrar el cierre de etapa en `F3_etapa_7.md`.

## 3. Completar F3 etapa 8: prevenir

Leer ECL-009 y las adopciones aplicables; implementar su ventana de evento y contrato vigente, revisando el diseño histórico antes de reutilizarlo.

- Integrar prevención con las respuestas y la resolución existentes.
- Cubrir prevención parcial, varios objetivos, inmunidad a prevención y revalidación al resolver, según los criterios adoptados.
- Comprobar consultas puras, continuidad de resolución y que no se devuelvan costes legítimamente pagados por el mero hecho de prevenir un efecto.
- Usar los escenarios de cartas de la etapa 8 en `F3_plan.md`, incluyendo fuentes fuera del juego cuando su texto lo permita.

Cierre: pruebas específicas, integración con Paso D y disparadas, trazabilidad y verificación completa; registro `F3_etapa_8.md`.

## 4. Cerrar F3, etapa 9

- Revisar interacciones entre conversión, silencio, prevención, exhumar, jugar por efecto, combate y disparadas.
- Ejecutar fuzz, regresión, auditor y determinismo mediante las suites existentes; añadir casos dirigidos solo donde haya brechas concretas.
- Revisar correspondencia entre criterios adoptados, fichas CP, emisores y pruebas. Separar defectos funcionales de brechas de trazabilidad.
- Cerrar defectos de F3 o documentar explícitamente sus bloqueos; no declarar cerrada una etapa con requisitos pendientes.

Cierre: verificación completa en verde y registro `F3_etapa_9.md` con alcance demostrado y limitaciones.

## 5. F4: actualizar bloqueos y ejecutar oleada 3

Antes de nuevos lotes, contrastar el inventario histórico con el catálogo efectivo y los mecanismos ya implementados. Las 147 cartas son una proyección de desbloqueo del inventario, no una promesa de cartas completas.

Orden inicial del traspaso, sujeto a dependencias comprobadas:

1. `D.CANT`: cantidades dinámicas.
2. `D.FUERZA`: modificadores de Fuerza.
3. `D.HIST`: historial del turno y turno anterior.
4. `D.TRIGMOV`: eventos pendientes de daño y movimiento.
5. `D.KWTEMP`: palabras clave concedidas.
6. `D.DANO` y `D.COMBATE`, en encargos separados.
7. `D.FILTRO`, `D.NOMBRAR` y `D.MOMENTOS`, en encargos separados.
8. `D.CONTCEM`, `D.CONTROL` y `D.ELIGERIVAL`, en encargos separados.
9. `D.CTORTAL`: constructores en resolución de Talismanes y rama «si no».

Cada pieza debe tener contrato acotado, pruebas genéricas y una lista de cartas que realmente desbloquea. Después de verificar la infraestructura, conectar lotes pequeños de esas cartas, con al menos una prueba por cláusula y reimpresiones generadas. Priorizar terminar cartas parciales cuando ya sean expresables.

Incorporar a los encargos relacionados los huecos adoptados del traspaso:
- Reducción de coste al jugar por efecto: #001/#015/#028.
- Costes no Oro impuestos por otra carta: #254/#292 y #045.
- Elección de cantidad para «hasta» en barajar.
- Fixtures que dependen del primer Aliado u Oro sin programa.
- #197/#125/#174, cuando estén resueltos todos sus bloqueos.

## 6. F4: oleada 4 y completar catálogo

- Reevaluar qué piezas de la oleada 4 siguen pendientes tras F1 y F3; evitar reimplementar capacidades existentes.
- Aplicar los criterios ya adoptados en `F4_adopciones.md`; una duda nueva sigue el circuito del Especialista.
- Conectar cartas por familias de mecanismos y cerrar todas sus cláusulas antes de marcar `completo_carta: true`.
- Revisar texto, erratas, reglas adoptadas, pruebas y comportamiento integrado. El modo estricto de métricas es una comprobación auxiliar.

Cierre de catálogo: cada una de las 302 cartas tiene estado explícito y evidencia para sus cláusulas; no declarar completitud si quedan bloqueos.

## 7. Blindaje global F2

Retomar BR-01–BR-09 y las fases pendientes del plan de blindaje de trazabilidad una vez estabilizado el núcleo jugable. Antes de empezar, inventariar lo que ya se cerró y revisar pendientes históricos de F0/BR-11.

Priorizar privacidad de vistas, pureza de consultas, invariantes de movimiento y costes, trazabilidad efectiva y restauración de contextos tras elecciones. Los defectos que comprometan estas garantías durante etapas anteriores se corrigen en el encargo donde se detecten.

Cierre: matriz de brechas actualizada con evidencias y sin pendientes críticos dentro del alcance.

## 8. Persistencia, bots e interfaz

| Etapa | Entrega | Criterio de cierre |
| --- | --- | --- |
| F5 | Persistencia y repetición con acciones, elecciones, semilla y versiones | Reproduce una partida y sus decisiones de manera determinista; distingue lo existente en EventLog de la persistencia de Game |
| F6 | Mejorar el bot existente con heurísticas; después evaluar MCTS | Acciones legales, partidas terminadas y comparación reproducible con el bot base; medir calidad y coste antes de adoptar búsqueda |
| F7 | Contrato JSON, servicio y cliente web separados del motor | Partida completa desde el cliente, elecciones y respuestas correctas, vistas privadas sin exponer el log crudo |

La preparación multiedición se diseña como cambio propio antes de fijar los identificadores públicos y el contrato del servicio. Avisar al usuario antes de cambios estructurales grandes. El Mazo Soporte sigue fuera de alcance.

## Ciclo obligatorio de cada encargo

1. Definir alcance, documentos, criterios adoptados, identificadores CP reservados y criterio de cierre. Una implementación activa a la vez.
2. Comprobar dudas contra adopciones. Las genuinas van al Especialista; las marcadas para el usuario y los conflictos entre criterios se consultan al usuario.
3. Prueba roja, implementación y pruebas específicas. Mantener catálogo, textos impresos e invariantes dentro de sus autorizaciones.
4. Revisar diff y documentar alcance, pruebas y criterios. No excluir semillas, retirar tests ni regenerar referencias sin demostración documentada.
5. Ejecutar al final, sobre el estado definitivo:
   - `python tests/run_all.py` (una ejecución final; repetir si hay correcciones posteriores).
   - `python tests/test_costes.py`.
   - `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`.
   - `python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py` y `--self-test`.
   - `py_compile` de los Python tocados.
   - `python tools/auditar_partidas.py`.
   - `python tools/generar_reimpresiones.py --check`.
   - En lotes de catálogo, `python tools/metricas_catalogo.py --estricto` y revisión manual de cobertura por cláusula.
6. El arquitecto revisa la evidencia y realiza el commit; solo con verificación completa en verde mueve `progreso_motor_viernes` y actualiza el registro del traspaso.

No asignar fechas de cierre todavía: el tamaño real de conversión avanzada, prevención y los nuevos mecanismos se estima al delimitar cada encargo. Medir avances por entregas verificadas, cartas completas y bloqueos resueltos, sin confundirlos con un porcentaje global.
