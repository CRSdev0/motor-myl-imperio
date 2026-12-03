# DeepSeek — Avance, pendientes y proceso

> **Qué es este archivo.** Traspaso de la sesión de trabajo del 2026-11-02 (agente DeepSeek)
> al siguiente agente que tome las riendas. Está en la raíz del repositorio a propósito,
> para que se encuentre sin buscar. Complementa —no sustituye— a
> `Documentacion/TRASPASO_ARQUITECTO.md` (gobierno y registro de avances), cuyo **§5 es la
> fuente de verdad del estado**, y a `Documentacion/CONTEXTO_AGENTES.md` (reglas de trabajo
> y arquitectura en una página).
>
> **Juego:** *Mitos y Leyendas*, **formato IMPERIO**, edición *Ángeles y Demonios: Vigilantes*
> (302 cartas). El motor es Python, `myl/engine/`, 17.700 líneas en `game.py`, sin interfaz.
>
> **Regla que no se negocia:** no se inventan reglas. Ante ambigüedad, `NO DETERMINADO`,
> default conservador **declarado** y escrito al lado; y toda interpretación aplicada en una
> resolución efectiva se canoniza como **CP**.

---

## 1. Estado actual (verificado el 2026-11-02, al cerrar esta sesión)

| Elemento | Valor |
|---|---|
| Rama | `jugabilidad-y-especialista-claude` |
| HEAD | `be94df0` (D.DANO 1A) |
| Checkpoint `progreso_motor_viernes` | `be94df0` (igual que HEAD) |
| Árbol de trabajo | **limpio** (0 cambios) |
| Suites | **173/173 en verde**, 1870 s la última pasada completa |
| Catálogo | **188 cartas con entrada, 105 con `completo_carta: true`** de 302 |
| Criterios provisionales | hasta **CP-101**; **CP-100 reservado** para Estirpe Maldita (#024/#060) |
| Dictámenes | **ECL-001…ECL-030** y **EIM-001** (serie nueva) |
| Fases | F1 cerrada · F3 cerrada · F4 en curso (oleada 3) · F2/F5/F6/F7 sin empezar |
| Remoto | ninguno; `main` está muy atrás y no se usa |

---

## 2. Qué hice en esta sesión

### 2.1 Commits (de más antiguo a más nuevo)

| Commit | Contenido |
|---|---|
| `baae481` | **D.CTORTAL** (encargo que estaba a medias y sin commitear): constructores dentro de `resolucion_talisman` (`si` + `si_no`, `hasta`, `por_cada`, `repartir` con presupuesto en el Paso A, `registro_pasos`), `elige` como rango, `condicion` por modo (E.RAZAS), masivos en `modificar_fuerza`/`conceder_keyword`, condición `resultado_paso`. Completas **#232, #194, #242, #100, #099** (5 de 16). Sin CP nuevo. Incluye el arreglo del falso positivo R19 (ver §5.2). |
| `e42bff3` | **Especialista Imperio (EIM)** registrado, **EIM-001 adoptado** y TRASPASO al día (serie EIM, dos especialistas, formato Imperio, línea de §5 con el hash de D.CTORTAL). |
| `be94df0` | **D.DANO 1A**: `Game.dano_de_combate(...)` y `Game.dano_recibido(...)` como puntos únicos del daño, de momento **identidad** (no cambia comportamiento ni la traza). Registro en `Documentacion/jugabilidad/F4_oleada3_dano.md`. |

### 2.2 Archivos nuevos (todos commiteados)

- `.claude/agents/especialista-imperio.md` — definición del **Especialista Imperio**.
- `Documentacion/criterios_provisionales/especialista_imperio/README.md` — índice de la serie **EIM**.
- `Documentacion/criterios_provisionales/especialista_imperio/EIM-001_dano_de_combate.md` — dictamen sobre el daño (#033, #077, #218, #149, #297), 350 líneas.
- `Documentacion/jugabilidad/F4_oleada3_ctortal.md` — registro del encargo, con §8 de verificación.
- `Documentacion/jugabilidad/F4_oleada3_dano.md` — contrato de la pieza `D.DANO` y estado de 1A.
- `datos/programas/oleada3_ctortal.json`, `tests/test_ctortal.py`, `tests/test_cartas_oleada3_ctortal.py`.

### 2.3 Decisiones registradas

- **EIM-001 adoptado** (2026-11-02) con los **seis defaults conservadores**, aprobados por el
  usuario. Detalle en `Documentacion/jugabilidad/F4_adopciones.md`, sección «Adopciones de
  EIM-001».
- **#086 Elías queda bloqueada**: su texto presupone un modelo de daño al bloqueador que el
  DAR no cuantifica. No se conecta hasta que se decida, y no se decide sin texto.

---

## 3. Pendientes, en orden

### 3.1 `D.DANO` — siguiente pieza (1A hecha, faltan 1B y 1C)

Contrato y citas en `F4_oleada3_dano.md` y en EIM-001. Los dos puntos de paso ya existen:

| Punto | Firma | Para qué |
|---|---|---|
| El que **hace** el daño | `Game.dano_de_combate(atacante, bruto, *, bloqueado)` | multiplicar, anular, cambiar destino |
| El que **lo recibe** | `Game.dano_recibido(jugador, cantidad, *, via)` | suprimir / reducir (`via`: `combate`\|`directo`) |

**1B-1 (cantidad).** Doble daño por copia con duración de turno, elegida en el Paso A
(#033); «los Aliados bloqueados no hacen daño» (#077, continua global de ambos jugadores);
«un Aliado no hace daño de combate este turno» (#223). El estado por copia debe purgarse al
salir del juego y expirar en el paso c.

**1B-2 (destino).** «su daño de combate es enviado al Destierro»: #186 (portador), #203
(aura a tus Aliados), #247 (tus demás Aliados), #248 (si portan Armas), #267 (cuatro
Jinetes). Obliga a **partir el total por destino** (Cementerio / Destierro) manteniendo el
«un solo daño total» y el corte por derrota. Es contrato técnico, no regla nueva: dejarlo
escrito en el registro.

**1C (supresión).** #149 (`hasta: inicio_turno_propio`), #297 (dos turnos globales), #218
(«todo el Daño … este turno», incluye la vía `directo`). Estado por jugador en
`PlayerState`, purgado en el paso c (ECL-013 U2), que **sobrevive a la salida de su fuente**.
Conectar también `dano_recibido` en `botar_castillo` para la vía directa.

**1B-3 (catálogo).** Conectar las cartas con un test por cláusula. Ojo: el tope «sólo se
puede atacar con hasta tres Aliados» de #077 **no es daño** — restringe la declaración de
atacantes y vive en otro punto (`acciones_legales` / `_declarar_ataque`).

### 3.2 Resto de la oleada 3

Orden recomendado en `Documentacion/jugabilidad/F4_oleada3_estado.md` §4:
`D.DANO` → `D.COMBATE` → `D.MOMENTOS` → `D.FILTRO` → `D.CONTCEM` → `D.CONTROL` →
`D.NOMBRAR` → `D.ELIGERIVAL`.

`D.COMBATE` necesita además registrar los eventos `bloqueo` y `dano_combate` en
`EVENTOS_CONOCIDOS` (hoy no están) y el despacho APNAP con su Paso D.

### 3.3 Después

1. **F2 / blindaje** (BR-01…BR-09 y fases 2–5 de `blindaje_trazabilidad/plan.md`), aparcado a propósito hasta estabilizar el núcleo.
2. **Cierre de catálogo**: 302 cartas con estado explícito y evidencia por cláusula (hoy 188/105).
3. **F5 persistencia**: no hay serializador de `Game` ni replay; solo `EventLog` JSON y resumen. Lo necesita también F7.
4. **Rendimiento** (medido, sin tocar): ver §5.4.

---

## 4. Proceso obligatorio (resumen operativo)

1. **Un encargo cada vez, en serie.** Nada de implementadores en paralelo ni worktrees.
2. **Prueba roja primero**: escribir el test, comprobar que falla con el código anterior, luego implementar.
3. **Los implementadores no commitean.** Verifica y commitea el arquitecto; después mueve
   `progreso_motor_viernes` (`git branch -f progreso_motor_viernes HEAD`) y añade la línea
   en `TRASPASO_ARQUITECTO.md` §5.
4. **Verificación por niveles** (desde 2026-11-02; ver
   `Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md`):
   - **L0/L1**: `py_compile` + `test_programas` + suite de la carta.
   - **L3 (lote)**: `python tests/run_all.py --perfil lote --jobs 6`
     (~3,4 min con 6 procesos; ~53 s la regresión de 300).
   - **L4 (exhaustiva)**: `python tests/run_all.py --perfil completo --jobs 10`
     (~9,7 min medidos, 180/180) antes de commitear núcleo, cierres de pieza o
     cambios de huellas/CP.
   - Siempre que apliquen: `test_costes`, unittest de criterios, validador
     (+`--self-test`), `auditar_partidas.py` (600 partidas), `generar_reimpresiones --check`.
   - `py_compile` de los ficheros tocados y `metricas_catalogo --estricto` en lotes de catálogo.
   - **Flexibilidad permanente (usuario, 2026-11-02):** lo optimizado es
     preferente, no obligatorio. Si el riesgo lo justifica (núcleo delicado,
     dudas de determinismo, lote complejo, defecto escapado de L3, informe de
     trazabilidad, poca capacidad de máquina), usa el método clásico
     (`--jobs 1` y/o `--con-fases`) y anota el motivo. Detalle en
     `ESTRATEGIA_PRUEBAS.md` §11. No requiere autorización adicional.
5. **No aceptes un «pasa por separado»**: si se tocó algo tras la última
   verificación del nivel exigido, repetirla.
6. **Huellas** (`tests/paso_d_referencia.json`): solo se regeneran demostrando que la
   diferencia viene del cambio de regla (desactivarlo y comprobar que vuelven a coincidir).
   **No excluir semillas ni retirar tests** para ponerse en verde.
7. **Canonizar un CP** cuando la interpretación cambie una resolución efectiva: ficha
   `CP-NNN_<tema>/caso.md`, fila en `matriz_integracion_avisos_maestro.md`, actualización del
   validador, tabla de `criterios_provisionales/README.md`, columna CP del índice del
   especialista y aviso con `EventLog.registrar_criterio_provisional_aplicado(...,
   solo_auditoria=True)` — nunca desde una consulta. Patrón: CP-042 (`071cb43`).
8. **Si una duda no está cubierta**: va al especialista (ECL si es la serie histórica, EIM si
   es el Especialista Imperio), se adopta en `F1/F3/F4_adopciones.md` y solo entonces se
   implementa. Los puntos «para el usuario» se le preguntan **siempre**.

---

## 5. Trampas, aprendizajes y datos que ahorran tiempo

### 5.1 Cómo se ejecutan las suites

- Las suites **no** son todas `unittest`: muchas son scripts con aserciones propias.
  `python -m unittest tests.test_dano tests.test_batalla …` **solo ejecuta la primera**; hay
  que lanzarlas como script (`python tests\test_dano.py`) o usar `run_all.py`. Las que sí son
  unittest (`test_ctortal`, `test_cartas_oleada3_ctortal`, `test_robustez_f1`…) funcionan con
  `-m unittest`.
- `run_all.py` imprime el resumen al final: `OK/FALLA` por suite y el total. La salida es
  larga; redirige a fichero y filtra `suites en|FALLA`.
- `git commit` avisa de CRLF en casi todos los ficheros: usa `git -c core.safecrlf=false commit`.

### 5.2 El falso positivo de R19 (ya resuelto; no deshacerlo)

`R19` del auditor exigía que el coste pagado fuese el impreso, y aceptaba el coste reducido
por un efecto solo si el aviso `CP-088` venía **inmediatamente antes** del `carta_jugada`.
Si entre la reducción y el cierre había otra jugada (la respuesta que **anula** la carta), el
permiso se consumía y el auditor marcaba un cobro incorrecto que no existía.

Arreglo (commit `baae481`): `MarcoJugada.reduccion_efecto` y el propio `carta_jugada` declaran
`reduccion_efecto: True`; R19 acepta el coste menor cuando el evento lo dice. Sin esa marca,
R19 **sigue saltando**. Prueba: `test_reduccion_anulada_no_es_bug_de_cobro` en
`tests/test_robustez_f1.py`. No volver a una heurística posicional.

### 5.3 Documentos desfasados (no te fíes de sus cifras)

| Documento | Qué está mal |
|---|---|
| `TRASPASO_ARQUITECTO.md` §1.1 | habla de 114 cartas conectadas y ~20 completas; hoy 188/105 |
| `TRASPASO_ARQUITECTO.md` §2 | las tareas 1–4 (ECL-022, etapas 7, 8, 9) ya están hechas |
| `matriz_integracion_avisos_maestro.md` | la cabecera conserva «111 IDs / 103/103/103»; la página cuenta 157 |
| `CONTEXTO_AGENTES.md` | se titula «actualizado 2026-10-07» y una línea dice «CP hasta CP-043 / ECL-009»; el cuerpo llega a hoy |
| `plan de implementacion de poner_en_juego.md` | la tabla marca la etapa 6 como «Pendiente»; está cerrada |
| `auditoria_generar_oro.md` | cita `programas_6b.json`, que ya no existe |
| `Documentacion/02_decisiones.md`, `01_arquitectura.md` | cifras de suites y de catálogo de su momento |

**El estado vivo es `TRASPASO_ARQUITECTO.md` §5 + este archivo + el código.**

### 5.4 Rendimiento (medido, no arreglado: el usuario dijo que no se toca por ahora)

- `run_all` ≈ **1831–1870 s**; `regresion` = **1424 s (78 %)**, 2.500 partidas → **~570–670 ms por partida** frente a los **206 ms** documentados el 2026-10-12 (2,6–3,3× más lento).
- Por partida: ~248 acciones legales, ~1.200 eventos, ~32 cartas jugadas (antes ~25).
- Perfil: `_candidatas_ranura_talisman` (48 %), `_umbral_declaracion` (30 %), y dentro
  `_carta_cumple_ranura` → `pasa_filtro_coste` → `coste_en_juego` → `_ajuste_continuas` →
  **`modcoste._fuentes`** (7–11 k llamadas por partida; cada una recorre las 6 zonas de los
  dos jugadores).
- **Causa**: no hay una función que se haya vuelto lenta; se evalúan muchos más candidatos y
  cada uno recalcula el coste efectivo sin memo. La optimización de 2026-10-12 solo memoizó
  `_estado_silencio`/`auras_de` **dentro de `acciones_legales`** (43 % del tiempo);
  `aplicar` (50 %) y el coste quedaron fuera.
- **Arreglo propuesto y NO hecho**: extender `_memo_consulta` a `modcoste._fuentes`,
  `coste_en_juego`, `def_filtrable` y al tramo puro de `aplicar`; atajo en
  `definicion_efectiva` cuando no hay conversión. Ganancia esperada −35 %/−50 % (el mismo
  patrón dio −51 % en `regresion` en octubre). Condición innegociable: **comparar el
  `EventLog` de un centenar de semillas antes/después y exigir que sea idéntico**, además de
  `test_paso_d` sin regenerar huellas. El banco de medida está en
  `C:\Users\Zek\Documents\deepseek-harness\default-workspace\bench_regresion.py` (fuera del repo).

### 5.5 Otros detalles útiles

- Catálogo: `python tools/metricas_catalogo.py` → 188 con entrada / 105 completas. Con
  `--estricto` marca «FALTAN TESTS» en reimpresiones; es normal (no tienen tests propios).
- Fragmentos de programas: `datos/programas/*.json`; un número **no puede estar en dos
  fragmentos** (usa `extensiones`/`reemplaza`). `reimpresiones.json` es generado.
- Tests frágiles conocidos: los que toman «el primer Aliado u Oro sin programa» se rompen al
  conectar cartas. Se arregla el fixture, no se retira la carta.
- `Game.en_curso` son marcos anidados (máx. 64); `jugandose=True` solo lo cambian
  `_abrir_marco_jugada` y `_cerrar_marco`.
- El usuario aprueba **defaults conservadores**; lo estructural lo decide él.
- El especialista EIM está disponible: se le lanza como sub agente con
  `.claude/agents/especialista-imperio.md` y escribe **solo** su dictamen.

---

## 6. Primeros pasos recomendados para quien retome

1. Lee `Documentacion/CONTEXTO_AGENTES.md` (reglas + arquitectura), `TRASPASO_ARQUITECTO.md`
   §2–§4 (restricciones y proceso) y el §5 (estado).
2. Comprueba el punto de partida: `git log --oneline -3`, `git status`, y
   `python tests/run_all.py` si vas a tocar algo (31 min, déjalo en segundo plano).
3. Abre `Documentacion/jugabilidad/F4_oleada3_dano.md`: 1A está hecho y verificado; el
   siguiente encargo es **1B-1** (cantidad), con EIM-001 ya adoptado, así que no hace falta
   consultar al especialista.
4. Para 1B-1: prueba roja primero (un combate con #033 y otro con #077), estado por copia con
   duración de turno purgado al salir, y verificación completa antes del commit.
5. Si algo no está decidido, **no lo decidas**: agrupa las dudas y consulta al Especialista
   Imperio (EIM) o al usuario si es estructural.

---

*Escrito por el agente DeepSeek el 2026-11-02, al cerrar la sesión. Este archivo no es
normativo: las reglas están en `AGENTS.md`, las adopciones en `F1/F3/F4_adopciones.md` y el
estado en `TRASPASO_ARQUITECTO.md` §5.*
