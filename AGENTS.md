# Directrices de Desarrollo e Invariantes del Motor (AGENTS.md)

Este documento define las restricciones de desarrollo, convenciones arquitectónicas e invariantes técnicos para cualquier agente que trabaje en este repositorio.

---

## 1. Directrices de Gobernanza, Autonomía y Alcance

1. **Integridad del Catálogo:** No modifiques las definiciones impresas de `CardDb` (`*.sqlite`, `Edicion */*.md`) ni bases o catálogos de otras ediciones salvo instrucción explícita.
   - **Autorización vigente (edición activa):** dentro de la edición en curso (p. ej. `datos/programas_onyria/onyria.json`, o las equivalentes `datos/programas*/`) está autorizado implementar cartas por lotes, crear sus suites `tests/test_lote_<edicion>_XX.py`, registrarlas en `tests/run_all.py`, regenerar su manifiesto y actualizar `Documentacion/EDICION_<EDICION>_TERRENO.md`.
   - Una carta pasa a `completo_carta: true` **solo** cuando todas sus cláusulas están implementadas fielmente (sin falsear reglas) y cubiertas por al menos un `test_cNNN_<clausula>` (o `test_cNNNN_<clausula>`) por cláusula, tanto en el representante como en cada variante.
2. **Autonomía de Implementación y Núcleo (`myl/engine/*`):**
   - No reviertas cambios ajenos ni hagas `git commit` salvo instrucción explícita.
   - Trabaja de forma continua y autónoma en el bloque encargado sin detenerte a pedir permisos intermedios.
   - Si una carta requiere una capacidad inexistente tras revisar las primitivas y precedentes del motor, estás **autorizado a crear o extender primitivas generales en `myl/engine/*`** siempre que:
     - sean declarativas, reutilizables y **100 % data-only** (prohibido referenciar ediciones concretas, números o nombres de carta específicos en `myl/engine/*`);
     - respeten todos los invariantes de §2 y §3;
     - incluyan pruebas unitarias propias (válido, inválido, borde) y pasen la verificación agrupada de §3.4.
