# F4 oleada 3 / D.CONTROL: ganar el control (2026-11-03)

Pieza `D.CONTROL` de la oleada 3. Estado: **verbo `ganar_control` y #224 Abu
Simbel hechos**; quedan las cartas con duración, intercambio y diferidos.

## 1. Contrato (E.CONTROL, ECL-010)

`efectos.ganar_control`:

| Parámetro | Valores | Nota |
|---|---|---|
| `carta` | UID o `{ref: clave}` | Carta EN JUEGO |
| `nuevo` | jugador | Por defecto, el controlador del efecto |
| `todas` | bool | Alcanza a todas las de `de` |
| `de` | `propio` / `rival` / `cualquiera` | Solo con `todas` |
| `a` | `jugador` / `dueno` | `dueno` = devolver a su dueño (#224) |
| `duracion` | `permanente` (o `None`) | «Por el turno» se rechaza: no implementado |

`Game._ganar_control` aplica el movimiento:

- **Zona equivalente** (Defensa→Defensa, Apoyo→Apoyo, Reserva→Reserva, Oro
  Pagado→Oro Pagado). Un Aliado en la **Línea de Ataque** va a la Defensa del
  nuevo controlador y sale del combate (atacantes y bloqueos).
- **Armas**: siguen al portador; el dueño no cambia. Si el portador cambia de
  zona, el Arma también.
- **Copia nueva**: se renueva `identidad_copia` y se vacían
  `habilidades_usadas` (ECL-010 §3: puede reusar «una vez por turno»).
- **Prohibiciones antes de mutar**: `prohibe_ganar_control` consulta
  `cambiar_control` sobre la carta (#187, #238) y `ganar_control` sobre el
  jugador que gana (Abu Simbel). Recuperar una carta propia siempre se permite.

## 2. #224 Abu Simbel (completa)

- ETB: `ganar_control {todas: true, de: cualquiera, a: dueno}`.
- Restricción `perder_habilidad` sobre tus Aliados (`perder_habilidad` la
  consulta y registra `perder_habilidad_denegada`).
- Restricción `ganar_control` de jugador (`alcance: ambos`): no se puede ganar
  el control de cartas ajenas mientras Abu Simbel esté en juego (incluye
  Reserva y Oro Pagado, que son zonas en juego).

## 2 bis. #209 Hervidero de Sangre (completa)

- «Única» (dato de la base) y ETB opcional condicionado a
  `fuente_entro_desde: [mano]`.
- Objetivo del Paso A: un Oro oponente en Reserva u Oro Pagado.
- `intercambiar_control`: valida las dos mitades (prohibiciones y Arma/portador)
  antes de mover; si una falla no cambia nada (atómico).

## 2 ter. #137 Corromper (completa)

- Dos objetivos obligatorios del Paso A: un Aliado propio y uno rival.
- Condición `fuerza_comparada` (nueva condición de programa, con refs):
  «si tu Aliado tiene más Fuerza».
- Rama sí: `convertir` a `mismo_tipo` con `sin_habilidad: true` y
  `habilidad: {keywords: ["furia"]}` (la caja de texto pasa a ser Furia) y
  `ganar_control` con `duracion: "turno"`.
- Rama no: `modificar_fuerza` del Aliado propio con
  `n: {tipo: "fuerza_carta", carta: {ref: "rival"}}`.
- El control temporal vuelve en el paso c (`_devolver_controles_temporales`);
  si la copia salió del juego o cambió de control, no se toca.

## 2 quater. #011/#049 Leviathan (completa)

- Restricción propia `ser_barajado` («No puede ser Barajado»), consultada por
  el verbo `barajar` y por `_barajar_una`.
- Restricción de jugador `recibir_dano_combate` («No puedes recibir daño de
  combate»), consultada por `Game.dano_recibido` solo con `via="combate"`.
- Activada: coste destruir un Oro propio; gana el control de un Oro oponente
  (`ganar_control`) y en **tu Fase Final** lo baraja con `retardar`
  (`evento: fase_final`, `cuando: este_turno`, objetivo = el Oro robado).

## 2 quinquies. #002/#030 Gabriel (completa)

- Activada: gana el control de una carta en juego que no sea Oro y programa un
  `retardar` (`comienzo_turno`, `proximo_propio`) sobre **esa misma carta**:
  pierde su habilidad y se baraja.
- `retardar` admite `carta` (UID/ref): el programa diferido usa esa carta como
  `fuente` y solo se ejecuta si sigue siendo la misma copia en juego
  (`verificar_identidad`); si salió o reentró, se registra `retardado_vencido`.
- **Hecha** la segunda activada: opciones Barajar/robar (una vez por turno
  compartido) y respuesta Anular pagando un Oro (`grupo_limite`).

## 2 sexies. #010/#055 Belcebú (completa)

- Exhumar (palabra clave impresa).
- Activada: coste `desterrar_castillo {n: 3, de: cualquiera}` — las tres
  cartas del fondo de un Castillo; si varios Castillos son válidos, el pago
  exige selección explícita (invariante de costes). Efecto: `ganar_control` de
  hasta una carta de coste 3 o menos y `retardar` en tu Fase Final para ponerla
  en el fondo del Castillo de su dueño y Robar una.
- Continua `modificadores_coste`: tus Aliados en juego cuestan un Oro más.

## 2 septies. Arma sola (ECL-010)

- `ganar_control` de un Arma sola exige `portador` (UID de un Aliado en juego
  controlado por quien gana). Sin portador, esa parte resuelve **0 %**: se
  registra `control_sin_portador` y no cambia nada.
- El Arma se mueve a la zona del portador y queda anexada; se desanexa del
  portador anterior.
- `intercambiar_control` sigue rechazando intercambiar un portador con su Arma.

## 2 octies. #187 Hacha Danesa y #298 Paladín de la luz (completas)

- **#187**: portador +2 Fuerza; activada de Vigilia que Baraja un Aliado
  oponente de coste 2 o menos y Roba; «No puede perder su habilidad»
  (`prohibe: perder_habilidad`, `objetivo: propia`) y «Tus Aliados no pueden
  cambiar de controlador» (`cambiar_control`, `alcance: controlador`).
- **#298**: activada que Baraja un Arma que controla como coste
  (`solo_en_juego`), reparte hasta dos cartas de los Cementerios entre Barajar y
  Desterrar, y busca un Aliado de su Castillo a la mano. Restricciones de cambio
  de control si controla Armas (condición `controlas_al_menos`) o si jugó Armas
  el turno anterior (condición `historial`).

## 3. Pendiente

- **Duración «por el turno»** (#137 Corromper): **hecho**; el control vuelve en
  el paso c.
- **Intercambio atómico** (#209 Hervidero): **hecho**; valida las dos mitades
  antes de mover y falla entero si una está prohibida.
- **Diferidos** (#002/#030 Gabriel, #010/#055 Belcebú, #011/#049 Leviathan):
  «al comienzo de tu próximo turno» / «en la Fase Final» pierde habilidad y se
  baraja; requiere registrar la copia posterior al movimiento.
- **#298 Paladín de la luz** y **#224** ya usan la restricción de cambio de
  control; #298 además necesita su activada.
- **#010/#055 Belcebu**: **hecho**; coste `desterrar_castillo`
  (fondo de un Castillo), control, diferido de la Fase Final y
  continua de coste.
  `modificadores_coste`, pendiente de conectar).
- **Arma sola**: ECL-010 exige un portador válido del nuevo controlador; hoy
  el verbo cambia el controlador pero no valida/elige portador. Ninguna carta
  conectada lo usa todavía.

## 4. Pruebas

`tests/test_control_ganar.py` (11): cambio de controlador con dueño y zona,
salida de combate, Armas que siguen, reinicio de usos, ETB de Abu Simbel,
prohibición de ganar cartas ajenas, recuperación de carta propia y la
restricción de perder habilidad (con y sin proteger al rival).

`test_cartas_A5.py` actualizado (#224 completa) y `test_programas` la incluye
en `CARTAS_COMPLETAS`. `test_paso_d` 73/73 sin regenerar huellas.
