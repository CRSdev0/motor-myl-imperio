# Consultas históricas registradas — Especialista A

Fecha: 2026-10-05. Se registra cada ID de los dictámenes 02/03 para no omitir consultas anteriores. Sus respuestas se conservan como antecedentes, incluso revocadas o con lenguaje dudoso; no se adoptan ni se corrigen silenciosamente. No se afirma que todas sean ambigüedades pendientes.

<a id="a-d02-d7-1"></a>
## A-D02-D7.1

**Consulta/escenario histórico:** Jugador controla 2 Aliados Guerrero y 2 Aliados Sombra: la condición es `False`. Entra un tercer Guerrero (total 3 Guerreros, 2 Sombras): la condición pasa inmediatamente a `True`.

**Respuesta del documento histórico (no nueva decisión):** Significa tres o más Aliados que compartan una misma raza entre sí (cualquiera que sea). El caso límite 2 Humanos + 2 Azi NO cumple la condición porque ninguna raza individual alcanza la cota de 3.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d7-2"></a>
## A-D02-D7.2

**Consulta/escenario histórico:** Aliado defensor con 3 Aliados de la misma raza en mesa tiene +1 de Fuerza, pero puede ser afectado por habilidades desde el Cementerio rival. Aliado atacante en Batalla Mitológica tiene +1 de Fuerza y rechaza efectos provenientes de Mano/Cementerio/Destierro/Castillo.

**Respuesta del documento histórico (no nueva decisión):** NO DETERMINADO POR EL DAR.

**Estado:** La respuesta histórica conserva `NO DETERMINADO POR EL DAR`. El default conservador vigente del proyecto está documentado aparte en D14 y fijado por los datos y `tests/test_continuas.py`: Fuerza +1 general y protección solo al atacar. No convierte la respuesta en ruling oficial; el bloqueo efectivo de la protección sigue pendiente. La ruta disponible es consultiva y no es un punto seguro para emitir aviso (AV-41).

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d7-3"></a>
## A-D02-D7.3

**Consulta/escenario histórico:** Jugador A controla Trono del Dragón y 3 Dragones. Jugador B toma el control de uno de esos Dragones: ese Dragón pasa a tener el controlador B y pierde el bono del Trono de A.

**Respuesta del documento histórico (no nueva decisión):** Se refiere estrictamente a los Aliados que **controlas** en tus zonas dentro del juego.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d7-4"></a>
## A-D02-D7.4

**Consulta/escenario histórico:** Oponente intenta activar desde su Cementerio una habilidad que destruya o reste Fuerza a un Aliado atacante protegido por Trono del Dragón: el motor descarta el efecto sobre ese Aliado.

**Respuesta del documento histórico (no nueva decisión):** Sí, bloquea absolutamente cualquier habilidad originada en el Castillo (que es zona fuera del juego), así como Cementerio, Destierro o Mano.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-1"></a>
## A-D02-D8.1

**Consulta/escenario histórico:** Jugador rival tiene 1 carta en Cementerio con Exhumar. Al intentar jugarla, el motor no le permite declararla a menos que seleccione una carta de su mano para Barajarla como coste adicional.

**Respuesta del documento histórico (no nueva decisión):** Es una **condición de evasión de restricción / coste adicional opcional**, NO una habilidad activada independiente.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-2"></a>
## A-D02-D8.2

**Consulta/escenario histórico:** Jugador declara Exhumar desde Cementerio: en Paso A se valida que tenga $\ge 1$ carta en mano; en Paso B se mueve esa carta al Castillo y se pagan los Oros correspondientes.

**Respuesta del documento histórico (no nueva decisión):** Se comprueba en el **Paso A** (verificación de legalidad de la acción) y se paga en el **Paso B** (pago de costes).

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-3"></a>
## A-D02-D8.3

**Consulta/escenario histórico:** Jugador con cartas en mano elige "Cancelar/No pagar coste adicional": el intento de jugar la carta de Cementerio se revierte limpiamente sin alterar el estado de juego.

**Respuesta del documento histórico (no nueva decisión):** Si el jugador se niega o decide no pagarlo, la acción es **ilegal** y no puede declararse ni intentarse.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-4"></a>
## A-D02-D8.4