3. **Fuentes de Verdad y Reglas:**
   - Distingue estrictamente el **texto literal del DAR** del **criterio interpretativo aportado por el especialista / usuario**.
   - Los criterios interpretativos recibidos deben registrarse documentalmente en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` (y en `CP-NNN` cuando requiera trazabilidad de auditoría), sin atribuirles verificación oficial independiente.
   - Si el DAR calla y necesitas avanzar en una sesión autónoma, aplica el **default más conservador y reversible** (el que menos reglas nuevas inventa), regístralo en `AMBIGUEDADES_Y_DEFAULTS.md` y continúa.
4. **Mazo Soporte:** El Mazo Soporte se encuentra excluido del alcance actual del proyecto.
5. **Política de Subagentes:**
   - **Prohibido desplegar subagentes implementadores en paralelo** (ni para cartas ni para lotes ni para código). Todo el código Python, JSON, documentación y tests los ejecuta e integra el agente principal secuencialmente para evitar conflictos de fusión.
   - **Único subagente permitido:** el **Especialista en MyL** en modo **solo lectura** (`.claude/agents/especialista-*.md`) para dictaminar dudas reglamentarias o ambigüedades de carta frente al DAR.

---

## 2. Invariantes del Subsistema de Costes (DAR 7.1)

1. **Consulta vs. Pago:**
   - Las consultas (`puede_pagar_accion()`) y los pagos (`pagar_accion()`) comparten plenamente las reglas de elegibilidad y cantidad.
   - Sus respuestas no siempre coinciden de forma idéntica: la consulta confirma si existe al menos una selección legal disponible para pagar, mientras que el pago síncrono exige UIDs explícitas (`Coste.seleccion`) si existen múltiples alternativas elegibles.
   - La consulta debe ser 100% pura (sin alterar estado, log ni RNG).
2. **Validación Previa y Cobro de Recursos:**
   - Toda validación de legalidad, cartas y selecciones debe preceder al cobro de recursos o movimiento de cartas.
   - Si se produce un rechazo durante la validación previa al pago, ningún recurso se debita (Oro virtual o físico) ni se altera el estado ni el registro de eventos.
   - Esta garantía atómica aplica a la validación previa al cobro; un fallo sobrevenido durante la resolución posterior del efecto no devuelve automáticamente costes que ya fueron legítimamente pagados.
3. **Validación de Selección (`Coste.seleccion`):**
   - Reutiliza el normalizador compartido vigente: exige UIDs enteros estrictos (`type(uid) is int`), rechazando `bool`, `float` y `str` sin realizar coerción con `int()`.
   - Exige la cantidad exacta $N$ de cartas y rechaza duplicados (`len(set(uids)) == len(uids)`).
   - Prohibido sustituir selecciones explícitas inválidas, ausentes o protegidas mediante azar (`game.rng.choice`).
4. **Cartas Siendo Jugadas (`jugandose=True`):**
   - Permanecen físicamente en su origen durante su resolución y no son interactuables (DAR 6.34-36 y Glosario), salvo las excepciones reconocidas: cierre reglamentario de la jugada y autorización textual expresa de interacción.
   - Están excluidas como recursos o candidatas a costes ordinarios de cualquier zona.
   - **Costes desde el tope del Castillo (`botar`, `desterrar`):** Siguiendo el dictamen interpretativo del especialista aportado por el usuario (criterio interpretativo diferenciado del texto literal del DAR), el Castillo se considera una reserva de recursos. La carta protegida en el tope se omite y el coste toma las siguientes cartas legales disponibles en el mazo.
   - **Regla de suficiencia:** El coste requiere al menos $N$ cartas elegibles, excluyendo todas las cartas protegidas y aplicando las restricciones pertinentes. Si la cantidad de elegibles disponibles es menor a $N$, el coste es impagable.
   - En `botar`, el movimiento real al Cementerio preserva siempre el orden físico original del Castillo, sin reordenar según el vector de selección enviado.
5. **Caso $N=0$:**
   - $N=0$ no mueve cartas ni baraja por la acción de coste; un componente independiente de Oro sigue siendo pagadero.
   - Si se especifica una selección no vacía para $N=0$, debe rechazarse durante la validación previa antes de cobrar Oro.

---

## 3. Invariantes Técnicos del Código y Pruebas

1. **Castillo es un `deque`:** `PlayerState.castillo` es siempre un `collections.deque`. En aserciones de prueba, nunca compares directamente `p.castillo == [cartas]`; usa siempre `list(p.castillo) == [cartas]`.
2. **Historial de Eventos:** El registro de eventos en `GameState.log` se consulta mediante `g.st.log.events` (no `eventos`).
3. **Oro de Prueba:** Para pruebas deterministas de saldo de Oro, utiliza `g.st.oro_de_prueba(jugador)` (def_id -1 en Reserva).
4. **Ejecución de Pruebas (por niveles y verificación agrupada):**
   - La estrategia base está en `Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md`; las reglas operativas vigentes de agrupación mandan sobre pasadas intermedias redundantes.
   - **L0/L1** (por lote o carta): `py_compile`, `test_cNNNN_<clausula>` por cada cláusula (válido, inválido y límite), `test_programas`, `test_catalogo_fragmentos`, manifiesto de cobertura de la edición (`--check-actualizado`), perfil de la edición (`python tests/run_all.py --perfil <edicion> --jobs 6`) y `tests/test_costes.py` si se tocaron costes, pagos, descuentos o sus dependencias (además de `tests/test_paso_d.py` / `tests/test_filtros.py` si se tocaron esas capas).
   - **L3 (regresión rápida, ~5 min con `--jobs 6`, 605+ suites):** `python tests/run_all.py --perfil lote --jobs 6` (300 partidas + `test_paso_d` + robustez/fuzz reducidos + todas las suites dirigidas). Se ejecuta al cerrar bloques de lotes o tras bloques de cambios de motor.
   - **L4 (exhaustiva, ~23 min con `--jobs 10`, 606+ suites, 2 500 partidas + fuzz completo + hashseed):** `python tests/run_all.py --perfil completo --jobs 10`.
     - **Agrupación en cambios de núcleo:** no es obligatorio lanzar L4 tras cada micro-cambio intermedio durante una sesión de trabajo; basta validarlo con L0/L1 + `test_costes.py` + `test_paso_d.py` + `--perfil <edicion>`, correr L3 en puntos de control y ejecutar **una única L4 completa al cierre del encargo / antes de commitear** cualquier cambio en `myl/engine/*` o criterios `CP-NNN`.
   - **L0 + validador** basta para cambios exclusivamente documentales o de comentarios (`python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py`).
   - La suite `tests/test_costes.py` es obligatoria siempre que el cambio afecte directa o indirectamente a los costes o a sus dependencias.
   - Un fallo aleatorio se registra en `tests/regresiones/` y se convierte en test dirigido; no se excluyen semillas ni se retiran tests para ponerse en verde.
   - El perfil por defecto de `run_all` sigue siendo `completo`.
   - **Flexibilidad:** cuando el riesgo lo justifique (dudas de determinismo, defecto escapado de L3, necesidad de trazabilidad), se escala al método clásico (`--jobs 1` y/o `--con-fases`), anotando el motivo en el registro de la edición (`Documentacion/EDICION_<EDICION>_TERRENO.md`).
