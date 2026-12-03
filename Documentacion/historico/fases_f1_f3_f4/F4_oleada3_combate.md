# F4 oleada 3 / D.COMBATE: eventos de combate y cancelar el ataque (2026-11-02)

Pieza `D.COMBATE` de la oleada 3. Estado: **infraestructura de eventos hecha**;
quedan los efectos que eligen/ fuerzan bloqueadores y las cartas que dependen de
piezas ajenas. Orden y contrato en `F4_oleada3_estado.md` §4.

## 1. Alcance hecho

- **`bloqueo`** en `EVENTOS_CONOCIDOS`: se dispara al declarar el bloqueo (C2),
  por el coordinador APNAP común (`Game.disparar_evento_lote`), con la misma
  forma que `ataque`: declaración de opcionales, orden y un Paso D por
  disparada.
- **`dano_combate`** en `EVENTOS_CONOCIDOS`: se dispara en C4.d solo para los
  atacantes cuya aportación al Castillo fue **> 0**. Un daño suprimido del todo
  (#149/#297/#218) no dispara (CP-091/EDE-003).
- **Armas como observadoras**: `Game._con_armas` añade las Armas del portador a
  los lotes de `ataque`, `bloqueo` y `dano_combate`, para «cuando el portador
  ataque/bloquee/haga daño» (#108, #256).
- **`cancelar_ataque`**: nuevo verbo. Saca al Aliado de `atacantes`, deshace sus
  bloqueos y lo devuelve a la Línea de Defensa. No revierte lo ya disparado por
  «cuando ataca». Respeta la restricción `cancelar_ataque` (#162).
- Los dos eventos nuevos entran en `EVENTOS_CON_LIMITE` (DAR 7.5: una vez por
  turno por copia, salvo `una_vez_por_turno: false`).

## 2. Cartas conectadas

| Carta | Estado | Qué se conectó |
|---|---|---|
| #108 Lanza del Juramento | parcial | Portador: Furia y +4 Fuerza; «cuando el portador haga daño de combate, juega una carta de coste 2 o menos de tu mano o Cementerio sin pagar su coste». Falta el ETB (Oro no agrupable + carta sin habilidades). |
| #118 Furfur | parcial | «Si hace daño de combate, Barájalo, Roba una carta y Descarta una carta». ETB completo pero con la duda de «un Cementerio» (usa `a: ambos`). |
| #217 Flor de Lis | parcial | ETB ya existente + activada: Descartar un Oro para cancelar el ataque de hasta dos Aliados oponentes de coste 2 o menos. |
| #241 Ardor Celestial | **completa** | «Elige hasta dos efectos» (`elige: {min:1,max:2}`): cancela todos los ataques oponentes, destierra una carta de coste 2 o menos, o Baraja y/o Destierra hasta cuatro cartas de los Cementerios y Roba una. |
| #256/#294 Cañón Helios | parcial | ETB (Roba dos), portador +2 Fuerza y Furia, y «cuando el portador ataque, puedes elegir un Aliado oponente para que lo bloquee» (`elegir_bloqueador`, bloqueo forzado que la declaración conserva). Falta la activada de Desterrarlo para Anular/prevenir. |
| #274 Jugando con el Demonio | parcial | Por el turno, tus Aliados ganan Imbloqueable, +1 Fuerza y `no_cancelar_ataque` (estado temporal leído por `cancelar_ataque`), con `todas` en los tres verbos. Falta la vía alternativa de coste. |
| #162 Antipas | parcial | Restricción «su ataque no puede ser cancelado». Faltan «no puede ser Anulado», Fuerza por tipos en Destierro y la condición de cinco tipos. |

## 3. Pendiente

- **#241 Ardor Celestial**: hecha (`elige: {min:1,max:2}` con tres modos).
- **#032/#052/#053/#082/#148/#177/#299**: dependen de búsquedas compuestas,
  mostrar con dos filtros, destierro por tipos, o de D.FILTRO/D.CANT.
- **#274**: falta la vía alternativa (pagar un Oro y desterrarla para no ser
  afectado por efectos oponentes este turno).
- **#256/#294**: falta la activada de Desterrarlo para Anular/prevenir.
- Orden exacto entre las disparadas de salida de C4.c y las de `dano_combate`
  (AMB-019): hoy se despachan en dos lotes APNAP consecutivos, primero las
  salidas y después el daño. ECL-016 Q1 pide un solo bloque; se deja declarado.

## 4. Pruebas

`tests/test_combate_eventos.py` (11): disparo de `bloqueo`, `dano_combate` solo
con daño real, daño suprimido sin disparo, #217 cancelando dos ataques y
devolviéndolos a Defensa, #162 protegido, #118 (barajar/robar/descartar), #108
(portador +4/Furia y jugar gratis al hacer daño), #256 (portador +2/Furia y
bloqueador forzado) y #274 (+1/Furia/Imbloqueable y ataque no cancelable).

Verificación dirigida: `test_paso_d` 73/73 (huellas sin regenerar), `test_dano`
52, `test_batalla` 47, `test_historial_turno` 40, `test_ecl028` 63,
`test_auditor` 80, `test_programas` 1754, criterios 68/68, reimpresiones OK.
Catálogo: **200 con entrada / 109 completas**.

## 5. Dudas registradas

- **AMB-018**: el atacante cancelado vuelve a la Línea de Defensa (default
  conservador; el DAR no describe la zona de un ataque cancelado).
- **AMB-019**: orden entre salidas de C4.c y disparadas de daño de combate.