**Consulta/escenario histórico:** Jugador con 0 cartas en mano intenta jugar Talismán con Exhumar de su Cementerio con Libro de Enoc en Reserva rival: la acción está bloqueada por el motor.

**Respuesta del documento histórico (no nueva decisión):** Si no tiene cartas en la mano, la acción es **ilegal** (la restricción opera plenamente y bloquea la jugada).

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-5"></a>
## A-D02-D8.5

**Consulta/escenario histórico:** Aliado en Cementerio con habilidad activable "Puedes Desterrar esta carta de tu Cementerio para...": requiere barajar carta de la mano para poder activarse.

**Respuesta del documento histórico (no nueva decisión):** Sí, cubre taxativamente **ambas cosas**: jugar cartas Y activar habilidades desde Cementerio o Destierro.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-6"></a>
## A-D02-D8.6

**Consulta/escenario histórico:** El propio controlador de Libro de Enoc intenta jugar una carta con Exhumar desde su Cementerio: debe barajar una carta de su propia mano.

**Respuesta del documento histórico (no nueva decisión):** Se aplica a **ambos jugadores** de forma simétrica mientras Libro de Enoc esté en la Reserva de su controlador.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d8-7"></a>
## A-D02-D8.7

**Consulta/escenario histórico:** Jugador B baraja carta de su mano para pagar: la carta ingresa al Castillo de B y el Castillo de B queda marcado para barajarse.

**Respuesta del documento histórico (no nueva decisión):** Sí, la carta va al **Mazo Castillo del jugador que la paga**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d9-1"></a>
## A-D02-D9.1

**Consulta/escenario histórico:** Con Libro de Enoc en Oro Pagado, un Aliado recibe daño de combate letal o es objetivo de un Talismán que dice "Destruye un Aliado": el Aliado sobrevive en la Línea de Defensa.

**Respuesta del documento histórico (no nueva decisión):** Sí, funciona **exactamente igual** que la keyword impresa para prevenir cualquier forma de destrucción.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d9-2"></a>
## A-D02-D9.2

**Consulta/escenario histórico:** Aliado de Fuerza impresa 3 ataca. Durante la Guerra de Talismanes se paga un Oro moviendo Libro de Enoc a Oro Pagado. En Asignación de Daño, el Aliado asigna 4 de daño.

**Respuesta del documento histórico (no nueva decisión):** Ataca con 4; la Fuerza es dinámica y se evalúa en el instante de la comprobación y asignación de daño.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d9-3"></a>
## A-D02-D9.3

**Consulta/escenario histórico:** Aliados en la Línea de Defensa u ofensiva del jugador reciben el bono; los del rival no, aunque originalmente fueran cartas del mazo del jugador.

**Respuesta del documento histórico (no nueva decisión):** Se refiere a los Aliados que **controlas**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d10-1"></a>
## A-D02-D10.1

**Consulta/escenario histórico:** Dagon entra con 1 Oro Azi en juego (Fuerza 3). Luego se destruye ese Oro Azi: la Fuerza de Dagon cae instantáneamente a 1.

**Respuesta del documento histórico (no nueva decisión):** Se recalcula continuamente en tiempo real; se utiliza el valor exacto al momento de la comprobación.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d10-2"></a>
## A-D02-D10.2

**Consulta/escenario histórico:** Jugador controla Dagon, 1 Oro Inicial y 1 Escamas de Azi: Dagon gana +2 de Fuerza (cuenta 1 Oro Azi, no 2).

**Respuesta del documento histórico (no nueva decisión):** Significa un Oro que posee la designación/habilidad Azi (sea por nombre como *Escamas de Azi*, por texto continuo, o por haber sido convertido en Oro Azi). Los Oros NO heredan la raza de los Aliados controlados.

**Estado:** REVOCADO por dictamen 03 D21.1; no aplicar.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d10-3"></a>
## A-D02-D10.3

**Consulta/escenario histórico:** En Guerra de Talismanes un Talismán destierra Escamas de Azi: Dagon pierde los 2 de Fuerza antes de llegar a la Asignación de Daño.

