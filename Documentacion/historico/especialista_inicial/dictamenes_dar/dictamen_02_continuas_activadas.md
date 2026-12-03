# DICTAMEN 02 — Habilidades Continuas, Activadas y Ventana de Respuesta

**Destinatario:** Equipo de desarrollo del simulador (`C:\Users\Zek\Desktop\Pruebas_Anonimo`)  
**Especialista:** Reglas de Mitos y Leyendas (*Imperio — Ángeles y Demonios: Vigilantes*)  
**Fecha:** 2026-09-26  
**Fuentes autorizadas:** DAR oficial (abril 2026), Fe de Erratas oficial (mayo 2026), base de datos de cartas canónica (`datos/habilidades_6b.json`).

---

### D7.1 — BLOQUEANTE
**Veredicto:** Significa tres o más Aliados que compartan una misma raza entre sí (cualquiera que sea). El caso límite 2 Humanos + 2 Azi NO cumple la condición porque ninguna raza individual alcanza la cota de 3.
**Cita DAR:** `docs/dar/secciones/04_comenzar_partida.md:11-12` — "Además, en Imperio Racial todos tus Aliados deben ser de la misma raza o sin raza..."
**Consecuencia para el motor:** El predicado debe agrupar los Aliados controlados por su conjunto de razas y comprobar si `max(count_by_raza.values()) >= 3`.
**Caso de prueba:** Jugador controla 2 Aliados Guerrero y 2 Aliados Sombra: la condición es `False`. Entra un tercer Guerrero (total 3 Guerreros, 2 Sombras): la condición pasa inmediatamente a `True`.

---

### D7.2 — BLOQUEANTE
**Veredicto:** NO DETERMINADO POR EL DAR.
**NO DETERMINADO POR EL DAR.**
**Qué haría falta:** La Fe de Erratas debería explicitar la puntuación: *"tus Aliados ganan 1 de Fuerza. Mientras atacan, no pueden ser afectados..."* (si la Fuerza es permanente en mesa) o *"Mientras ataquen, tus Aliados ganan 1 de Fuerza y no pueden ser afectados..."* (si ambos dependen del ataque).
**Default conservador propuesto:** Lectura restrictiva por proximidad sintáctica conservadora: la protección aplica únicamente a los Aliados que están en la Línea de Ataque ("mientras atacan"), mientras que el +1 de Fuerza aplica continuamente a todos tus Aliados en juego si se cumple el umbral racial de 3 Aliados. Es el default más conservador porque en MyL los bonos de Fuerza sin cláusula temporal al inicio aplican como modificador estático de mesa mientras se cumpla la condición.
**Consecuencia para el motor:** Si `condicion_raza == True`, aplicar `fuerza += 1` a todos los Aliados controlados. El flag `inmune_habilidades_fuera_del_juego` se activa únicamente si el Aliado tiene estado `atacando == True` (está en Línea de Ataque).
**Caso de prueba:** Aliado defensor con 3 Aliados de la misma raza en mesa tiene +1 de Fuerza, pero puede ser afectado por habilidades desde el Cementerio rival. Aliado atacante en Batalla Mitológica tiene +1 de Fuerza y rechaza efectos provenientes de Mano/Cementerio/Destierro/Castillo.

---

### D7.3 — SECUNDARIA
**Veredicto:** Se refiere estrictamente a los Aliados que **controlas** en tus zonas dentro del juego.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:124-126` — "Las cartas en Zonas dentro del juego tienen un controlador, que es el jugador dueño de esa Zona. Una carta en la Línea de Defensa oponente es controlada por el oponente..."
**Consecuencia para el motor:** Las consultas de "tus Aliados" deben filtrar por `aliado.controlador == self.jugador`, no por `aliado.owner`. Si el oponente toma el control de un Aliado tuyo, ese Aliado no recibe tus bonos.
**Caso de prueba:** Jugador A controla Trono del Dragón y 3 Dragones. Jugador B toma el control de uno de esos Dragones: ese Dragón pasa a tener el controlador B y pierde el bono del Trono de A.

---

### D7.4 — SECUNDARIA
**Veredicto:** Sí, bloquea absolutamente cualquier habilidad originada en el Castillo (que es zona fuera del juego), así como Cementerio, Destierro o Mano.
**Cita DAR:** `docs/dar/secciones/02_zonas.md:12` — "El Castillo es una zona fuera del juego y es de información privada." y `docs/dar/secciones/08_glosario.md:11-14` — "entendiendo afectar como modificar las facultades... y/o las características de un jugador o una carta (el coste, la Fuerza, su habilidad, su Raza, la Zona en la que se encuentra, etc.)."
**Consecuencia para el motor:** El interceptor de efectos debe verificar: si `objetivo.atacando and fuente.zona in [CASTILLO, CEMENTERIO, DESTIERRO, MANO]`, la aplicación del efecto sobre ese Aliado se cancela/previene por inmunidad.
**Caso de prueba:** Oponente intenta activar desde su Cementerio una habilidad que destruya o reste Fuerza a un Aliado atacante protegido por Trono del Dragón: el motor descarta el efecto sobre ese Aliado.

---

### D8.1 — BLOQUEANTE
**Veredicto:** Es una **condición de evasión de restricción / coste adicional opcional**, NO una habilidad activada independiente.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:471-472` — "Si la restricción contiene un 'a menos que' se considera que es opcional realizar la acción para evitar la restricción."
**Consecuencia para el motor:** No genera una acción en la lista de habilidades activables. Al intentar jugar una carta o activar una habilidad desde Cementerio/Destierro, el motor comprueba si está Libro de Enoc en Reserva; de ser así, añade "Barajar una carta de la mano" a los requerimientos del Paso A/B.
**Caso de prueba:** Jugador rival tiene 1 carta en Cementerio con Exhumar. Al intentar jugarla, el motor no le permite declararla a menos que seleccione una carta de su mano para Barajarla como coste adicional.

