# F1 Etapa 3 — objetivos de declaración (Paso A) de Talismanes

Implementada el 2026-10-06 sobre `f6a4194`+. Criterio: ECL-006 Q6, adoptado por el director (`F1_adopciones.md`), canonizado como **CP-041** ([ficha](../criterios_provisionales/CP-041_objetivo_no_vigente_en_paso_e/caso.md)).

## Alcance

- `resolucion_talisman.objetivos_declaracion` admite ranuras `{clave, clase: "carta", zonas, de: propio|rival|cualquiera, filtro, n, minimo}`. `jugada_en_curso`, `habilidad_en_curso` y `jugador` se validan como «no soportadas aún» (etapas 5–6).
- Sin ampliar el catálogo: ni `programas_6b.json` ni `completo_carta`. Las pruebas inyectan fixtures sobre #193 Expulsar del Edén (solo «baraja una carta oponente de coste ≤ 2») y #273 Pecado Original (hasta dos, mínimo 0).

## Cambios

- **Validación (sin log, RNG ni simulación):** `Game._normalizar_ranuras_talisman` y `_validar_resolucion_talisman`. `filtro` es un nombre de la gramática de `filtros.py`. `{"ref": clave}` solo como único parámetro `carta` de `barajar`, `desterrar` o `destruir` (lista cerrada, `efectos.VERBOS_CON_REF_OBJETIVO`); toda otra ruta con `ref` se rechaza; ranura sin uso, ranura inexistente, `destruir` sobre zonas fuera de juego y `desterrar` sobre el Destierro se rechazan. `carta` literal debe ser UID entero.
- **Paso A** (`_declarar_objetivos_talisman`, entre la validación de coste y el pago): una `EleccionPendiente` pública de cartas por ranura (mismo patrón que Portador de Armas); si no hay decisión real (las candidatas son todas obligatorias) se captura sin preguntar. Se capturan `{ref, uid, identidad_copia, zona, dueno, controlador_en_A}`. Una ranura con `minimo > 0` sin candidatas hace que el Talismán no se ofrezca en `acciones_legales` y que jugarlo se rechace sin mutar. «Hasta N» con `minimo: 0` permite elegir cero. La acción `jugar` se registra al abrir el Paso A; el evento público `objetivos_declarados` sigue a `jugada_declarada`. Un pago no pagable se rechaza antes de abrir la elección.
- **Paso E** (`efectos._aplicar_paso_con_objetivo`): por objetivo, `Game.objetivo_vigente` (pura: identidad y zona, filtro y controlador relativo, `puede_interactuar()`) e `_inmunidad_ante_verbo` (pura: `_estado_destruccion`, `_estado_destierro`, `puede_salir_del_juego` + inmunidad paraguas). Si falla, solo esa parte se omite: sin sustitución, re-elección ni azar; evento público `objetivo_no_vigente` (`motivo` ∈ `no_vigente`, `filtro`, `no_interactuable`, `inmunidad`; sin zona; ausencia y copia nueva indistinguibles). `destruir` y `desterrar` usan `destruir_varias`/`desterrar_varias` en lote; `barajar` va una a una y, si una salida abre una elección, el resto de objetivos continúa en `programa_restante`.
- **Sin efecto:** `talisman_resolucion_finalizada` lleva `sin_efecto=True` si hubo objetivos, todos fallaron y el programa no tiene pasos sin objetivo. La carta va a su destino final, `carta_jugada` cuenta (jugada, no anulada) y `jugadas_este_turno` ya estaba contado.
- **`destruir(carta=UID)`** (modo puntual, n=1) sobre `Game.destruir_varias`.
- **Movimientos que renuevan `identidad_copia`** invalidan el objetivo (adoptado).
- **CP-041:** `criterio_provisional_aplicado`, escenario `OBJETIVO-NO-VIGENTE-OMITE-SOLO-SU-PARTE`, `solo_auditoria=True`, una vez por paso en el que se omite al menos un objetivo (el motivo detallado podría revelar una zona privada). Documentado en la ficha CP-041, la matriz maestra, el plan de trazabilidad, el registro de eventos, el README de criterios, el índice del Especialista Claude (ECL-006: «CP-041 (Q6)») y el validador (98 filas, 64 enlaces).

## Pruebas

- Nueva `tests/test_talismanes_objetivos.py` (50; registrada en `run_all` como `talismanes_objetivos`): Paso A (elección pública previa al pago, sin candidatas, pago rechazado sin mutar, hasta dos con cero, P0/P1, Guerra, pureza, Cementerio público), validación estática, Paso E (zona, copia nueva, identidad renovada, filtro por coste, cambio de control, interactuabilidad, Indesterrable/Indestructible, uno de dos, todos fallan con y sin otra parte, `destino_final`, auditoría interna del CP-041, auditor sin hallazgos) y `destruir(carta=)`.
- `tests/test_auditoria_destruir.py` (+4, `DestruirCartaPuntual`).
- **Roja:** las 50 pruebas contra `git archive HEAD` (sin cambios de motor): 45 rojas (3 fallos + 42 errores: `objetivos_declaracion` rechazado, sin `objetivo_vigente`, sin `destruir(carta=)`, etc.); las 5 restantes son rechazos que ya se cumplían.

## Resultados

- `python tests/run_all.py`: 79/79 suites en 110,4 s (incluye fuzz y regresión).
- `python tests/test_costes.py`: 194 aserciones, 0 fallos.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 tests OK.
- `validar_matriz_integracion_avisos.py` (98 filas, 64 enlaces) y `--self-test`: OK.
- `py_compile` de los módulos y pruebas tocados: OK.
- `python tools/auditar_partidas.py`: 600/600 partidas, sin hallazgos.

## Dudas no cubiertas (no decididas)

1. **Zonas privadas** (Mano, Castillo) como zona de ranura: rechazadas. Falta un dictamen sobre qué se revela al declarar un objetivo privado y qué verá el rival cuando deje de ser vigente.
2. **Inmunidad en el Paso A:** no se excluyen candidatas inmunes (igual que `destruir` hoy); solo se comprueba en E. Falta decidir si un objetivo con «no puede ser afectado» es legal de elegir (relacionado con Q13).
3. **Una misma carta en dos ranuras:** permitido; no hay dictamen.
4. **Buscar→jugar con objetivos:** rechazado (una elección de objetivos dentro de un Buscar suspendido necesita su propio diseño).
5. **«Luego» tras parte fallida:** sin prueba, porque los constructores no están certificados para Talismanes.
6. **Definición de «sin efecto»:** un paso sin objetivo cuenta como parte con efecto aunque no mueva nada; elegir cero objetivos en «hasta N» no es «sin efecto» (no falló ningún objetivo).
7. **Valor por defecto de `minimo`** (= `n`) y resolución por lote de `destruir`/`desterrar` frente a una a una en `barajar`: decisiones técnicas, no reglamentarias.
