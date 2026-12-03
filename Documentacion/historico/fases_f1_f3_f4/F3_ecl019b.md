# F3 — Complemento de ECL-019 y modo elegido en el Paso A (2026-10-12)

Adopción: «Complemento de ECL-019» al final de [F3_adopciones](F3_adopciones.md) (director; recomendación del dictamen ECL-019 no marcada para el usuario). Base: [F3_ecl019](F3_ecl019.md) y [F3_u1_objetivos](F3_u1_objetivos.md). Ficha: [CP-060](../criterios_provisionales/CP-060_disparada_sin_objetivo_legal_no_se_utiliza/caso.md) (ampliada; sin CP nuevo, el conteo sigue en 121).

## Alcance y cambios

1. **Complemento (a): la opcional inútil no se ofrece.** `Game._preparar_declaracion_bloque` (coordinador APNAP) filtra, antes de abrir la declaración opcional, las tareas opcionales que `Game._disparada_no_utilizable` declara no utilizables. Para cada una registra el evento `disparada_no_utilizada` y el aviso CP-060 (solo auditoría) y la anota en `descartadas` (`no_declarable`); no se marca como usada. Solo se ejecuta en el coordinador, nunca desde `acciones_legales()` (pura: probado con `foto`). Las obligatorias siguen comprobándose en `_disparar`.
2. **Complemento (b): umbral del 0 % en disparadas.** `_disparada_no_utilizable` (antes `_disparada_sin_objetivo_legal`, PURA) devuelve el motivo: `sin_objetivos` (ranura obligatoria en juego sin candidatas) o `sin_efecto` (`_umbral_declaracion`: ninguna parte con efecto real). Se aplica a toda disparada con programa de pasos reconocibles, con o sin `objetivos_declaracion`; el pago del coste no cuenta como efecto. Mismo tratamiento que CP-060: sin Paso D, sin resto, sin pago ni uso.
3. **Modo en el Paso A (ECL-012 Q7) para disparadas.** Nuevo formato `modos_declaracion` en la entrada de una disparada: lista (≥ 2) de `{id, objetivos_declaracion?, pasos}`; no admite `coste`, `op`/`pasos` ni `objetivos_declaracion` en la entrada (falla cerrado con `GameError` al registrarse). `efectos.programa_con_modos` antepone `declarar_objetivos_habilidad` con los modos (elección OPCION pública `habilidad_modo:…`, reanudada con `modo` como `elegir_entre`; con un solo modo ofrecible no se pregunta), después va el Paso D y el Paso E ejecuta solo `modo_declarado` (los pasos del modo elegido, con sus `ref` ya enlazados). Un modo es ofrecible si `_ranuras_satisfacibles` y el umbral del 0 % lo permiten (`Game._modo_ofrecible`, pura); si ninguno lo es, la disparada no se utiliza. Para las activadas ya existía `opciones` (Semyazza).
4. **Cartas migradas.**
   - **#032 Cain** (`A2_barajar.json`): dos modos, `barajar_una` (ranura «hasta una», `minimo` 0, `coste_2_o_menos`, cualquier jugador) y `robar_dos`. Sustituye a las tres opciones `barajar_una`/`barajar_ninguna`/`robar_dos` de `elegir_entre` (elegir 0 objetivos equivale a «ninguna»). Sigue `completo_carta: false` (falta la activada de daño de combate).
   - **#246 Arcanistas** (`oleada1_costes.json`): la activada pasa a `opciones` (`barajar_no_oro` con objetivo en el Paso A, `buscar_a_mano`) con el Descartar como coste común. Sí cabe en `_expandir_opciones_activada`: la restricción es solo «coste en la activada Y en la opción», y aquí el coste es común. Índices de activación: 0 = barajar, 1 = buscar; el objetivo se elige antes de pagar el Descartar. Sigue parcial (falta el ETB).

## Pruebas

- Nueva suite `tests/test_ecl019b.py` (18 tests, registrada en `run_all`): (a) 4, (b) 6, modo en el Paso A 8 (modo antes del Paso D y del efecto, otro modo sin tocar objetivos, modo sin objetivo no se ofrece, ningún modo ofrecible, «hasta» sigue ofrecido y admite cero, modal opcional, formato inválido).
- Reescritos por el nuevo contrato: `tests/test_cartas_A2.py` (Cain: modo y objetivo públicos en A, «hasta» con cero), `tests/test_cartas_oleada1_costes.py` (`Arcanistas246`: índices por opción, objetivo antes del coste), `test_c124_etb_sin_objetivo_legal_no_se_utiliza` (ya no hay declaración que pulsar) y el fixture de `test_c124_salida_declaracion_la_hace_quien_la_controlaba` (necesita un objetivo legal, si no la opcional ni se ofrece).
- Fixture ajustado por (b): `tests/test_buscar_jugar.py::test_disparador_de_jugada_sin_coste_suspende_antes_de_entrada` usaba un ETB `robar 0` (ahora no se utiliza); pasa a `robar 1` con un Oro más en el Castillo.
- **Roja:** con el código previo `test_ecl019b` daba 12 fallos y 2 errores de 18 (los 4 restantes eran de control); Cain y Arcanistas se comprobaron en rojo retirando solo el cambio de datos.
- **Huellas:** `tests/paso_d_referencia.json` y similares no cambian (catálogo congelado `_comun` + `base.json`); no se regeneró ninguna.

## Dudas

1. **«Hasta» y el modo.** Un modo con ranura «hasta» y cero candidatas se sigue ofreciendo (elegir 0 cumple al 100 %, 08:292-293, coherente con `_umbral_declaracion`). Es lo conservador: conserva el «ninguna» que tenía Cain. Si el director prefiere que un modo «hasta» sin ninguna candidata no se ofrezca («sin efecto», ECL-012 Q7), basta cambiar `_modo_ofrecible`. En la práctica Cain (coste 2) es candidata de sí mismo.
2. **(a) con efecto nulo.** La opcional que supera el filtro de objetivos pero tiene 0 % de efecto (p. ej. `robar 0`) tampoco se ofrece; el complemento (a) solo habla de objetivos. Se extendió por coherencia con (b).
3. **Registro de la opcional filtrada.** Se emite `disparada_no_utilizada` + CP-060 aunque nadie llegue a decidir nada (es lo que hacía antes, tras aceptar la opcional); si se prefiere silencio, quitar la emisión en `_preparar_declaracion_bloque`.
4. **Modos con coste.** `modos_declaracion` no admite coste en la entrada (ningún caso del catálogo lo pide). Una disparada modal con coste requeriría decidir si el coste se paga antes o después del modo; hoy se rechaza al registrar.
5. **(b) en disparadas sin declaración.** Solo detecta los casos de 0 % ya reconocidos por `_umbral_declaracion` (objetivos inmunes y `robar`/`botar` con cantidad literal 0); las fórmulas, `si` y demás constructores cuentan como efectivos.

## Verificación final

`run_all` 130/130 suites (la primera pasada dio 129/130: `buscar_jugar` por el fixture de arriba; corregido y repetido completo); `test_costes` 194 aserciones; unittest de criterios y trazabilidad (68); validador (87 enlaces) y `--self-test`; `py_compile`; `auditar_partidas` sin hallazgos; `generar_reimpresiones --check` OK; `metricas_catalogo --estricto` OK.