---

### D8.2 — BLOQUEANTE
**Veredicto:** Se comprueba en el **Paso A** (verificación de legalidad de la acción) y se paga en el **Paso B** (pago de costes).
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:10-20` — "A. Declarar que se jugará la carta... se verifican y cumplen las condiciones... B. Pagar los posibles costes... B2.- Al resultado anterior, se le suman los costes adicionales..."
**Consecuencia para el motor:** La validación de si tiene cartas en mano para barajar ocurre en la verificación de legalidad (Paso A); el movimiento de la carta de la mano al Castillo ocurre en la fase atómica de pago de costes (Paso B).
**Caso de prueba:** Jugador declara Exhumar desde Cementerio: en Paso A se valida que tenga $\ge 1$ carta en mano; en Paso B se mueve esa carta al Castillo y se pagan los Oros correspondientes.

---

### D8.3 — SECUNDARIA
**Veredicto:** Si el jugador se niega o decide no pagarlo, la acción es **ilegal** y no puede declararse ni intentarse.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:121-122` — "Si no se puede cumplir una condición, no se puede intentar jugar esa carta o utilizar esa habilidad ya que el estado de juego no lo permite."
**Consecuencia para el motor:** La UI/API no habilita la acción de jugar o activar desde Cementerio/Destierro si el jugador no acepta el pago adicional.
**Caso de prueba:** Jugador con cartas en mano elige "Cancelar/No pagar coste adicional": el intento de jugar la carta de Cementerio se revierte limpiamente sin alterar el estado de juego.

---

### D8.4 — SECUNDARIA
**Veredicto:** Si no tiene cartas en la mano, la acción es **ilegal** (la restricción opera plenamente y bloquea la jugada).
**Cita DAR:** `docs/dar/secciones/08_glosario.md:168-171` — "Los costes deben poder pagarse exitosamente para intentar jugar una carta o utilizar una habilidad..."
**Consecuencia para el motor:** Si `len(jugador.mano) == 0`, cualquier intento de jugar o usar habilidades de Cementerio o Destierro devuelve inmediatamente `AccionIlegalError`.
**Caso de prueba:** Jugador con 0 cartas en mano intenta jugar Talismán con Exhumar de su Cementerio con Libro de Enoc en Reserva rival: la acción está bloqueada por el motor.

---

### D8.5 — SECUNDARIA
**Veredicto:** Sí, cubre taxativamente **ambas cosas**: jugar cartas Y activar habilidades desde Cementerio o Destierro.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:468-469` — "Una restricción se considera un efecto que limita las acciones que puede realizar cada jugador."
**Consecuencia para el motor:** El guardián de Libro de Enoc debe interceptar tanto el dispatcher de `jugar_carta` como el de `activar_habilidad` cuando `origen in [CEMENTERIO, DESTIERRO]`.
**Caso de prueba:** Aliado en Cementerio con habilidad activable "Puedes Desterrar esta carta de tu Cementerio para...": requiere barajar carta de la mano para poder activarse.

---

### D8.6 — SECUNDARIA
**Veredicto:** Se aplica a **ambos jugadores** de forma simétrica mientras Libro de Enoc esté en la Reserva de su controlador.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:468-470` — "Por ejemplo, sólo se puede jugar un Talismán por turno significa que cada jugador sólo puede jugar un Talismán por turno."
**Consecuencia para el motor:** La restricción afecta a `jugador_activo` y a `jugador_oponente` sin distinción.
**Caso de prueba:** El propio controlador de Libro de Enoc intenta jugar una carta con Exhumar desde su Cementerio: debe barajar una carta de su propia mano.

---

### D8.7 — SECUNDARIA
**Veredicto:** Sí, la carta va al **Mazo Castillo del jugador que la paga**.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:40-42` — "Hay efectos de cartas y habilidades que Barajan cartas en juego o en otras Zonas de juego, en dicho caso, siempre son Barajadas en los Mazos Castillos de sus respectivos dueños."
**Consecuencia para el motor:** Ejecutar `mover_a_castillo(carta, dueño=carta.owner)` y `barajar_castillo(carta.owner)`.
**Caso de prueba:** Jugador B baraja carta de su mano para pagar: la carta ingresa al Castillo de B y el Castillo de B queda marcado para barajarse.

---

### D9.1 — BLOQUEANTE
**Veredicto:** Sí, funciona **exactamente igual** que la keyword impresa para prevenir cualquier forma de destrucción.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:320-323` — "Indestructible. • Esta carta no puede ser Destruida. Esta habilidad impide que una carta en juego sea Destruida por efecto de cartas o habilidades y en caso de los Aliados, ser Destruidos durante la Asignación de Daño."
**Consecuencia para el motor:** Mientras Libro de Enoc esté en Oro Pagado, todos los Aliados controlados tienen el flag `CardFlag.INDESTRUCTIBLE` activado dinámicamente.
**Caso de prueba:** Con Libro de Enoc en Oro Pagado, un Aliado recibe daño de combate letal o es objetivo de un Talismán que dice "Destruye un Aliado": el Aliado sobrevive en la Línea de Defensa.

