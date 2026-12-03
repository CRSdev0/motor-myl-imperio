# F3 — U1: objetivos de declaración en activadas y disparadas (2026-10-12)

Decisión del usuario U1 (ECL-013 Q1, [F3_adopciones](F3_adopciones.md)): en **activadas y disparadas** los objetivos se eligen en el **Paso A**, son públicos para el rival en el **Paso D** y el efecto (Paso E) usa esos objetivos fijados, revalidándolos al resolver. Contrato ya pedido por ECL-012 Q1 y Q7 ([F4_adopciones](F4_adopciones.md)) para Semyazza.

## Alcance y cambios

- **Formato** (`objetivos_declaracion`, mismas ranuras que los Talismanes; ver `CONTEXTO_AGENTES.md`):
  - en una **activada** (o en una de sus `opciones`), junto a `programa`;
  - en la entrada de una **disparada** (la que lleva `evento`).
  Los pasos `barajar`, `desterrar`, `destruir` y `perder_habilidad` (con `duracion`, `copias` y `y_no_sale_del_juego`) toman `"carta": {"ref": clave}`. `Game._ranuras_de_habilidad` valida el formato (ref sin declaración, ranura sin uso, ref dentro de `elegir_entre`, verbo o parámetro no admitido) y las disparadas mal formadas no se registran.
- **Activadas** (`_activar_habilidad_en_marco`): tras validar el contexto y antes de abrir el marco, pagar o marcar el uso, `_avanzar_declaracion_habilidad` abre una elección pública por ranura (sin decisión real se captura sin preguntar). La acción se registra una sola vez (`_accion_registrada`) antes de la primera elección, y la activación se reanuda con `_objetivos_declarados`. Se revalida el contexto, las capturas y el umbral (ECL-007 Q2). `_evaluar_activacion` (pura) no ofrece la activación sin candidatas legales ni si ninguna configuración supera el 0 %.
- **Disparadas** (`_disparar`): `efectos.programa_con_declaracion` antepone el op `declarar_objetivos_habilidad` (Paso A, antes del pago y del Paso D) y enlaza los `ref` con un `token`; las capturas viven en `Game._objetivos_decl[token]`. Sin objetivo legal obligatorio en el Paso A la disparada **no se utiliza** (ECL-019 Q2, **CP-060** reescrito; en la versión inicial de U1 se utilizaba «en la medida de lo posible»).
- **Públicos en el Paso D:** evento `objetivos_declarados` (`carta`, `clave`, `tipo_habilidad`, `objetivos[{ref, uid, zona}]`) antes de la ventana.
- **Paso E:** `_aplicar_paso_con_objetivo` (el de los Talismanes) revalida cada captura: identidad de copia y zona, filtro, `puede_interactuar()` e inmunidad frente al verbo. Si falla, **solo esa parte se omite, sin sustituir ni re-elegir** (`objetivo_no_vigente` + CP-041, ECL-006 Q6 y `F1_adopciones` Q6). Se cita sin cambios.
- **E.COSTE0 en las ranuras** (ECL-012 Q8, CP-044): `_carta_cumple_ranura` mide «de coste X» con `pasa_filtro_coste` (coste en juego con modificadores; un Oro no tiene coste), y el Paso A anota la divergencia (CP-044) como hacía el verbo al elegir. Antes usaba el coste impreso.
- **Cartas migradas**: #212 Tetramorfo, #134 Azrael, #016/#031 Semyazza (la primera activada pasa de `elegir_entre` a `opciones`: la opción —barajar o buscar— se elige en el Paso A, `07:50-53`, ECL-012 Q7; índices de activación 0 = barajar, 1 = buscar, 2 = mano rival), #249 Ángel Samyaza (ETB y salida), #188 Hacha de Seth y #233 Miguel Grau (activada).
- **Completas de nuevo:** #212 y #134 (`completo_carta: true`, un test por cláusula; `metricas_catalogo --estricto` sin nuevos faltantes).

## Por qué CP-060 y no más

La elección en el Paso A es **DAR literal** (`07_habilidades.md:50-51`, repetido en `08:294-295`) y se aplica por igual a activadas, disparadas y Talismanes (ECL-006 §18): **no es un CP**. La revalidación es la ya canonizada (CP-041). Lo único interpretativo es el caso límite de una disparada obligatoria sin candidatas, que el dictamen no resuelve: se **utiliza igualmente y la parte con objetivo no se aplica** (lo que hacía el motor antes), en vez de no utilizarse. Se canonizó como **CP-060** (`criterios_provisionales/CP-060_*/caso.md`; `Game._avisar_cp060`, solo auditoría, una vez por ranura sin candidatas suficientes).

## Pruebas

