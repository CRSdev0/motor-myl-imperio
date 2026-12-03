# Consultas pendientes del usuario

**Fecha:** 2026-11-07. **Estado del catálogo:** 294/302 cartas con
`completo_carta: true`.

Los dictámenes `RESPUESTAS_FINALES_MYL_15_PENDIENTES.md` (2026-11-06) y el
complemento del 2026-11-07 resolvieron **todas** las consultas. No hay dudas
abiertas: lo que queda es implementación y pruebas, no decisiones.

## Decisiones del complemento del 2026-11-07

| Punto | Decisión |
|---|---|
| **#130 Sem — daño** | Cada **instancia** de daño de combate se reemplaza por **5** después del cálculo; afecta a **ambos jugadores**; no son 5 por Aliado; sin daño previo no crea 5; varias instancias en el turno se reemplazan cada una. |
| **#167 Rugido de Titán** | Se elige **una carta Titán** y se protege de **un único** evento de Anular/Cancelar/afectar; la prevención queda pendiente sin caducar en Fase Final; no protege desde el Cementerio; no se traslada a una copia nueva. |
| **#062 Quinto Sello** | Se puede jugar **cero** cartas (ni Aliado ni Sello) aunque haya candidatas. |
| **#139 Rito del Bandido** | En disparadas **obligatorias** el Oro adicional se exige si es legal; si no, la habilidad no llega a utilizarse. Sin opción de rechazar el pago. Las habilidades con «puedes» conservan su opcionalidad. |
| **#170 Daga del Bandido** | El Oro ajeno pasa a **tu Reserva** en tu Agrupación, con el **dueño original** intacto y tú como controlador mientras siga en juego; si sale del juego va a la zona de su dueño. |
| **#086 Elías** | Se conserva el texto de `CardDb` («no recibe») hasta verificar la impresión; el comportamiento es el de la FAQ (el jugador no recibe el daño de los Aliados que Elías bloquea). |

## Estado de implementación del complemento

- **Implementado y probado:** #062 (cero permitido), #086 (pruebas de dos
  bloqueados y de que no es inmunidad; nota de transcripción registrada) y
  #239 Don de Belial (conversión C de la fuente pagada y condicional «si lo
  haces»).
- **Pendiente de implementar:** el reemplazo de daño de #130, la prevención de
  #167, el recargo de #139 sobre disparadas obligatorias y el control del Oro
  ajeno de #170.

## Decisiones del dictamen del 2026-11-06 (pendientes de implementar)

«Utilizar» = activadas + disparadas (#108/#135/#045/#262/#268); ventana de
Bloqueo de #130 (ya implementada); #021/#040 Gran Diluvio (Anular como
respuesta); #062 Sello desde la mano y límite de 5 Aliados/turno; #075 Valefor
(contexto anidado); #092 Samael (hecho); #139 Rito (recargo a disparadas);
#167 Rugido (prevención al jugar); #170 Daga (Oros ajenos); #204 (hecho); #221
(hecho); #254/#292 Fisión (una carta por efecto);
#255 Colmillo (recargo por efecto con filtro de fuente); #286 Angelus (recargo
por acción, también al controlador).