---

### D9.2 — BLOQUEANTE
**Veredicto:** Ataca con 4; la Fuerza es dinámica y se evalúa en el instante de la comprobación y asignación de daño.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:267-270` — "se considera como 'Fuerza' de un Aliado en juego la Fuerza actual que tenga dicho Aliado, considerando su Fuerza impresa, sus modificaciones de Fuerza y efectos continuos que apliquen sobre él."
**Consecuencia para el motor:** No congelar la Fuerza al declarar atacantes. El motor debe calcular `aliado.fuerza_actual` en el paso de Asignación de Daño (Paso 5.4).
**Caso de prueba:** Aliado de Fuerza impresa 3 ataca. Durante la Guerra de Talismanes se paga un Oro moviendo Libro de Enoc a Oro Pagado. En Asignación de Daño, el Aliado asigna 4 de daño.

---

### D9.3 — SECUNDARIA
**Veredicto:** Se refiere a los Aliados que **controlas**.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:124-126` — "Las cartas en Zonas dentro del juego tienen un controlador, que es el jugador dueño de esa Zona..."
**Consecuencia para el motor:** Filtrar por `aliados_en_juego(controlador=self.jugador)`.
**Caso de prueba:** Aliados en la Línea de Defensa u ofensiva del jugador reciben el bono; los del rival no, aunque originalmente fueran cartas del mazo del jugador.

---

### D10.1 — BLOQUEANTE
**Veredicto:** Se recalcula continuamente en tiempo real; se utiliza el valor exacto al momento de la comprobación.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:267-270` — "se considera como 'Fuerza' de un Aliado en juego la Fuerza actual que tenga dicho Aliado..."
**Consecuencia para el motor:** La propiedad `Dagon.fuerza` debe evaluarse como `@property def fuerza(self): return self.fuerza_base + (2 * contar_oros_azi(self.controlador)) + otros_modificadores`.
**Caso de prueba:** Dagon entra con 1 Oro Azi en juego (Fuerza 3). Luego se destruye ese Oro Azi: la Fuerza de Dagon cae instantáneamente a 1.

---

### D10.2 — BLOQUEANTE
**Veredicto:** Significa un Oro que posee la designación/habilidad Azi (sea por nombre como *Escamas de Azi*, por texto continuo, o por haber sido convertido en Oro Azi). Los Oros NO heredan la raza de los Aliados controlados.
**Cita DAR:** `docs/dar/secciones/01_elementos.md:24-25` — "Sólo las cartas de Aliado tienen una Raza asignada..." y `docs/dar/secciones/08_glosario.md:136-138` — "Convertir es un efecto de habilidades que transforma el tipo de una carta u otra característica..."
**Consecuencia para el motor:** Un Oro cuenta para Dagon si y solo si: (1) contiene "Azi" en su nombre (`Escamas de Azi`), (2) su texto dice "Se considera Azi", o (3) tiene un estado de modificación temporal activo de "Oro Azi" (otorgado ej. por *Zahhak* #067). Los Oros genéricos no se vuelven Azi por la presencia de Dagon.
**Caso de prueba:** Jugador controla Dagon, 1 Oro Inicial y 1 Escamas de Azi: Dagon gana +2 de Fuerza (cuenta 1 Oro Azi, no 2).

---

### D10.3 — SECUNDARIA
**Veredicto:** Sí, el bonus desaparece **de inmediato**.
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:31-33` — "mientras la carta esté en juego aplicará su efecto."
**Consecuencia para el motor:** Cualquier salida de zona de un Oro Azi descuenta 2 puntos de la Fuerza de Dagon sin esperar fin de fase.
**Caso de prueba:** En Guerra de Talismanes un Talismán destierra Escamas de Azi: Dagon pierde los 2 de Fuerza antes de llegar a la Asignación de Daño.

---

### D10.4 — SECUNDARIA
**Veredicto:** Solo se cuentan los Oros en zonas dentro del juego (**Reserva de Oro y Zona de Oro Pagado**).
**Cita DAR:** `docs/dar/secciones/08_glosario.md:124-128` — "Las cartas en Zonas dentro del juego tienen un controlador... una carta en el Cementerio oponente no es controlada por el oponente ya que no es una zona dentro del juego."
**Consecuencia para el motor:** El selector es `sum(1 for oro in [reserva + oro_pagado] if es_oro_azi(oro))`. El Castillo y Cementerio no se cuentan.
**Caso de prueba:** Jugador tiene 2 Escamas de Azi en el Castillo y 1 en la Reserva: Dagon cuenta 1 Oro Azi (+2 Fuerza).

---