**Respuesta del documento histórico (no nueva decisión):** Sí, el bonus desaparece **de inmediato**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d10-4"></a>
## A-D02-D10.4

**Consulta/escenario histórico:** Jugador tiene 2 Escamas de Azi en el Castillo y 1 en la Reserva: Dagon cuenta 1 Oro Azi (+2 Fuerza).

**Respuesta del documento histórico (no nueva decisión):** Solo se cuentan los Oros en zonas dentro del juego (**Reserva de Oro y Zona de Oro Pagado**).

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d11-1"></a>
## A-D02-D11.1

**Consulta/escenario histórico:** Estando El Bandido Egipcio en juego, un jugador baja un Oro con habilidad "Cuando entra en juego Roba una carta": la habilidad no se dispara.

**Respuesta del documento histórico (no nueva decisión):** Es una **restricción continua general** que aplica a **todos los Oros** mientras El Bandido Egipcio permanezca en juego.

**Estado:** Texto de carta inicial corregido; ver D4 de decisiones, activar no equivale a disparar.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d11-2"></a>
## A-D02-D11.2

**Consulta/escenario histórico:** Un Oro con habilidad "Cuando salga del juego..." es enviado por El Bandido Egipcio desde el Castillo al Cementerio: no se dispara su habilidad de salida.

**Respuesta del documento histórico (no nueva decisión):** **NO**, no disparan habilidades de "sale del juego".

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d11-3"></a>
## A-D02-D11.3

**Consulta/escenario histórico:** Un Oro con "Una vez por turno" es botado al Cementerio y luego recuperado en el mismo turno: su contador de uso está intacto (0 usos).

**Respuesta del documento histórico (no nueva decisión):** **NO**, no cuenta como habilidad usada.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-1"></a>
## A-D02-D12.1

**Consulta/escenario histórico:** Jugador juega desde el Cementerio a través de Mammon un Aliado Bestia con ETB "Roba una carta": en el Paso D el rival puede anularlo; si no lo hace, el Aliado entra y su jugador roba una carta.

**Respuesta del documento histórico (no nueva decisión):** Sigue el **proceso completo de jugar una carta (DAR Sección 6, pasos A al E)** y entra en juego disparando su propio ETB.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-2"></a>
## A-D02-D12.2

**Consulta/escenario histórico:** Aliado Bestia de coste 2 con otra reducción pasiva de 1 Oro: con Mammon se reduce en otro Oro, quedando en coste 0 en el Paso B1.

**Respuesta del documento histórico (no nueva decisión):** Se aplica en el **Paso B1** (cálculo de reducción/aumento de coste de la carta), sumándose a otras reducciones antes de computar costes adicionales.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-3"></a>
## A-D02-D12.3

**Consulta/escenario histórico:** Jugar Aliado de coste 2 mediante Mammon descuenta 1 Oro obligatoriamente, costando 1 Oro.

**Respuesta del documento histórico (no nueva decisión):** La reducción es parte inherente de la condición de juego de la habilidad: si eliges jugarlo bajo Mammon, la reducción se aplica obligatoriamente.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-4"></a>
## A-D02-D12.4

**Consulta/escenario histórico:** Jugador usa Mammon para jugar una Bestia de coste impreso 0 desde el Cementerio: la jugada es perfectamente legal y paga 0 Oros.

**Respuesta del documento histórico (no nueva decisión):** **ES UTILIZABLE.** Si la carta ya cuesta 0, se juega pagando 0 Oros y el beneficio de reducción simplemente no produce cambio numérico adicional.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-5"></a>
## A-D02-D12.5

**Consulta/escenario histórico:** Jugador controla 2 copias de Mammon: puede jugar un Aliado Bestia con el primer Mammon y otro Aliado Bestia con el segundo Mammon en el mismo turno.

**Respuesta del documento histórico (no nueva decisión):** Es por **instancia de Mammon en juego**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d12-6"></a>
## A-D02-D12.6

**Consulta/escenario histórico:** Aliado Bestia jugado desde el Cementerio entra en Línea de Defensa: su trigger ETB se encola y resuelve.

