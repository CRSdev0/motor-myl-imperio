# Plan de pruebas exhaustivas de nucleo: lotes 131, 134 y 135

> **Estado:** en ejecucion (fase 1 funcional: 47 pruebas verdes; estrés y
> determinismo pendientes).
> **Fecha:** 2026-11-25.
> **Alcance:** los tres cambios de nucleo de mayor peso y riesgo del cierre de
> Dracula: #1186/#1196 (lote 131), #1194 (lote 134) y #1078 (lote 135).
> **Relacion:** complementa `ESTRATEGIA_PRUEBAS.md` (niveles L0-L4) y las
> suites de carta `test_lote_dracula_131.py`, `134.py` y `135.py`. No las
> sustituye.
> **Fuente de verdad del estado:** `TRASPASO_ARQUITECTO.md`.

---

## 1. Objetivo

Cubrir los **contratos de primitiva** que introdujeron los tres lotes mas
pesados, alli donde una prueba por clausula no llega:

- invariantes que deben cumplirse en cualquier secuencia de acciones;
- interacciones entre primitivas nuevas y mecanismos preexistentes;
- comportamiento bajo secuencias largas, elecciones suspendidas y reentrada;
- determinismo con semillas fijas.

No se busca aumentar el numero de pruebas por clausula, sino **probar el
nucleo que esas clausulas usan**.

### 1.1. Por que estos tres

| Lote | Cartas | Churn de nucleo | Riesgo principal |
|---|---|---:|---|
| 131 | #1186 Psicofonia, #1196 El Caleuche | +424/-33 | ventana de respuesta, Anular, entrada en juego |
| 134 | #1194 Bathory | +391/-2 | evento posterior, last known information, historial de bloqueos |
| 135 | #1078 Llamada Sombria | +398/-8 | captura en cierre de marco, replay, reentrada |

---

## 2. Linea base medida

Antes de implementar se usan estas referencias del arbol actual:

| Metrica | Valor |
|---|---:|
| Manifiesto Dracula | 240/240 completas, 0 parciales, 0 pendientes |
| Clausulas | 513 |
| Pruebas de carta | 1707 |
| `test_lote_dracula_131.py` | 18 pruebas |
| `test_lote_dracula_134.py` | 20 pruebas |
| `test_lote_dracula_135.py` | 17 pruebas |
| `test_paso_d` | 73 pruebas |
| L3 (`--perfil lote --jobs 6`) | 456/456, pared ~344-372 s |
| L4 (`--perfil completo --jobs 10`) | 457/457, pared ~1425-1506 s |
| `regresion` en L4 | ~1150-1230 s |
| `fuzz` en L4 | ~116-136 s |
| `determinismo_hashseed` en L4 | ~135-145 s |

Las estimaciones de tiempo de este plan se apoyan en esas mediciones y se
actualizaran al ejecutar.

---

## 3. Principios y protocolo

### 3.1. Reglas que no se negocian

- Nada de `skip`, tests retirados ni semillas excluidas.
- Un fallo aleatorio se convierte en test dirigido en `tests/regresiones/`.
- Las consultas puras no alteran estado, log ni RNG.
- Los tests nuevos se registran en `tests/run_all.py`.
- Toda ambiguedad se documenta como AMB; toda invariante rota se corrige en el
  punto mas estrecho del nucleo.

### 3.2. Clasificacion del hallazgo

| Tipo | Senal | Accion |
|---|---|---|
| Bug de nucleo | Se rompe una invariante (doble disparo, marco abierto, Oro negativo, replay recursivo) | Test de regresion + correccion + L3/L4 |
| Ambiguedad | Dos lecturas validas del texto, sin violar invariantes | Consulta al especialista + decision conservadora + AMB |
| Test incorrecto | La expectativa contradice el texto impreso o un AMB vigente | Corregir el test y documentar la evidencia |

### 3.3. Congelar antes de decidir

1. Guardar semilla, secuencia de acciones, estado inicial y log
   (`g.st.log.events`).
2. Reducir a la reproduccion minima.
3. Escribir primero el test que falla.
4. Solo despues tocar el motor.

### 3.4. Ambiguedades

- Separar texto literal del DAR, glosario, precedentes (AMB), criterio del
  especialista y criterio del usuario.
- Orden de prevalencia: texto/reglas > AMB vigente > especialista > lectura
  mas probable y conservadora.