### D11.1 — SECUNDARIA
**Veredicto:** Es una **restricción continua general** que aplica a **todos los Oros** mientras El Bandido Egipcio permanezca en juego.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:468-470` — "Una restricción se considera un efecto que limita las acciones que puede realizar cada jugador." y `docs/dar/secciones/07_habilidades.md:32-33`.
**Consecuencia para el motor:** Registrar una regla continua en el motor: mientras El Bandido Egipcio esté en mesa, ningún Oro que entre a la Reserva o al juego puede disparar triggers ETB.
**Caso de prueba:** Estando El Bandido Egipcio en juego, un jugador baja un Oro con habilidad "Cuando entra en juego Roba una carta": la habilidad no se dispara.

---

### D11.2 — SECUNDARIA
**Veredicto:** **NO**, no disparan habilidades de "sale del juego".
**Cita DAR:** `docs/dar/secciones/08_glosario.md:209-212` — "Una carta en la Línea de Defensa, Línea de Ataque, Línea de Apoyo, Reserva de Oro o Zona de Oro Pagado que es Desterrada, se considera que 'Sale del juego'."
**Consecuencia para el motor:** Mover cartas desde el Castillo al Cementerio no dispara triggers de `al_salir_del_juego`, pues el Castillo es una zona fuera del juego (DAR 2.1).
**Caso de prueba:** Un Oro con habilidad "Cuando salga del juego..." es enviado por El Bandido Egipcio desde el Castillo al Cementerio: no se dispara su habilidad de salida.

---

### D11.3 — SECUNDARIA
**Veredicto:** **NO**, no cuenta como habilidad usada.
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:26` — "Los Oros no se juegan y no tienen coste..." y `docs/dar/secciones/07_habilidades.md:65` — las habilidades solo se consideran utilizadas si transcurren del Paso A al E. Al ir directo del Castillo al Cementerio, no hay utilización de habilidad.
**Consecuencia para el motor:** El límite de una vez por turno de esos Oros no se consume si alguna vez llegaran a entrar posteriormente.
**Caso de prueba:** Un Oro con "Una vez por turno" es botado al Cementerio y luego recuperado en el mismo turno: su contador de uso está intacto (0 usos).

---

### D12.1 — BLOQUEANTE
**Veredicto:** Sigue el **proceso completo de jugar una carta (DAR Sección 6, pasos A al E)** y entra en juego disparando su propio ETB.
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:3-8` — "Jugar una carta le llamamos a la acción de intentar poner una carta en juego o resolver su efecto, pagando sus costes asociados... Las cartas se consideran siendo jugadas desde el paso A hasta el paso E."
**Consecuencia para el motor:** Invocar el pipeline estándar `jugar_carta(origen=CEMENTERIO, carta=aliado_bestia)`. Puede ser anulada en el Paso D; si no es anulada, entra en Línea de Defensa y dispara sus triggers ETB.
**Caso de prueba:** Jugador juega desde el Cementerio a través de Mammon un Aliado Bestia con ETB "Roba una carta": en el Paso D el rival puede anularlo; si no lo hace, el Aliado entra y su jugador roba una carta.

---

### D12.2 — BLOQUEANTE
**Veredicto:** Se aplica en el **Paso B1** (cálculo de reducción/aumento de coste de la carta), sumándose a otras reducciones antes de computar costes adicionales.
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:15-18` — "B1.- Se aumenta y/o reduce el coste (si no indica nada, hasta un mínimo de 1) de la carta por medio de efectos y sus condiciones de juego. El resultado de este cálculo es el coste de la carta que se está jugando..."
**Consecuencia para el motor:** En el cálculo de coste efectivo, aplicar `coste_calculado = max(0, coste_base - reduccion_mammon - otras_reducciones)`.
**Caso de prueba:** Aliado Bestia de coste 2 con otra reducción pasiva de 1 Oro: con Mammon se reduce en otro Oro, quedando en coste 0 en el Paso B1.

---

### D12.3 — SECUNDARIA
**Veredicto:** La reducción es parte inherente de la condición de juego de la habilidad: si eliges jugarlo bajo Mammon, la reducción se aplica obligatoriamente.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:109-111` — "Las condiciones se cumplen en el paso A y permanecen hasta resolver en el paso E... por ejemplo 'reduce su coste en un Oro'..."
**Consecuencia para el motor:** El motor aplica automáticamente el descuento de 1 Oro al invocar la acción de Mammon; no ofrece un prompt redundante para "rechazar el descuento".
**Caso de prueba:** Jugar Aliado de coste 2 mediante Mammon descuenta 1 Oro obligatoriamente, costando 1 Oro.

---

### D12.4 — SECUNDARIA
**Veredicto:** **ES UTILIZABLE.** Si la carta ya cuesta 0, se juega pagando 0 Oros y el beneficio de reducción simplemente no produce cambio numérico adicional.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:116-118` — "Lo que sí puede ocurrir es que una condición que ya se encuentre cumplida no produzca un cambio en el estado de juego." y DAR 7.1.
**Consecuencia para el motor:** No bloquear la acción si `coste == 0`. La habilidad permite jugar desde el Cementerio (cambio sustancial de estado de juego).
**Caso de prueba:** Jugador usa Mammon para jugar una Bestia de coste impreso 0 desde el Cementerio: la jugada es perfectamente legal y paga 0 Oros.