**Respuesta del documento histórico (no nueva decisión):** **SÍ, absolutamente.** Dispara su propio ETB normalmente al entrar.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d13-1"></a>
## A-D02-D13.1

**Consulta/escenario histórico:** Jugador activa Tetramorfo, destierra una carta de su Cementerio como coste (Paso B) y elige como objetivo un Aliado oponente en la Línea de Defensa (Paso A).

**Respuesta del documento histórico (no nueva decisión):** Es una carta **distinta** en juego que el jugador elige haciendo objetivo en el Paso A, NO la carta desterrada como coste.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d13-2"></a>
## A-D02-D13.2

**Consulta/escenario histórico:** Oponente controla 2 copias de un Aliado en Línea de Defensa y tiene 1 copia en mano: las 2 copias en mesa pierden su habilidad; la copia en mano la conserva.

**Respuesta del documento histórico (no nueva decisión):** Aplica a la carta objetivo y a todas sus copias **EN JUEGO**. No afecta al Mazo Castillo ni a la mano.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d13-3"></a>
## A-D02-D13.3

**Consulta/escenario histórico:** Aliado con Furia e Indestructible es afectado por Tetramorfo: pierde Furia (no puede atacar ese turno) y pierde Indestructible (puede ser destruido).

**Respuesta del documento histórico (no nueva decisión):** Pierde **toda la caja de texto** (habilidades impresas, keywords, condiciones y costes) y las habilidades continuas/otorgadas.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d13-4"></a>
## A-D02-D13.4

**Consulta/escenario histórico:** Carta silenciada es subida a la mano y vuelta a jugar en el mismo turno: entra a la Línea de Defensa con todas sus habilidades activas.

**Respuesta del documento histórico (no nueva decisión):** Hasta la Fase Final **del turno en curso**. Si sale y vuelve a entrar antes de esa fase, entra como copia nueva y **recupera su habilidad**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d13-5"></a>
## A-D02-D13.5

**Consulta/escenario histórico:** El selector de objetivos de Tetramorfo rechaza cualquier ID de carta que no resida en una línea de juego.

**Respuesta del documento histórico (no nueva decisión):** **NO**, no se puede elegir una carta en el Mazo Castillo.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d14-1"></a>
## A-D02-D14.1

**Consulta/escenario histórico:** Ejemplo no reconstruido automáticamente; consultar original.

**Respuesta del documento histórico (no nueva decisión):** La lista de 21 cartas proporcionada estaba **incompleta**. Existen **35 cartas** en el pool de 200 que interactúan con Anulación, Cancelación o Prevención.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d14-2"></a>
## A-D02-D14.2

**Consulta/escenario histórico:** Jugador intenta usar *Invocar Anfibios* ("Cancela una habilidad") contra una habilidad de un Bandido mientras está en juego *Canaán* ("Tus Bandido no pueden ser cancelados"): la cancelación falla y la habilidad resuelve.

**Respuesta del documento histórico (no nueva decisión):** Se comprueban de forma continua y en el momento exacto del intento de cancelación (Paso D); como regla en negativo, **prevalecen de forma absoluta** y protegen tanto habilidades disparadas como activadas y de ventana.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d14-3"></a>
## A-D02-D14.3

**Consulta/escenario histórico:** Al resolver "Destruye un Aliado, Luego Roba una carta": una vez destruido el Aliado, el robo se ejecuta directamente sin ceder prioridad al oponente.

**Respuesta del documento histórico (no nueva decisión):** **SÍ: los efectos situados después del conector "Luego"** y las búsquedas en zonas privadas se resuelven sin ventana de respuesta intermedia.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d14-4"></a>
## A-D02-D14.4

**Consulta/escenario histórico:** Jugar *Juicio de Metatrón* ("No puede ser Anulado"): el oponente no puede seleccionar esta carta con *Visión de Enoc* ("Anula un Talismán").

