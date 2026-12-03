# CP-091 — El «daño» del historial incluye el Botar por efecto y «Barajaste» cuenta «Barájalo» y «Baraja el resto», F4 D.HIST / ECL-028 H7 y H3

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-028](../especialista_claude/ECL-028_hist_y_ecl027.md), H7 (alta en el cambio principal, baja en el subcaso del Castillo propio) y H3 (media-alta; media en «Baraja el resto»)). H7(a), el Botar que un efecto hace al Castillo de su propio controlador, lo decidió el usuario el 2026-11-01 según la recomendación; el resto lo adoptó el director por delegación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-028»). Interpretación de IA; no ruling oficial.

## Escenario

- **H7.** Abraham #089: «si no hiciste daño en tu turno anterior». Los Señalados #129: «si hizo daño al Castillo oponente». Hasta ahora solo contaba el daño de combate. ¿Cuenta el Botar que ordena un efecto?
- **H3.** Cuatro Esposas #161: «si no Barajaste cartas este turno». ¿Cuentan el «Barájalo» de un Talismán que se resuelve (#041) y el «Baraja el resto» tras Mirar o Mostrar?

## DAR literal citado

- `08_glosario.md:188-198`: «daño» sin especificar abarca el Daño Directo (que siempre lleva la palabra «Botar») y el de combate. `08:51-52`: Botar por efecto es hacer daño al Castillo del jugador afectado. `08:193-196`: el daño enviado al Destierro sigue siendo daño.
- `08:37-42`: Barajar tiene dos sentidos; con complemento («cartas») es Barajar cartas a un Castillo. `08:45-49`: «Baraja el resto» es Barajar cartas; con resto 0, Barajar 0 cartas.
- `07_habilidades.md:4-8`: el DAR separa coste y efecto.

## Decisión adoptada (criterio aportado por el Especialista, no literal del DAR)

1. **Daño.** Cada Botar de un efecto que mueve al menos una carta del Castillo de otro jugador es daño hecho por quien controla el efecto, con la carta que lo origina como fuente y la cantidad realmente botada (incluida la carta que activa un Escudo de Daño; también si se envía al Destierro). Un Botar de 0 cartas, o prevenido del todo, no es daño.
2. **Castillo propio (usuario, H7(a)).** El Botar que un efecto hace al Castillo de su controlador no cuenta (Satanás «cada jugador Bota», Daga del Bandido): de un «cada jugador Bota» solo cuenta la parte que cae en el Castillo ajeno.
3. **Costes.** El Botar pagado como coste no es daño (se paga sobre el Castillo propio y no es un efecto).
4. **Combate.** Se mantiene el registro por Aliado (su aportación). #089 lee el historial de su controlador; #129 solo los registros de su propia copia (`fuente: true`).
5. **Barajaste.** Cuenta además (a) el «Barájalo» de un Talismán cuando se resuelve (o se resuelve por aborto reglamentario), por su controlador; un Talismán anulado, con error técnico o enviado a otra zona no cuenta; y (b) las cartas del «resto» de Mirar o Mostrar con `barajar_resto` que vuelven al Castillo, por quien ejecuta la instrucción; sin resto no cuenta. Revolver el Castillo tras buscar o mostrar sigue sin contar.

## Contrato técnico

`efectos.botar` registra `dano_hecho` (actor = `jugador` del efecto, `inst` = `fuente` si es una carta, `cantidad` = `len(st.ultimas_botadas)`) solo cuando el Castillo dañado no es el del actor. `Game._anotar_movimiento_en_registros` añade las razones `talisman_resuelto` y `talisman_resuelto_abortado` a las de `barajo`. `GameState.resolver_reparto_mirado_castillo` y `efectos._cerrar_mostrar` registran `barajo` con la cantidad del resto cuando hay resto. Tras cada aplicación se emite `CRITERIO_CP091` (`zones.py`) con `registrar_criterio_provisional_aplicado(..., destinatarios=(), solo_auditoria=True)`: una vez por aplicación efectiva Y solo si alguna carta de la partida lee ese evento del historial (`GameState.historial_leido`: así el criterio solo avisa cuando puede cambiar un resultado y no altera los registros de las demás partidas) (el aviso se anota al registrar el hecho, que es el cambio de estado; la lectura posterior del historial es una consulta pura y no avisa).

## Emisor y audiencia

Solo auditoría interna; sin audiencia. Nunca desde consultas (`acciones_legales`, condiciones y cantidades del historial son puras).

## Pruebas

`tests/test_ecl028.py` (`H7DanoPorBotar`, `H7Cartas`, `H3Barajaste`): registro por actor, fuente y cantidad; Castillo propio y coste no cuentan; `cada_jugador`; Destierro; #089 y #129 de punta a punta; «Barájalo», resto de Mirar y de Mostrar (con y sin resto); aviso de solo auditoría. Registro: [F4_ecl028](../../jugabilidad/F4_ecl028.md).

## Dudas abiertas

- Si el Especialista o el usuario dictaminan que el Botar de efectos no es «daño» para el historial, basta no registrar `dano_hecho` en `efectos.botar`.
- La atribución del daño de combate por Aliado («aportación > 0 cuando el Castillo recibió alguna carta») sigue siendo una aproximación hasta que exista la asignación de la reducción por Aliado (H7 (b)2 del dictamen).
- El actor de «Barajaste» es el controlador del marco en curso (o quien ejecuta Mirar/Mostrar); si aparece una delegación («tu oponente Baraja…») habrá que derivarlo del ejecutor (CP-013).