---

### D12.5 — SECUNDARIA
**Veredicto:** Es por **instancia de Mammon en juego**.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:101-102` — "Sin embargo, al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno."
**Consecuencia para el motor:** El flag de uso `ya_usada_este_turno` reside en la instancia física de Mammon, no en el jugador. Si Mammon sale y vuelve a entrar, o si controlas dos Mammon, cada uno tiene su propio uso.
**Caso de prueba:** Jugador controla 2 copias de Mammon: puede jugar un Aliado Bestia con el primer Mammon y otro Aliado Bestia con el segundo Mammon en el mismo turno.

---

### D12.6 — SECUNDARIA
**Veredicto:** **SÍ, absolutamente.** Dispara su propio ETB normalmente al entrar.
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:29-31` — "Si es un Aliado o Tótem, es puesta en juego bajo el control de quien la jugó..." y DAR 7.2.
**Consecuencia para el motor:** El pipeline dispara el evento `OnEnterPlay` para el Aliado recién ingresado.
**Caso de prueba:** Aliado Bestia jugado desde el Cementerio entra en Línea de Defensa: su trigger ETB se encola y resuelve.

---

### D13.1 — BLOQUEANTE
**Veredicto:** Es una carta **distinta** en juego que el jugador elige haciendo objetivo en el Paso A, NO la carta desterrada como coste.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:14-15` — "Si un efecto no especifica qué Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego."
**Consecuencia para el motor:** La habilidad requiere seleccionar un objetivo válido en juego en el Paso A: cualquier carta en juego que no sea Oro (Aliado, Arma, Tótem o Talismán en proceso).
**Caso de prueba:** Jugador activa Tetramorfo, destierra una carta de su Cementerio como coste (Paso B) y elige como objetivo un Aliado oponente en la Línea de Defensa (Paso A).

---

### D13.2 — BLOQUEANTE
**Veredicto:** Aplica a la carta objetivo y a todas sus copias **EN JUEGO**. No afecta al Mazo Castillo ni a la mano.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:14-15` — "Si un efecto no especifica qué Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego."
**Consecuencia para el motor:** Buscar en las zonas dentro del juego (Línea de Defensa, Ataque, Apoyo) todas las cartas cuyo nombre coincida con el objetivo y aplicarles el estado `habilidades_anuladas = True`. No alterar las cartas en Castillo, Cementerio ni Mano.
**Caso de prueba:** Oponente controla 2 copias de un Aliado en Línea de Defensa y tiene 1 copia en mano: las 2 copias en mesa pierden su habilidad; la copia en mano la conserva.

---

### D13.3 — SECUNDARIA
**Veredicto:** Pierde **toda la caja de texto** (habilidades impresas, keywords, condiciones y costes) y las habilidades continuas/otorgadas.
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:15-16` — "Los efectos que hagan perder la habilidad a una carta se refieren a toda la caja de texto, incluyendo condiciones, costes y efectos de esa habilidad o de ese Talismán."
**Consecuencia para el motor:** Silenciar completamente el objeto: pierde Furia, Imbloqueable, Indestructible, triggers ETB, habilidades activadas y efectos continuos.
**Caso de prueba:** Aliado con Furia e Indestructible es afectado por Tetramorfo: pierde Furia (no puede atacar ese turno) y pierde Indestructible (puede ser destruido).

---

### D13.4 — SECUNDARIA
**Veredicto:** Hasta la Fase Final **del turno en curso**. Si sale y vuelve a entrar antes de esa fase, entra como copia nueva y **recupera su habilidad**.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:101-102` — "Sin embargo, al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno."
**Consecuencia para el motor:** El modificador caduca en la Fase Final (Paso 5.5). Si la carta cambia de zona antes, el modificador se purga de la nueva entidad.
**Caso de prueba:** Carta silenciada es subida a la mano y vuelta a jugar en el mismo turno: entra a la Línea de Defensa con todas sus habilidades activas.

---