**Respuesta del documento histórico (no nueva decisión):** El subconjunto mínimo indispensable hoy se compone de: **(1) Flags de condición de inmunidad estática** (`no_puede_ser_anulado`, `no_puede_ser_cancelado`), **(2) Interceptor de Anulación de cartas en Paso D de jugar**, y **(3) Flags de Prevención de daño/afectación**. Las respuestas reactivas intercaladas complejas pueden posponerse.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d15-1"></a>
## A-D02-D15.1

**Consulta/escenario histórico:** Entra un Aliado con habilidad continua "Tus Aliados ganan 1 de Fuerza" y un ETB "Hace daño igual a su Fuerza": el daño del ETB toma la Fuerza ya incrementada por la continua.

**Respuesta del documento histórico (no nueva decisión):** El ETB de una carta ve **YA APLICADA su propia habilidad continua** y las continuas de todas las cartas que hayan entrado.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d15-2"></a>
## A-D02-D15.2

**Consulta/escenario histórico:** En mitad de la Guerra de Talismanes se destruye un Tótem que daba +1 de Fuerza: inmediatamente la Fuerza de todos los Aliados disminuye en 1 para la siguiente acción de la misma ventana.

**Respuesta del documento histórico (no nueva decisión):** De forma **instantánea y continua** ante cualquier mutación de estado. No hay un "paso de recálculo"; es una función de evaluación continua del estado de juego.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d15-3"></a>
## A-D02-D15.3

**Consulta/escenario histórico:** Una habilidad dice: "Pon un Oro Azi en juego, luego Dagon hace daño igual a su Fuerza": la Fuerza de Dagon ya incluye el nuevo Oro Azi al momento de ejecutar la segunda parte.

**Respuesta del documento histórico (no nueva decisión):** Se recalcula **en el momento exacto en que la mutación de estado se produce** (en mitad de la resolución del efecto atómico que movió la carta).

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d16-1"></a>
## A-D02-D16.1

**Consulta/escenario histórico:** Jugador controla 2 Tronos del Dragón cumpliendo ambos la condición de raza: sus Aliados ganan +2 de Fuerza total (+1 por cada Trono).

**Respuesta del documento histórico (no nueva decisión):** **SÍ, se acumulan** (suman +2 de Fuerza).

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d16-2"></a>
## A-D02-D16.2

**Consulta/escenario histórico:** Fuerza base 2 + Bono Trono (+1) + Bono Libro (+1) = 4, independientemente de cuál carta entró primero.

**Respuesta del documento histórico (no nueva decisión):** El orden es indistinto; el resultado matemático es el mismo al tratarse de sumas algebraicas.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d02-d16-3"></a>
## A-D02-D16.3

**Consulta/escenario histórico:** Aliado con Fuerza 2 recibe +1 de una fuente y +2 de otra: su Fuerza resultante es $2 + 1 + 2 = 5$.

