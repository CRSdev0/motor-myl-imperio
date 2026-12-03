# Dictamen — #167 Rugido de Titán

**Fecha:** 2026-11-04. **Estado:** pendiente de decisión del usuario.
**Origen:** auditoría de `4b7af04` (`especialista_amb.md` A2) y decisión del
usuario de «revisar con dictamen» antes de tocar el motor.
**Naturaleza:** análisis de interpretación; no es un ruling oficial.

## 1. Texto y datos

Texto impreso (BD):

> Reduce su coste en un Oro hasta un mínimo de 1 por cada Aliado que controles
> y/o muestres de tu mano de nombre Titán. Prevén que una carta Titán sea
> Anulada, cancelada o afectada por un efecto oponente.

Implementación actual (`oleada3_rugido_titan.json`):

- Resolución: `mostrar` con `n: 0` (no-op documentado) porque el coste ya se
  pagó en B1.
- Protección: **tres restricciones continuas** con `zona: cementerio`,
  `alcance: controlador`, `fuentes_bloqueadas: oponente` y
  `filtro: {nombre: titan}`:
  - `ser_anulado`, `ser_cancelado`, `ser_afectado`.
- No hay ventana de respuesta: la carta no se juega en el Paso D de una
  anuladora.

## 2. Lo que dicen las fuentes

| Fuente | Contenido | Consecuencia |
|---|---|---|
| DAR `07:7-8` | El efecto de un Talismán es lo que ocurre al resolverse. | La prevención debe existir desde la resolución, no como una respuesta que se declara después. |
| DAR `08:223-224` | Prevenir se juega «en respuesta» o como continua. | Ambas formas son legítimas; la continua no exige ventana. |
| DAR `08:413-415` | Prevención como continua. | La solución de restricciones continuas tiene apoyo literal. |
| DAR `07:79-81` | Sin duración expresa, el efecto dura indefinidamente (salvo Fuerza). | La protección no caduca «por el turno». |
| `F1_adopciones.md:96-98` (E.RUGIDO) | «Su prevención es un efecto que se aplica en su Paso E.» | La protección se materializa al resolver; no es una respuesta del Paso D. |
| `ECL-005:161`, `:219` | La sitúan como respuesta en el Paso D de la anuladora. | Contradice E.RUGIDO y el texto (que no dice «en respuesta»). |
| Auditoría A2 | La carta no se protege a sí misma; limita «una carta Titán» a las propias, contra C6 de `AD:87` y AMB-008. | Dos dudas de alcance, no de mecanismo. |

## 3. Diagnóstico

1. **El mecanismo actual sí respeta el «Paso E» de E.RUGIDO**: la protección
   nace al resolverse el Talismán y vive como restricción continua. No es una
   respuesta del Paso D. Lo que E.RUGIDO descarta es la ventana de respuesta,
   y el motor no la tiene.
2. **El `mostrar n:0` es un no-op de datos**, no un efecto impreso. No cambia el
   resultado, pero oscurece la lectura: parece que la carta «no hace nada».
3. **Alcance**: el texto dice «una carta Titán» (sin «tuya»). El motor protege
   solo las del controlador. Proteger las del rival no tiene sentido práctico
   (el rival no suele anular sus propias cartas), pero la letra no distingue.
4. **Autoprotección**: el Talismán no es un Titán, así que «la carta no se
   protege a sí misma» no es un defecto: no hay nada que proteger con ese
   filtro.
5. **Duración**: sin duración expresa, la protección es indefinida mientras la
   fuente siga en el Cementerio. Si el Rugido sale del Cementerio, la continua
   deja de estar activa; eso es coherente con D.CONTCEM.

## 4. Opciones

### A. Mantener el comportamiento actual (recomendada)

- Tres restricciones continuas desde el Cementerio, creadas por la resolución.
- Sustituir el `mostrar n:0` por un paso explícito de no-op (`sin_efecto` o
  `nota`) para que el JSON diga la verdad.
- Añadir una prueba de que la protección cesa si el Rugido sale del Cementerio.
- Documentar el alcance: solo Titánes del controlador, porque el texto no
  invita a proteger los del rival y el motor ya usa ese default en cartas
  análogas.

**Ventajas:** mínimo riesgo, conserva E.RUGIDO (Paso E), no inventa ventanas.
**Coste:** no cambia el resultado actual; solo claridad y una prueba.

### B. Convertirlo en respuesta del Paso D (ECL-005)

- Añadir `respuesta: {categoria: "anular"}` y jugarlo en la ventana de la
  anuladora.
- Quitar las restricciones continuas.

**Ventajas:** encaja con ECL-005.
**Coste:** contradice E.RUGIDO y el texto; obliga a tener el Talismán en la
Mano en el momento exacto, lo que hace la carta casi inútil como prevención
«hasta que la necesites».

### C. Híbrido: continua + ventana opcional

- Mantener la continua y añadir una respuesta opcional que la aplique antes.
- Duplica caminos y pruebas; no hay texto que lo pida.

**Ventajas:** ninguna clara.
**Coste:** complejidad y dos fuentes de verdad para el mismo efecto.

## 5. Recomendación

**Opción A.** El mecanismo actual ya es el «efecto aplicado en su Paso E» que
E.RUGIDO exige; lo que falta es claridad, no comportamiento. Cambios concretos:

1. Sustituir el `mostrar n:0` por un paso explícito de no-op.
2. Añadir `test_c167_la_proteccion_cesa_si_sale_del_cementerio`.
3. Documentar en la ficha AMB-121 que el alcance es «Titánes del controlador»
   y por qué.
4. No abrir ventana de respuesta (ECL-005) salvo decisión expresa.

## 6. Pregunta al usuario

¿Se aprueba la opción A (mantener el mecanismo y aclarar datos/pruebas) o se
prefiere la opción B (respuesta del Paso D, contra E.RUGIDO)?

Hasta que haya decisión, **no se toca el comportamiento** de #167.