### D13.5 — SECUNDARIA
**Veredicto:** **NO**, no se puede elegir una carta en el Mazo Castillo.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:14-15` — "Si un efecto no especifica qué Zonas de juego afecta, debe entenderse que su alcance aplica solo a cartas en juego." y `docs/dar/secciones/02_zonas.md:12` (el Castillo es zona fuera del juego y privada).
**Consecuencia para el motor:** Los objetivos válidos del selector de Tetramorfo solo incluyen entidades en zonas dentro del juego.
**Caso de prueba:** El selector de objetivos de Tetramorfo rechaza cualquier ID de carta que no resida en una línea de juego.

---

### D14.1 — SECUNDARIA
**Veredicto:** La lista de 21 cartas proporcionada estaba **incompleta**. Existen **35 cartas** en el pool de 200 que interactúan con Anulación, Cancelación o Prevención.
**Cita DAR:** Catálogo canónico de `datos/habilidades_6b.json`. Cartas omitidas en la lista del usuario:
- #028 Miguel (*"Tus Aliados no pueden ser cancelados"*)
- #037 Juicio de Vigilantes (*"Si es Anulado genera dos Oros..."*)
- #041 Visión de Enoc (*"Anula un Talismán..."*)
- #042 Séptimo Sello (*"No puede ser Anulado..."*)
- #061 Sexto Sello (*"No puede ser Anulado..."*)
- #096 Expulsar el Mal (*"Anula una carta con Exhumar..."*)
- #101 Juicio de Metatrón (*"No puede ser Anulado..."*)
- #112 Diadema Angelical (*"...prevenir que una carta..."*)
- #113 Corona de la Bestia (*"...prevenir..."*)
- #135 Despertar de Behemot (*"No puede ser Anulada..."*)
- #136 Fin de Travesía (*"...no puede ser Anulado..."*)
- #140 Segundo Sello (*"...prevenir..."*)
- #166 Canto de los Serafin (*"Anula una carta oponente..."*)
- #199 Voces de Hielo (*"...prevenir..."*)
**Consecuencia para el motor:** Actualizar el registro de cartas de respuesta para incluir las 35 cartas identificadas.

---

### D14.2 — BLOQUEANTE
**Veredicto:** Se comprueban de forma continua y en el momento exacto del intento de cancelación (Paso D); como regla en negativo, **prevalecen de forma absoluta** y protegen tanto habilidades disparadas como activadas y de ventana.
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:73-75` — "siempre tendrá prioridad el efecto en negativo... entre realizar una acción y una restricción sobre esa acción el negativo es la restricción..." y `docs/dar/secciones/08_glosario.md:110-112`.
**Consecuencia para el motor:** En el hook `intentar_cancelar(habilidad)`: si `habilidad.fuente.inmune_cancelacion == True` o `controlador.tiene_inmunidad_cancelacion(habilidad)`, el intento de cancelación se rechaza como acción inválida.
**Caso de prueba:** Jugador intenta usar *Invocar Anfibios* ("Cancela una habilidad") contra una habilidad de un Bandido mientras está en juego *Canaán* ("Tus Bandido no pueden ser cancelados"): la cancelación falla y la habilidad resuelve.

---

### D14.3 — SECUNDARIA
**Veredicto:** **SÍ: los efectos situados después del conector "Luego"** y las búsquedas en zonas privadas se resuelven sin ventana de respuesta intermedia.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:347-348` — "No se puede responder a acciones que ocurrirán después de un luego, ya que no se sabe con certeza si ocurrirán realmente o no."
**Consecuencia para el motor:** Al ejecutar la segunda cláusula de un "Luego", el motor ejecuta la acción en el Paso E de forma atómica sin abrir un sub-paso D de respuesta.
**Caso de prueba:** Al resolver "Destruye un Aliado, Luego Roba una carta": una vez destruido el Aliado, el robo se ejecuta directamente sin ceder prioridad al oponente.

---

### D14.4 — BLOQUEANTE
**Veredicto:** El subconjunto mínimo indispensable hoy se compone de: **(1) Flags de condición de inmunidad estática** (`no_puede_ser_anulado`, `no_puede_ser_cancelado`), **(2) Interceptor de Anulación de cartas en Paso D de jugar**, y **(3) Flags de Prevención de daño/afectación**. Las respuestas reactivas intercaladas complejas pueden posponerse.
**Cita DAR:** `docs/dar/secciones/06_jugar_cartas.md:26-30` (Paso D y E) y `docs/dar/secciones/07_habilidades.md:61-64`.
**Consecuencia para el motor:** Implementar en el motor:
1. Verificación booleana estática en `jugar_carta`: si tiene "No puede ser Anulado", saltar Paso D de anulación o rechazar cartas anuladoras.
2. Hook de Anulación simple: permitir al rival jugar un Talismán con verbo `anular` en Paso D; si se anula, la carta va al Cementerio en Paso E.
3. Declarar pospuestas las 7 cartas de reacción reactiva pura de pila en el JSON.
**Caso de prueba:** Jugar *Juicio de Metatrón* ("No puede ser Anulado"): el oponente no puede seleccionar esta carta con *Visión de Enoc* ("Anula un Talismán").

---

### D15.1 — BLOQUEANTE
**Veredicto:** El ETB de una carta ve **YA APLICADA su propia habilidad continua** y las continuas de todas las cartas que hayan entrado.
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:35-36` — "comienzan a funcionar desde que la carta entra en juego, incluso antes de que se disparen las habilidades de entrada de esa carta u otras."
**Consecuencia para el motor:** En el Paso E de Jugar una Carta, primero se registra la carta en la zona y se activan sus auras continuas en el estado de juego; **después** se encolan y disparan los triggers ETB.
**Caso de prueba:** Entra un Aliado con habilidad continua "Tus Aliados ganan 1 de Fuerza" y un ETB "Hace daño igual a su Fuerza": el daño del ETB toma la Fuerza ya incrementada por la continua.

---