**Respuesta del documento histórico (no nueva decisión):** Es una **SUMA**, no el valor mayor.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_02_continuas_activadas.md](../../../docs/dar/dictamen_02_continuas_activadas.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d17-1"></a>
## A-D03-D17.1

**Consulta/escenario histórico:** Jugador A dispara el ETB de #073 *Dagon*. En su Castillo se encuentran #151 *Azi Demoniaco*, #152 *Azi del Abismo*, #175 *Escamas de Azi* y #001 *Caballero Templario*. El motor debe ofrecer como objetivos válidos a #151, #152 y #175.

**Respuesta del documento histórico (no nueva decisión):** "una carta de nombre Azi" significa cualquier carta cuyo nombre **contiene** "Azi" como palabra o raíz (concordancia de nombre). No exige coincidencia exacta de la totalidad del nombre.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d17-2"></a>
## A-D03-D17.2

**Consulta/escenario histórico:** Jugador A declara el juego de #167 *Rugido de Titán*. Jugador B intenta responder con una carta de anulación (ej. *Fe sin Límite*). El motor bloquea la acción o determina que la anulación queda prevenida sin efecto, completando la resolución de *Rugido de Titán*.

**Respuesta del documento histórico (no nueva decisión):** **SÍ, #167 Rugido de Titán se auto-protege.** Al tener la raíz "Titán" en su propio nombre, califica formalmente como "una carta Titán" y su cláusula de prevención impide que sea Anulada, cancelada o afectada por efectos oponentes mientras se encuentra en la Pila de resolución.

**Estado:** Antecedente con terminología pila; no adoptar esa terminología como arquitectura MyL.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d17-3"></a>
## A-D03-D17.3

**Consulta/escenario histórico:** Jugador A inflige daño con #075 *Valefor* y activa su habilidad de conversión. La carta pasa al Oro Pagado con tipo Oro y nombre "Azi". Al chequear condiciones de Oros Azi, el motor reconoce a esta carta como un Oro de nombre "Azi".

**Respuesta del documento histórico (no nueva decisión):** #075 Valefor **pasa a llamarse "Azi"** (su nombre de juego se sustituye por "Azi") además de transformarse en tipo Oro, ganar la habilidad descrita y moverse a la zona de Oro Pagado hasta el próximo turno.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d18-1"></a>
## A-D03-D18.1

**Consulta/escenario histórico:** Jugador A activa el efecto de #175 *Escamas de Azi* ("buscar un Oro o un Azi"). El filtro evalúa `card.is_oro() or "Azi" in card.name`. El motor muestra tanto cartas Oro como a los Aliados #151 *Azi Demoniaco* y #152 *Azi del Abismo*.

**Respuesta del documento histórico (no nueva decisión):** **Es una referencia por concordancia de nombre / arquetipo.** NO constituye un tipo de carta ni una categoría reglamentaria formal del DAR, sino una elipsis de diseño propia de *Mitos y Leyendas* para abreviar "carta [de nombre] X".

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d18-2"></a>
## A-D03-D18.2

**Consulta/escenario histórico:** Se juega #176 *Daga del Bandido* ("Tus Aliados Bandido ganan 1 de Fuerza"). El motor otorga +1 de Fuerza automáticamente a #140 *Bandido del Desierto* y #170 *Bandido del Abismo*.

**Respuesta del documento histórico (no nueva decisión):** No es una categoría vacía: **es un arquetipo por concordancia de nombre plenamente poblado en la edición**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d18-3"></a>
## A-D03-D18.3

**Consulta/escenario histórico:** #075 *Valefor* está convertido como "Oro de nombre Azi". Un efecto pide "destruye un Azi" o "busca un Azi". Valefor es objetivo legal y válido para dicho efecto.

**Respuesta del documento histórico (no nueva decisión):** **SÍ, cuenta como "un Azi" y como "de nombre Azi".** Al haber adoptado el nombre "Azi" por conversión, satisface simultáneamente cualquier filtro abreviado ("un Azi") o formal ("de nombre Azi").

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d19-1"></a>
## A-D03-D19.1

**Consulta/escenario histórico:** Jugador A controla a #073 *Dagon* y 3 copias de #175 *Escamas de Azi* en su reserva de Oros. El conjunto de nombres es `{"Escamas de Azi"}` (tamaño 1). Dagon gana exactamente +2 de Fuerza (Fuerza final: 4), no +6.

**Respuesta del documento histórico (no nueva decisión):** "de distinto nombre" significa **distinto nombre entre sí** dentro del conjunto de Oros Azi que controles. No significa distinto respecto a Dagon.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d19-2"></a>
## A-D03-D19.2

**Consulta/escenario histórico:** - **Caso A (Copias repetidas):** Controlas 3 *Escamas de Azi*. Con lectura "entre sí" (CORRECTA) -> bono = +2. Con lectura "distinto a Dagon" (INCORRECTA) -> bono = +6 (error de reglas).

**Respuesta del documento histórico (no nueva decisión):** **SÍ, existe una diferencia crítica en partidas reales.** Permite evitar que copias duplicadas del mismo Oro Azi inflen artificialmente la bonificación de Dagon.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d20-1"></a>
## A-D03-D20.1

**Consulta/escenario histórico:** Jugador A controla #026 *Trono del Dragón*, 2 Aliados Caballero comunes y #245 *Custodios* (Caballero/Guerrero/Héroe). El conteo para Caballero es 3. La habilidad de *Trono del Dragón* se activa satisfactoriamente.

**Respuesta del documento histórico (no nueva decisión):** **SÍ, cuenta como Caballero, como Guerrero y como Héroe a la vez.** Por ende, 2 Aliados puramente Caballeros + #245 Custodios totalizan 3 Aliados de la misma Raza (Caballero) y cumplen la condición de #026 *Trono del Dragón*.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d20-2"></a>
## A-D03-D20.2

**Consulta/escenario histórico:** Un efecto afecta a "Guerreros" y otro a "Héroes". Ambos efectos se aplican con total validez sobre #245 *Custodios*, con independencia de que "Caballero" figure primero en la tarjeta física.

**Respuesta del documento histórico (no nueva decisión):** **Es un conjunto matemático no ordenado.** El orden en que aparecen impresas las razas no otorga ninguna precedencia reglamentaria.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d20-3"></a>
## A-D03-D20.3

**Consulta/escenario histórico:** Jugador A controla #245 *Custodios*, #248 *Paladín David* y 1 *Héroe* cualquiera. El conteo de Héroes es 3. *Trono del Dragón* se dispara.

**Respuesta del documento histórico (no nueva decisión):** Las 9 cartas multiraza (#245 a #250, y conceptuales #298 a #300) actúan como **enlaces o puentes raciales cruzados**, flexibilizando notablemente la activación de #026 Trono del Dragón.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d21-1"></a>
## A-D03-D21.1

**Consulta/escenario histórico:** En la inicialización de cartas, verificar que `#073 Dagon` tiene `razas == [Raza.DRAGON]`. No debe existir ninguna bandera ni atributo de `Raza.AZI`.

**Respuesta del documento histórico (no nueva decisión):** **CONFIRMADO AL 100%. Ninguna carta de las 302 contiene la frase "Se considera X en todas las Zonas".** Dicha cláusula fue una invención o ruido de la API pública raspada. D10.2 del Dictamen 02 queda formalmente **REVOCADO Y SUSTITUIDO**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d21-2"></a>
## A-D03-D21.2

**Consulta/escenario histórico:** Comprobar que en el motor ninguna carta activa reglas especiales de mutación racial en Castillo, Mano o Cementerio.

**Respuesta del documento histórico (no nueva decisión):** **La cláusula no existe en la edición Ángeles y Demonios: Vigilantes.** Si bien en bloques históricos de MyL existieron habilidades similares para razas reales (ej. "Se considera Dragón en todas las zonas"), en esta edición el set de 302 cartas está cerrado y no contiene dicha mecánica.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d22-1"></a>
## A-D03-D22.1

**Consulta/escenario histórico:** Validación de integridad en tests: `assert set(Raza) == {"Sombra", "Caballero", "Eterno", "Bestia", "Sacerdote", "Dragon", "Faerie", "Guerrero", "Heroe"}`.

**Respuesta del documento histórico (no nueva decisión):** Las 9 razas identificadas (**Sombra, Caballero, Eterno, Bestia, Sacerdote, Dragón, Faerie, Guerrero, Héroe**) representan la **lista exhaustiva y oficial de Razas para el formato Imperio / Ángeles y Demonios: Vigilantes**.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.

<a id="a-d03-d22-2"></a>
## A-D03-D22.2

**Consulta/escenario histórico:** Jugador A controla 2 Aliados Dragón y 1 Tótem en juego. El motor evalúa que solo hay 2 Aliados Dragón; la condición de Trono del Dragón resulta falsa.

**Respuesta del documento histórico (no nueva decisión):** **CORRECTO. Un Tótem con Fuerza jamás cuenta para "tres Aliados de la misma Raza".** Un Tótem no es un Aliado y carece por completo de Raza según las reglas del juego.

**Estado:** Antecedente recibido; sin validación normativa ni del motor en este registro.

**Procedencia:** Especialista A por atribución retrospectiva del usuario (2026-10-05). **Informe de fuentes nuevo:** no aportado. **Antecedente local conservado:** [dictamen_03_razas_nombres.md](../../../docs/dar/dictamen_03_razas_nombres.md). Las citas, porcentajes de certeza y afirmaciones del original no se certifican aquí. No equivale a ruling oficial ni PASS técnico.