- Nueva suite `tests/test_u1_objetivos.py` (registrada en `run_all`, 20 tests): Paso A antes del coste y del uso, acción registrada una vez, único candidato sin pregunta, rival ve el objetivo en el D, revalidación, sin candidatas no se ofrece, consulta pura, umbral por inmunidad, disparada (antes del pago, sin candidatas), formato y CP-060.
- Por carta: `test_cartas_F3_silenciar.py` (`test_c212_u1_*`, `test_c134_u1_*`), `test_cartas_oleada1_continuas.py` (Semyazza reescrita por los índices nuevos, `test_c249_u1_*`), `test_cartas_ecl012.py` (`test_c188_u1_*`), `test_cartas_oleada1_costes.py` (#233: el objetivo antes de Barajarlo).
- **Roja resumida:** con `game.py`/`efectos.py` previos (`git stash`) `test_u1_objetivos` daba 16 fallos o errores de 17 (el 17.º, «sin candidatas», ya pasaba porque el verbo no se ofrecía igual). Los tests de carta de #212 (coste pagado antes de elegir), Semyazza (índices y orden) y #233 cambiaron de contrato.
- **Huellas:** `tests/paso_d_referencia.json` no cambia (catálogo congelado `_comun` + `base.json`, sin objetivos de declaración); no se regeneró ninguna.

## Hallazgo colateral (corregido)

El cambio de candidatas (E.COSTE0 en ranuras) varió la trayectoria de la partida 21 de `test_robustez_f1` y sacó un fallo latente: si la partida **termina durante un avance automático** (daño de combate → `salida` de #172 con Paso D), el marco de la disparada quedaba abierto, porque la red de seguridad `_descartar_marcos_huerfanos` solo corría al final de `aplicar`. Ahora `auto_avanzar` la aplica también al salir (`try/finally`). Lo cubre esa semilla de `robustez_f1`.

> **Actualización ECL-019 (2026-10-12):** #144 Magog y #124 Castiel ya están migrados y el CP-060 inicial fue sustituido; ver [F3_ecl019.md](F3_ecl019.md). Lo que sigue es el estado de la primera entrega de U1.

## Pendientes de migrar (cartas conectadas que aún eligen al resolver) y por qué

- **#144 Magog** (2.ª activada, «Destruir un Aliado de coste 3 o menos y Robar»): hoy son partes independientes (sin Aliado se roba igualmente, test existente). Con objetivo obligatorio en el Paso A no se ofrecería sin Aliado. **DUDA 1.** Además la 1.ª activada («elige un Oro», verbo `no_agrupable`) no usa `ref`.
- **#124 Castiel** (ETB y salida, «puedes Barajar...», opcionales) y **#032 Cain** (modo barajar «hasta una» o robar): la declaración opcional y el modo se eligen antes que el objetivo; falta el orden Paso A de opcional + objetivo y el modal en Paso A en disparadas.
- **#246 Arcanistas** (coste común Descartar + modal barajar/buscar): coste común más opciones no está soportado por `opciones` (`_expandir_opciones_activada`).
- **Objetivos en Cementerio o Mano** (Uriel #004/#054, Tanin #121, Furfur #118, Yelmo Jepresh #215, Onsen #225, Libro de las Obras #115, Hidromiel #226, Lamec #131, Azazel #133, Trono del Dragón #026/#066, Leviathan #011/#049, Belial #237, Carcosa #257, El Abismo #064, Remiel #072, Ezequiel #081): zonas privadas (no son objetivos, ECL-007 Q1) o `a: ambos`/«cada jugador elige» (no hay una ranura por jugador) o descartes; requieren ranuras de otro tipo y no se migran aquí.
- Las búsquedas en Castillo (Buscar) **no se migran**: no son objetivos.

## Dudas

1. **#144 Magog / partes independientes con objetivo obligatorio:** ¿«Destruir un Aliado ... y Robar» se puede activar sin Aliado legal (parte con objetivo omitida, como hoy) o, con el Paso A, exige candidata? Se dejó sin migrar (conservador).
2. **CP-060:** una disparada obligatoria sin candidatas se utiliza igualmente (hoy) frente a no utilizarse. Confianza media; el Especialista no lo trató.
3. **Opciones sin coste como `opciones`** (Semyazza): reutiliza el aviso CP-046 («opción elegida en A, coste propio en B»), que no es exacto cuando la opción no tiene coste propio. Es solo auditoría.
4. **Un objetivo que será coste:** en #233 la propia Miguel Grau puede ser el objetivo de «Destruir una carta de coste 2 o menos» y luego se baraja como coste; el Paso E lo omite (copia nueva). Caso raro, no tratado.

## Verificación final

`run_all` 128/128 suites (tras corregir la expectativa de #134 en `test_cartas_A1.py`, repetido completo); `test_costes` 194 aserciones; unittest de criterios y trazabilidad; validador (121 filas, 87 enlaces) y `--self-test`; `py_compile`; `auditar_partidas` sin hallazgos; `generar_reimpresiones --check` OK.