### D15.2 — SECUNDARIA
**Veredicto:** De forma **instantánea y continua** ante cualquier mutación de estado. No hay un "paso de recálculo"; es una función de evaluación continua del estado de juego.
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:30-35` — "A las habilidades continuas no se les puede responder... ya que no se utilizan en un instante particular sino que comienzan a funcionar desde que la carta entra en juego..."
**Consecuencia para el motor:** Implementar las propiedades modificadas por continuas como propiedades calculadas o reactivas (getters), no como variables fijas almacenadas que requieran refresco manual por fases.
**Caso de prueba:** En mitad de la Guerra de Talismanes se destruye un Tótem que daba +1 de Fuerza: inmediatamente la Fuerza de todos los Aliados disminuye en 1 para la siguiente acción de la misma ventana.

---

### D15.3 — SECUNDARIA
**Veredicto:** Se recalcula **en el momento exacto en que la mutación de estado se produce** (en mitad de la resolución del efecto atómico que movió la carta).
**Cita DAR:** `docs/dar/secciones/07_habilidades.md:11-14` y `08_glosario.md:267-270`.
**Consecuencia para el motor:** Al resolverse `zona.mover_carta(...)`, cualquier aura continua dependiente de cartas en esa zona actualiza su valor de inmediato para las siguientes instrucciones del mismo efecto.
**Caso de prueba:** Una habilidad dice: "Pon un Oro Azi en juego, luego Dagon hace daño igual a su Fuerza": la Fuerza de Dagon ya incluye el nuevo Oro Azi al momento de ejecutar la segunda parte.

---

### D16.1 — SECUNDARIA
**Veredicto:** **SÍ, se acumulan** (suman +2 de Fuerza).
**Cita DAR:** `docs/dar/secciones/08_glosario.md:267-270` — "se considera como 'Fuerza' de un Aliado en juego la Fuerza actual que tenga dicho Aliado, considerando su Fuerza impresa, sus modificaciones de Fuerza y efectos continuos que apliquen sobre él."
**Consecuencia para el motor:** Los efectos de modificación de Fuerza deben estructurarse como modificadores aditivos en una lista: `modificadores.append(+1)`. Dos fuentes idénticas añaden dos entradas separadas.
**Caso de prueba:** Jugador controla 2 Tronos del Dragón cumpliendo ambos la condición de raza: sus Aliados ganan +2 de Fuerza total (+1 por cada Trono).

---

### D16.2 — SECUNDARIA
**Veredicto:** El orden es indistinto; el resultado matemático es el mismo al tratarse de sumas algebraicas.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:267-270`.
**Consecuencia para el motor:** Las sumas y restas de Fuerza pueden procesarse en cualquier orden en el acumulador.
**Caso de prueba:** Fuerza base 2 + Bono Trono (+1) + Bono Libro (+1) = 4, independientemente de cuál carta entró primero.

---

### D16.3 — SECUNDARIA
**Veredicto:** Es una **SUMA**, no el valor mayor.
**Cita DAR:** `docs/dar/secciones/08_glosario.md:267-270` — "considerando su Fuerza impresa, sus modificaciones de Fuerza y efectos continuos que apliquen sobre él."
**Consecuencia para el motor:** Operador de acumulación: $\text{Fuerza} = \text{Fuerza}_{\text{base}} + \sum \Delta F$.
**Caso de prueba:** Aliado con Fuerza 2 recibe +1 de una fuente y +2 de otra: su Fuerza resultante es $2 + 1 + 2 = 5$.

---

## 6. Tabla Resumen de Respuestas