- Registrar en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` con el
  siguiente numero libre (a partir de **AMB-337**), indicando carta, texto,
  decision, alcance, ficheros y pruebas.
- Si la ambiguedad impide una clausula fiel: `completo_carta: false` y
  `pendiente` preciso. No se fuerza la completitud.
- Solo se escala al usuario si cambia el alcance del producto o contradice una
  instruccion explicita.

### 3.5. Verificacion

| Nivel | Cuando | Comando |
|---|---|---|
| Dirigido | Durante el desarrollo | `python -m unittest tests.test_nucleo_...` |
| L3 | Al cerrar el conjunto de pruebas | `python tests/run_all.py --perfil lote --jobs 6` |
| L4 | Obligatoria si se toca `myl/engine/*` | `python tests/run_all.py --perfil completo --jobs 10` |

Si L4 falla por timeout bajo carga, se repite en ventana limpia y se registran
ambos resultados. Un timeout no es un fallo funcional.

---

## 4. Arquitectura de las suites

### 4.1. Ficheros

| Fichero | Tipo | Pruebas | Partidas | Tiempo objetivo |
|---|---|---:|---:|---:|
| `tests/test_nucleo_131_respuestas_anular.py` | funcional | 32 | 0 | 1-2 s |
| `tests/test_nucleo_131_estres.py` | estres | 4 bloques | 150 | 2-4 s |
| `tests/test_nucleo_134_afectado.py` | funcional | 35 | 0 | 1-2 s |
| `tests/test_nucleo_134_estres.py` | estres | 4 bloques | 150 | 2-4 s |
| `tests/test_nucleo_135_replay.py` | funcional | 31 | 0 | 1-2 s |
| `tests/test_nucleo_135_estres.py` | estres | 4 bloques | 150 | 2-4 s |
| `tests/test_nucleo_pesados_determinismo.py` | determinismo | 6 | 20 | 15-25 s |
| `tests/test_nucleo_130_dano_aliado.py` | regresion | 1 | 0 | <1 s |
| **Total implementado** | | **117 pruebas (95 funcionales + 12 bloques + 6 determinismo)** | **450 escenarios** | **~11 s** |

### 4.2. Helpers compartidos

Crear `tests/plantilla_nucleo.py` con:

- `partida_nucleo(seed, cartas, ...)`: partida Dracula con zonas limpias,
  turno y fase fijos, y solo las cartas indicadas.
- `colocar(g, jugador, numero, zona)`, `en_mano`, `en_cementerio`,
  `en_castillo`, `en_linea`.
- `oro_de_prueba(g, jugador, n)`.
- `acciones(g)`: acciones legales actuales.
- `ejecutar(g, accion)`: aplica una accion y devuelve el resultado.
- `assert_invariantes(g)`: comprobador comun.
- `hash_estado(g)`: huella canonica para determinismo.
- `eventos(g, tipo)` y `ultimo(g, tipo)`.
- `sembrar_historial(g, jugador, ...)`.

### 4.3. Invariantes comunes

`assert_invariantes(g)` comprueba, tras cada accion relevante:

1. No queda ningun marco en `g.en_curso`.
2. Ninguna carta conserva `jugandose=True` al terminar la accion.
3. El Oro de cada jugador es `>= 0`.
4. Cada carta esta exactamente en una zona; no hay duplicados de UID.
5. No hay elecciones pendientes huerfanas ni con `jugador_programa` invalido.
6. La partida no sigue "viva" con un ganador ya fijado.
7. El log no contiene dos eventos incompatibles para la misma jugada
   (resuelta y anulada, por ejemplo).
8. Las consultas puras repetidas devuelven lo mismo y no cambian el estado.

Los invariantes propios de cada lote se anaden en su fichero.

---

## 5. Matriz de pruebas: lote 131

### 5.1. Respuesta y pago extra de #1186

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N131-R01 | Pagar el Oro extra | `respuestas_legales == []` para ambos jugadores | 1, 5 |
| N131-R02 | No pagar el extra | La ventana ofrece las respuestas legales | 1 |
| N131-R03 | `solo_si_hay_respuesta` + extra pagado | La ventana no se abre | 1 |
| N131-R04 | Extra no pagable | No se ofrece; se juega sin proteccion | 3 |
| N131-R05 | Declinar el extra | No se cobra Oro ni queda estado residual | 3, 7 |
| N131-R06 | Extra + reduccion B1 | Se respeta el suelo de la reduccion | 3 |
| N131-R07 | Extra + coste del modo (Psicofonia) | Se cobra una sola vez cada componente | 3 |
| N131-R08 | Extra y filtros «de coste X» | `coste_b1` no incluye el extra | 7 |
| N131-R09 | Extra y carta que abre eleccion de modo | La eleccion sobrevive al pago | 5 |
| N131-R10 | Dos copias de Psicofonia | Cada jugada decide su extra por separado | 1, 3 |

### 5.2. Anular, inmunidad y «sin efecto» de #1196

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N131-R11 | Anular normal contra inmune | Sigue bloqueado por inmunidad | 7 |
| N131-R12 | Caleuche contra inmune | `ignora_inmunidad` permite el reemplazo | 7 |
| N131-R13 | Caleuche contra jugada normal | No es una respuesta aplicable | 7 |
| N131-R14 | Caleuche contra jugada sin pagar coste | Si es aplicable | 7 |
| N131-R15 | `sin_efecto` sobre Talisman | No ejecuta el programa ni dispara «Si es Anulado» | 7 |
| N131-R16 | `sin_efecto` y destino normal | La carta va a su destino final (Cementerio/Destierro/exhumacion) | 4, 7 |
| N131-R17 | `sin_efecto` sobre Talisman con modos | Ningun modo se resuelve | 5, 7 |
| N131-R18 | Doble Caleuche | La segunda respuesta no vuelve a anular la misma jugada | 7 |
| N131-R19 | Anular tras Caleuche | La jugada ya no es anulable/respuesta | 7 |
| N131-R20 | Caleuche contra jugada de Psicofonia con extra | No puede responder | 1 |

### 5.3. Entrada en juego de permanentes anulados

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N131-R21 | Aliado a `{a:juego}` | Entra en Linea de Defensa sin ETB ni habilidad | 2, 4 |
| N131-R22 | Totem a `{a:juego}` | Entra en Linea de Apoyo sin habilidad | 2, 4 |
| N131-R23 | Arma con portador | Entra en la zona del portador y queda anexada | 2, 4 |
| N131-R24 | Arma sin portador legal | Cae a la cadena normal de destino | 4 |
| N131-R25 | `controlador: "dueno"` | Queda bajo quien la jugo | 4 |
| N131-R26 | Sin `controlador` | Queda bajo el anulador (precedente #166) | 4 |

### 5.4. Pureza e interacciones

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N131-R27 | Consultar respuestas dos veces | Mismo resultado, sin log ni RNG | 8 |
| N131-R28 | `acciones_legales` con marco `sin_respuesta` | No incluye respuestas | 1 |
| N131-R29 | Cancelar una habilidad de un marco con extra | No reabre respuestas | 1 |
| N131-R30 | Anular una jugada que ya resolvio | No hay doble cierre | 1, 7 |
| N131-R31 | Carta con inmunidad impresa y Caleuche | La inmunidad no se borra del estado | 4, 7 |
| N131-R32 | Estado tras una respuesta fallida | Sin cobros ni movimientos | 3, 4 |

### 5.5. Estres 131

`N131-E01` 50 partidas sembradas con Psicofonia, Caleuche, Anular y Cancelar;
invariantes comunes tras cada accion.
`N131-E02` 50 partidas con `solo_si_hay_respuesta` y respuestas agotadas.
`N131-E03` 50 partidas con Oro limitado (0-2) y extras/modos impagables.
`N131-E04` Repeticion de una partida fallida: misma semilla, mismas acciones,
mismo resultado.

---

## 6. Matriz de pruebas: lote 134

### 6.1. Evento posterior `afectado`

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N134-A01 | Efecto multi-verbo sobre Bathory | Un solo disparo | 7 |
| N134-A02 | Efecto propio sobre Bathory | No dispara | 7 |
| N134-A03 | Efecto sobre otra carta | No dispara | 7 |
| N134-A04 | Bathory no estaba en juego | No dispara | 2 |
| N134-A05 | Efecto prevenido por completo | No dispara | 7 |
| N134-A06 | Efecto parcialmente prevenido | Decide la lectura documentada (AMB-330) | 7 |
| N134-A07 | Efecto que destruye a Bathory | Dispara con el controlador previo | 2, 7 |
| N134-A08 | Efecto que la destierra | Dispara con last known information | 2, 7 |
| N134-A09 | Efecto que la baraja | Dispara con last known information | 2, 7 |
| N134-A10 | Efecto global que alcanza a dos Bathory | Una vez por copia | 7 |

### 6.2. Verbos y elecciones

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N134-A11 | `destruir` con objetivo en Paso A | Dispara una vez | 7 |
| N134-A12 | `destruir` que elige objetos al resolver | Dispara una vez | 7 |
| N134-A13 | `desterrar` con eleccion | Dispara una vez | 7 |
| N134-A14 | `barajar` con eleccion | Dispara una vez | 7 |
| N134-A15 | `convertir` | Dispara una vez | 7 |
| N134-A16 | `perder_habilidad` | Dispara una vez | 7 |
| N134-A17 | `subir` con `ResultadoSubir` | Dispara una vez | 7 |
| N134-A18 | `conceder_keyword` | Dispara una vez | 7 |

### 6.3. Historial de bloqueos

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N134-A19 | Bloqueo nuevo | Se anota la pareja (bloqueador, atacante) | 4 |
| N134-A20 | Bloqueo forzado previo | No duplica la pareja | 4 |
| N134-A21 | Cierre del combate | El historial sobrevive | 4 |
| N134-A22 | Turno siguiente | «Este o el anterior» sigue viendo la pareja | 4 |
| N134-A23 | Dos turnos despues | Ya no es objetivo | 4 |
| N134-A24 | Bloqueador que salio del juego | Se omite, sin azar | 4, 7 |
| N134-A25 | Varios bloqueadores | Eleccion; uno solo automatico | 4 |
| N134-A26 | `desterrar_bloqueador` con Indestructible | Respeta la ruta comun | 7 |
| N134-A27 | Registro en el historial del atacante | No en el del bloqueador | 4 |
| N134-A28 | Bathory no ataco | No dispara por bloqueo | 7 |
| N134-A29 | Bathory ataco este turno | Si dispara | 7 |
| N134-A30 | Bathory ataco el anterior | Si dispara | 7 |

### 6.4. Estres 134

`N134-E01` 50 combates sembrados con bloqueos; historial consistente.
`N134-E02` 50 partidas con efectos multi-verbo sobre Bathory; un disparo por
efecto.
`N134-E03` 50 partidas con efectos prevenidos/inmunes; sin disparos.
`N134-E04` Repeticion determinista de una partida de combate.

---

## 7. Matriz de pruebas: lote 135

### 7.1. Captura

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N135-C01 | Habilidad de Arma coste 1 resuelta | Captura el efecto | 7 |
| N135-C02 | Habilidad cancelada | No captura | 7 |
| N135-C03 | Habilidad anulada | No captura | 7 |
| N135-C04 | Arma de coste 2 | No captura | 7 |
| N135-C05 | Carta no Arma | No captura | 7 |
| N135-C06 | Arma convertida | No captura | 7 |
| N135-C07 | Sin Llamada en ningun Cementerio | No captura | 7 |
| N135-C08 | Habilidad disparada | Captura igual que una activada | 7 |

### 7.2. Replay

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N135-C09 | Pagar 1 Oro y desterrar Llamada | Repite el efecto | 3, 7 |
| N135-C10 | Sin Oro | No se ofrece | 3 |
| N135-C11 | Sin Llamada en el Cementerio | No se ofrece | 7 |
| N135-C12 | Declinar | No paga ni mueve | 3, 4 |
| N135-C13 | Controlador original | Resuelve bajo el controlador de la habilidad | 7 |
| N135-C14 | Misma fuente disponible | La usa | 7 |
| N135-C15 | Fuente fuera del juego | Repite sin fuente | 7 |
| N135-C16 | Objetivo ya movido | Se omite, sin re-eleccion ni azar | 7 |
| N135-C17 | Decision interna no declarada | Se vuelve a pedir | 5 |
| N135-C18 | Efecto dependiente del coste/declaracion | No se ofrece | 7 |

### 7.3. Anti-reentrada y copias

| ID | Escenario | Esperado | Invariante |
|---|---|---|---|
| N135-C19 | Replay de un replay | Prohibido; no se vuelve a capturar | 7 |
| N135-C20 | Dos Llamadas | Cada una paga y solo una repeticion por uso | 3, 4 |
| N135-C21 | Dos Armas de coste 1 resueltas | Se captura la ultima resuelta | 7 |
| N135-C22 | Habilidad con eleccion pendiente | La captura espera al cierre real | 5 |
| N135-C23 | `_cerrar_marco` idempotente | No captura dos veces el mismo marco | 7 |
| N135-C24 | Programa guardado | No se muta entre repeticiones | 4 |
| N135-C25 | Log de captura | Una entrada por marco | 7 |
| N135-C26 | Replay con partida decidida | No se ofrece | 1, 7 |
| N135-C27 | Replay con `_replay_arma1_en_curso` | Bloqueado sin efectos | 1 |
| N135-C28 | Estado tras replay fallido | Sin cobros ni movimientos | 3, 4 |

### 7.4. Estres 135

`N135-E01` 50 secuencias de activaciones/disparos de Armas coste 1.
`N135-E02` 50 secuencias con Llamada en ambos Cementerios.
`N135-E03` 50 secuencias con objetivos que salen antes del replay.
`N135-E04` Repeticion determinista y tope de pasos por partida.

---

## 8. Determinismo

`tests/test_nucleo_pesados_determinismo.py`:

- 20 semillas fijas (`920001`-`920020`) con secuencias guionizadas que usan
  las tres primitivas.
- Ejecutar cada semilla dos veces en el mismo proceso y comparar:
  - `hash_estado(g)`,
  - secuencia de tipos de evento del log,
  - Oro, tamanos de zonas y ganador.
- Ejecutar una muestra en subproceso con `PYTHONHASHSEED` distinto y comparar.
- Cualquier divergencia se registra como regresion con semilla y guion.

---

## 9. Integracion

1. Registrar las suites en `tests/run_all.py` con nombres:
   `nucleo_131`, `nucleo_131_estres`, `nucleo_134`, `nucleo_134_estres`,
   `nucleo_135`, `nucleo_135_estres`, `nucleo_pesados_determinismo`.
2. Peso sugerido: 180 s por suite; las de estres no se anaden a L4 o se
   ejecutan en version reducida (20 partidas) para no inflar la pared.
3. Regenerar el manifiesto:
   `python tools/manifiesto_cobertura_dracula.py`.
4. Si aparece un fallo real: test dirigido en `tests/regresiones/` con nombre
   `test_regresion_<slug>.py`, referencia en el informe del lote.
5. Actualizar `Documentacion/TRASPASO_ARQUITECTO.md` con los tiempos reales.
6. Si se decide una ambiguedad: AMB nuevo y entrada en
   `DRACULA_DECISIONES.md`.

---

## 10. Ejecucion y tiempos

### 10.1. Comandos

```powershell
# Suites nuevas
python -m unittest tests.test_nucleo_131_respuestas_anular tests.test_nucleo_131_estres ^
  tests.test_nucleo_134_afectado tests.test_nucleo_134_estres ^
  tests.test_nucleo_135_replay tests.test_nucleo_135_estres ^
  tests.test_nucleo_pesados_determinismo

# Regresion
python tests/run_all.py --perfil lote --jobs 6
python tests/run_all.py --perfil completo --jobs 10
```

### 10.2. Estimacion

| Fase | Estimacion |
|---|---:|
| Helpers + 96 pruebas funcionales | 75-100 min |
| 12 bloques de estres (450 partidas) | 30-45 min |
| Depuracion y ajuste de semillas | 20-30 min |
| Ejecucion dirigida | 2-3 min |
| L3 con las suites (peso completo) | 8-9 min |
| L4 con version reducida de estres | 26-28 min |
| **Total sin fallos** | **~2,5-3,5 h de reloj** |
| Fallo real de nucleo | +1-2 h y repetir L3/L4 |

Supuestos: maquina con la capacidad de las mediciones base, sin carga externa
sostenida; L4 con `--jobs 10`.

---

## 11. Criterios de aceptacion

Se considera terminado cuando:

1. Las 96 pruebas funcionales y los 12 bloques pasan en aislamiento.
2. No hay `skip` ni tests retirados.
3. L3 y L4 verdes; tiempos registrados en el informe y el traspaso.
4. `test_paso_d` sigue verde.
5. Manifiesto: 0 completas sin test por clausula, 0 textos divergentes.
6. Toda ambiguedad tiene AMB; toda invariante rota tiene test de regresion.
7. Si alguna clausula queda parcial, el catalogo lo refleja
   (`completo_carta: false` y `pendiente` preciso).
8. No se commitean archivos locales del usuario ni cambios ajenos.

---

## 12. Riesgos y criterios de parada

| Riesgo | Mitigacion |
|---|---|
| Tests fragiles que fijan detalles internos | Afirmar estado observable, log y contratos documentados; no variables privadas salvo invariantes |
| Estres lento o inestable | Semillas fijas, tope de pasos, 50 partidas por bloque, version reducida en L4 |
| Ambiguedad que cambia la expectativa | Congelar, consultar, decidir y registrar AMB antes de ajustar el test |
| Timeout de L4 por carga | Repetir en ventana limpia; no tratar como fallo funcional |
| Falso verde por test mal montado | Verificar que el test falla por la razon correcta (mutacion manual o caso negativo) |

**Parada obligatoria** si:

- una correccion de nucleo exige cambiar el contrato de Anular, la ventana de
  respuesta, el cierre de marcos o el historial de combate sin AMB;
- el replay de #1078 entra en recursion pese al marcador;
- un test verde depende de excluir una semilla o un caso.

En esos casos se documenta el bloqueo y se pide decision antes de continuar.

---

## 13. Entregables

- 7 ficheros de pruebas nuevos (`tests/test_nucleo_*.py`).
- `tests/plantilla_nucleo.py` con helpers e invariantes.
- Entradas en `tests/run_all.py`.
- Regresiones dirigidas si aparecen fallos.
- AMB nuevos si aparecen ambiguedades.
- Informe de resultados con tiempos L3/L4 y referencia en
  `TRASPASO_ARQUITECTO.md`.

---

## 14. Registro de ejecucion

### 2026-11-25 - Fase 1 funcional

- Implementados `tests/plantilla_nucleo.py` y cuatro suites:
  - `test_nucleo_131_respuestas_anular.py` (20),
  - `test_nucleo_134_afectado.py` (14),
  - `test_nucleo_135_replay.py` (12),
  - `test_nucleo_130_dano_aliado.py` (1, regresion).
- Total: **47 pruebas verdes** y `test_paso_d` 73/73.
- **Hallazgo real**: con dos observadores de `dano_aliado` o de
  `habilidad_arma1_resuelta`, el bloque APNAP abria la eleccion de orden sin
  clave en `_abrir_orden_bloque_entrada` y lanzaba `KeyError`. Corregido el
  mapa con `orden_disparadores_dano_aliado` y
  `orden_disparadores_habilidad_arma1_resuelta`; la suite 135 fija el caso de
  dos Llamadas y la 130 el de dos Urias.
- Verificacion: L3 **460/460 suites (pared 373,3 s, EXIT=0)** y L4
  **461/461 suites (pared 1673,5 s, EXIT=0)**, con `regresion` 1345,0 s
  (aviso del 22 % por carga; las suites nuevas suman <2 s).
- Fase 2 completada: 12 bloques de estres (314 escenarios) y 6 pruebas de
  determinismo. Recuento final: 89 pruebas.

### 2026-11-25 - Fase 2 (estres y determinismo)

- Anadidos `test_nucleo_131_estres.py`, `test_nucleo_134_estres.py`,
  `test_nucleo_135_estres.py` y `test_nucleo_pesados_determinismo.py`.
- **117 pruebas verdes**: 95 funcionales (32 + 35 + 31 + 1 regresion),
  12 bloques de estres (450 escenarios) y 6 de determinismo.
- L3 del conjunto: **464/464 suites (pared 371,8 s, EXIT=0)**.
- L4 del conjunto: **465/465 suites (pared 1610,8 s, EXIT=0)**, con
  `regresion` 1315,9 s; las suites de nucleo suman ~15 s.

### 2026-11-25 - Cobertura final de la matriz

- Anadidas las filas que faltaban: 134 `convertir`, `subir`, `prevencion`,
  `bloqueo forzado` e `Indestructible` (35 pruebas); 135 `replay de replay`,
  `partida decidida` y `arma convertida` (31).
- **Hallazgo real**: `subir` no estaba en `_VERBOS_AFECTAN_CARTA`, asi que un
  efecto oponente que subia una carta no disparaba `afectado`. Anadido al
  conjunto; cubierto por `test_n134_subir_dispara`.
- Estr?s ampliado a **450 escenarios** (150 por nucleo).
- **117 pruebas verdes**. L3 **464/464 suites (pared 375,0 s, EXIT=0)**; L4 **465/465 suites (pared 1573,7 s, EXIT=0)**.
