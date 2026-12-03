# Directrices de Desarrollo e Invariantes del Motor (AGENTS.md)

Este documento define las restricciones de desarrollo, convenciones arquitectónicas e invariantes técnicos para cualquier agente que trabaje en este repositorio.

---

## 1. Directrices de Gobernanza y Alcance

1. **Integridad del Catálogo:** No amplíes el catálogo de cartas (`CardDb`) ni modifiques la completitud de cartas (`completo_carta: true/false`) salvo instrucción explícita.
   - **Autorización vigente (usuario, 2026-10-07):** dentro de la fase F4 se pueden conectar programas de cartas reales en `datos/programas_6b.json` por lotes, con al menos un test por cláusula. Una carta pasa a `completo_carta: true` solo si todas sus cláusulas están implementadas y probadas. Las definiciones de `CardDb` (textos impresos) siguen sin modificarse.
2. **Preservación de Código:** No reviertas cambios ajenos. Antes de cualquier cambio estructural importante, avisa al usuario explicando qué cambiarás y por qué.
3. **Fuentes de Verdad y Reglas:**
   - Distingue estrictamente el **texto literal del DAR** del **criterio interpretativo aportado por el especialista / usuario**.
   - Los criterios interpretativos recibidos deben registrarse documentalmente como criterios aportados por el usuario, sin atribuirles verificación oficial independiente.
4. **Mazo Soporte:** El Mazo Soporte se encuentra excluido del alcance actual del proyecto.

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
4. **Ejecución de Pruebas (por niveles, desde 2026-11-02):**
   - La estrategia completa y la matriz por tipo de cambio están en
     `Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md`. Es normativa.
   - **L0/L1**: al implementar o modificar una carta, un `test_cNNN_<clausula>`
     por cláusula (válido, inválido y límite) y la suite de la pieza.
   - **L3 (regresión rápida)**: al cerrar un lote, `python tests/run_all.py
     --perfil lote --jobs 6` (300 partidas con semillas de cobertura + `test_paso_d`
     + robustez/fuzz reducidos + suites dirigidas). Medido: ~3,4 min con
     `--jobs 6` (regresión de 300 ~53 s).
   - **L4 (exhaustiva)**: obligatoria antes de commitear cambios de **núcleo**
     (costes, movimiento, APNAP, combate, control, estado), cierres de pieza y
     cambios de huellas/CP:
     `python tests/run_all.py --perfil completo --jobs 10`.
     Mantiene las 2 500 partidas y el fuzz completo; medido 9,7 min, 180/180.
   - **L0 + validador** basta para cambios exclusivamente documentales o de
     comentarios.
   - La suite `tests/test_costes.py` es de ejecución obligatoria siempre que el
     cambio afecte directa o indirectamente a los costes o a sus dependencias.
   - Un fallo aleatorio se registra en `tests/regresiones/` y se convierte en
     test dirigido; no se excluyen semillas ni se retiran tests para ponerse en
     verde.
   - El perfil por defecto de `run_all` sigue siendo `completo`.
   - **Flexibilidad (usuario, 2026-11-02):** el método optimizado es
     **preferente, no obligatorio**. Cuando el riesgo lo justifique —cambios de
     núcleo, dudas de determinismo, un lote con muchas cartas o varias piezas,
     un defecto escapado de L3, necesidad del informe de trazabilidad o una
     máquina con poca capacidad— se usa el **método clásico**: `--jobs 1`
     (serie) y/o `--con-fases` (fases internas completas). Se anota el motivo en
     el registro del lote. No requiere autorización adicional; la regla es
     «preferir lo rápido, escalar a lo exhaustivo cuando convenga».
   - **Verificación agrupada (usuario, 2026-11-03):** para acelerar el catálogo
     se autoriza **agrupar la verificación por lote**:
     - Si el lote **no toca el núcleo** (solo `datos/programas/*.json`, tests y
       documentación), basta **una L3 al cerrar el lote** (hasta ~8 cartas) y
       **una L4 al cierre del lote**, no por carta. Entre medias se exige, para
       cada carta, su suite `test_cNNN_*` + `test_programas` +
       `test_catalogo_fragmentos` + suites dirigidas de impacto.
     - Si el lote **toca el núcleo** (`myl/engine/*`), L3 y L4 son inmediatas,
       como siempre.
     - Cada carta conserva **una prueba por cláusula**; no se retira ningún test
       ni se excluye ninguna semilla. La L4 sigue siendo obligatoria antes de
       commitear cambios de núcleo.
     - El lote se registra en `Documentacion/TRASPASO_ARQUITECTO.md` con sus
       tiempos reales de L3/L4.
   - **Subagentes en paralelo (usuario, 2026-11-03):** se autoriza usar
     subagentes para cartas **independientes**, con estas condiciones:
     - No hacen commits y **no modifican** el motor ni los ficheros compartidos
       (`tests/run_all.py`, `tests/test_programas.py`,
       `AMBIGUEDADES_Y_DEFAULTS.md`, `TRASPASO_ARQUITECTO.md`): el arquitecto
       los registra.
     - Cada subagente entrega `datos/programas/<carta>.json` +
       `tests/test_<carta>.py` y el resultado de su propia suite.
     - El arquitecto revisa el diff, integra y hace **una única** verificación
       por lote. La responsabilidad de la calidad sigue siendo del arquitecto.