| Pregunta | Veredicto | Tipo | Carta / Sistema Afectado |
|---|---|---|---|
| **D7.1** | Comparten misma raza entre sí ($\ge 3$) | **BLOQUEANTE** | #026 Trono del Dragón |
| **D7.2** | NO DETERMINADO POR EL DAR (Default: Fuerza estática a todos; protección solo en ataque) | **BLOQUEANTE** | #026 Trono del Dragón |
| **D7.3** | Aliados bajo tu control en zonas de juego | SECUNDARIA | #026 Trono del Dragón |
| **D7.4** | Bloquea Castillo, Cementerio, Destierro y Mano | SECUNDARIA | #026 Trono del Dragón |
| **D8.1** | Coste/condición opcional para evadir restricción (NO habilidad activada) | **BLOQUEANTE** | #045 Libro de Enoc |
| **D8.2** | Se valida en Paso A y se paga en Paso B | **BLOQUEANTE** | #045 Libro de Enoc |
| **D8.3** | Si se niega, la acción es ilegal (no se declara) | SECUNDARIA | #045 Libro de Enoc |
| **D8.4** | Sin cartas en mano, la acción es ilegal | SECUNDARIA | #045 Libro de Enoc |
| **D8.5** | Cubre jugar cartas y activar habilidades | SECUNDARIA | #045 Libro de Enoc |
| **D8.6** | Aplica a ambos jugadores de forma simétrica | SECUNDARIA | #045 Libro de Enoc |
| **D8.7** | La carta va al Castillo de quien la paga | SECUNDARIA | #045 Libro de Enoc |
| **D9.1** | Funciona exactamente igual a la keyword impresa | **BLOQUEANTE** | #045 Libro de Enoc |
| **D9.2** | Ataca con 4; la Fuerza es dinámica en combate | **BLOQUEANTE** | #045 Libro de Enoc |
| **D9.3** | Aliados controlados | SECUNDARIA | #045 Libro de Enoc |
| **D10.1** | Recálculo continuo en tiempo real al consultar | **BLOQUEANTE** | #073 Dagon |
| **D10.2** | Solo Oros con nombre/texto/conversión Azi (no hereda) | **BLOQUEANTE** | #073 Dagon |
| **D10.3** | Desaparece de inmediato al salir de juego | SECUNDARIA | #073 Dagon |
| **D10.4** | Solo Oros en Reserva y Oro Pagado (en juego) | SECUNDARIA | #073 Dagon |
| **D11.1** | Restricción continua general para todos los Oros | SECUNDARIA | #127 El Bandido Egipcio |
| **D11.2** | No disparan "sale del juego" (Castillo no está en juego) | SECUNDARIA | #127 El Bandido Egipcio |
| **D11.3** | No cuenta como habilidad usada | SECUNDARIA | #127 El Bandido Egipcio |
| **D12.1** | Proceso completo DAR 6 (A-E) y dispara su ETB | **BLOQUEANTE** | #069 Mammon |
| **D12.2** | Se aplica en Paso B1 sumado a otras reducciones | **BLOQUEANTE** | #069 Mammon |
| **D12.3** | NO DETERMINADO POR EL DAR (Default: obligatorio si se usa la habilidad) | SECUNDARIA | #069 Mammon |
| **D12.4** | Es utilizable; si cuesta 0, paga 0 | SECUNDARIA | #069 Mammon |
| **D12.5** | Una vez por turno por instancia física | SECUNDARIA | #069 Mammon |
| **D12.6** | Sí, dispara su propio ETB normalmente | SECUNDARIA | #069 Mammon |
| **D13.1** | Carta distinta en juego elegida en Paso A | **BLOQUEANTE** | #212 Tetramorfo |
| **D13.2** | Copias presentes EN JUEGO (no Castillo/Mano) | **BLOQUEANTE** | #212 Tetramorfo |
| **D13.3** | Pierde toda la caja de texto, keywords y auras | SECUNDARIA | #212 Tetramorfo |
| **D13.4** | Hasta Fase Final del turno; si reingresa se restablece | SECUNDARIA | #212 Tetramorfo |
| **D13.5** | No se puede elegir en Mazo Castillo | SECUNDARIA | #212 Tetramorfo |
| **D14.1** | Incompleta (son 35 cartas con cancel/anul/preven) | SECUNDARIA | Sistema de Respuesta |
| **D14.2** | Inmunidad prevalece absolutamente en Paso D | **BLOQUEANTE** | Sistema de Respuesta |
| **D14.3** | Sí: cláusulas tras "Luego" y búsquedas privadas | SECUNDARIA | Sistema de Respuesta |
| **D14.4** | Subconjunto mínimo: flags de inmunidad + anulación en Paso D | **BLOQUEANTE** | Sistema de Respuesta |
| **D15.1** | ETB ve ya aplicada su propia continua | **BLOQUEANTE** | Sistema de Continuas |
| **D15.2** | Recálculo inmediato reactivo ante cada mutación | SECUNDARIA | Sistema de Continuas |
| **D15.3** | Se actualiza en el momento de la mutación | SECUNDARIA | Sistema de Continuas |
| **D16.1** | Se acumulan aditivamente (+1 y +1 = +2) | SECUNDARIA | Sistema de Continuas |
| **D16.2** | Orden indistinto (conmutativo) | SECUNDARIA | Sistema de Continuas |
| **D16.3** | Es una suma estricta de modificadores | SECUNDARIA | Sistema de Continuas |

---

## 7. Lo que desbloquea esto (Plan de Implementación Ordenado)

1. **Desbloqueo Inmediato (Paso 1): Motor de Modificadores Continuos Reactivos (D15, D16, D9.2, D10.1)**
   - Implementar `Fuerza` como propiedad calculada dinámica (`@property`) que suma base + continuas + bonos temporales.
   - Activar auras continuas en el Paso E de Jugar una Carta **antes** de disparar los eventos ETB (D15.1).
   - Acumulación aditiva de múltiples fuentes continuas (+1 y +1 = +2) (D16.1, D16.3).

2. **Desbloqueo de Cartas Clave (Paso 2):**
   - **Trono del Dragón (#026):** Evaluación de `max(frecuencia_raza) >= 3` y asignación de bonos (D7.1, D7.2).
   - **Libro de Enoc (#045):** Guardián en Paso A/B para jugar desde Cementerio/Destierro exigiendo barajar de mano como coste condicional (D8.1, D8.2), y aura de Indestructible en Oro Pagado (D9.1).
   - **Dagon (#073):** Contador de Oros Azi que evalúa cartas en Reserva/Pagado con rasgo Azi (sin herencia mágica de raza) (D10.2).
   - **Mammon (#069):** Pipeline estándar de jugar desde Cementerio con reducción en B1 y ejecución completa de ETB (D12.1, D12.2).
   - **Tetramorfo (#212):** Objetivo en juego que silencia caja de texto de copias en juego hasta Fase Final (D13.1, D13.2, D13.3).

3. **Desbloqueo del Subsistema de Respuesta Mínimo (Paso 3, D14.4):**
   - Implementar flags `inmune_anulacion` e `inmune_cancelacion` en cartas y habilidades para resolver de forma estática las cartas protegidas (#028, #042, #061, #083, #101, #135, #162, #221).
   - Implementar ventana de respuesta mínima en Paso D de Jugar Carta para aceptar cartas de anulación de Talismán/Aliado.
