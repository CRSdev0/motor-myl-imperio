# Rendimiento de las suites (punto 4 de la cola del traspaso)

**Medición previa** (`run_all`, 130 suites, 1371 s; parte inflada por trabajo en paralelo): `regresion` 1052 s, `robustez_f1` 124 s, `determinismo_hashseed` 28 s, `fuzz` 25 s, `paso_d` 14 s. `auditar_partidas` (600 partidas): 2 m 44 s. El perfil (`cProfile`, 25 partidas) mostró que `acciones_legales` consumía el 70 % y que dentro dominaban `continuas._estado_silencio` (recalculado ~240 000 veces), `auras_de` y `exhumables` (evaluaba `keywords_con_auras` por cada carta del Cementerio).

**Cambios (sin efecto observable)**
1. `Game.acciones_legales` pasa a ser un envoltorio que crea `game._memo_consulta` y lo destruye al salir (`finally`); la lógica anterior está en `_acciones_legales_impl`. Dentro de la consulta el estado no cambia, así que `continuas._estado_silencio` y `continuas.auras_de` memorizan su resultado en ese dict. No hay caché persistente: no hay invalidación que olvidar. Con silencio hipotético activo (cálculo anidado) no se lee ni se escribe el memo. `auras_de` no memoriza si calcularlas registró algún evento (log idéntico).
2. `Game._tiene_exhumar`: las auras solo conceden o quitan Furia, Imbloqueable, Indestructible e Indesterrable (`_bit_keyword`), nunca Exhumar; si la carta no tiene Exhumar propio (`keywords_efectivas(ignorar_silencio=True)`) se devuelve False sin evaluar auras ni silencio. Si lo tiene, se sigue evaluando como antes.

**Resultado** (`run_all`, 131/131 con la suite nueva): 695 s. Top 5 antes/después: `regresion` 1052/514 s, `robustez_f1` 124/36 s, `determinismo_hashseed` 28/17 s, `fuzz` 25/25 s, `paso_d` 14/10 s. `auditar_partidas`: 164/80 s, con cobertura y hallazgos idénticos (15133 jugadas, 86613 movimientos, sin hallazgos). `tests/paso_d_referencia.json` y las demás huellas no se regeneraron y siguen coincidiendo.

**Prueba**: `tests/test_rendimiento_cache.py` (registrada como `rendimiento_cache`): el memo no sobrevive a la llamada ni a una excepción; tras mover, silenciar y expirar al fin de turno, `acciones_legales` coincide con `_acciones_legales_impl` sin memo y `silenciada`/`fuerza_efectiva` ven el cambio; Exhumar respeta el silencio.

**Pendiente posible** (no hecho para no arriesgar equivalencia): `aplicar` recalcula silencio sin memo (muta el estado entre consultas); `game._estado_destierro` hace `inst in lista` con `__eq__` de dataclass (~10 % de `regresion`); `modcoste._fuentes`.
