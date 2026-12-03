# Simulacion de 400 partidas con cartas compuestas

**Fecha:** 2026-11-25
**Herramienta:** `tools/simular_compuestas.py`
**Semillas:** 100000-100399 (400 partidas)
**Resultado final:** **400/400 partidas OK**, 360,16 s; turno medio 16,5;
turno maximo 30; 120 acciones medias por partida.

## Metodo

- Mazos de 50 cartas cargados con 48 definiciones de interaccion compleja
  (respuestas, Anular, eventos posteriores, replay, peajes, repartos,
  conversiones, busquedas y restricciones) y dos cartas de relleno.
- Bot que solo elige entre acciones legales, con RNG local por semilla.
- Resolucion de elecciones y `auto_avanzar` antes de cada accion.
- Invariantes tras cada accion: UID en una sola zona, ninguna carta
  `jugandose`, sin marcos/elecciones abiertos, Oro no negativo.
- Se registran excepciones, acciones ofrecidas y rechazadas, bloqueos, turnos,
  acciones y traza de las ultimas decisiones.

## Hallazgos

### 1. #1030: permiso perdido al reanudar objetivos

**Sintoma:** con `permitir_activar_fuera`, una habilidad activada desde
Cementerio/Destierro que abre una eleccion de objetivos consumia el permiso al
declarar; la reanudacion revalidaba sin permiso y rechazaba la activacion ya
ofrecida (`la fuente dejo de estar en una zona legal`).

**Correccion:** propagar `_permiso_fuera` por `_activar_habilidad`,
`_activar_habilidad_en_marco`, `_validar_contexto_activacion` y
`_evaluar_activacion`; el permiso ya consumido no se vuelve a cobrar al
reanudar.

**Regresion:** `tests/test_nucleo_1030_activar_fuera.py`.

### 2. Guardia Real: ataque al entrar

**Sintoma:** `acciones_legales` ofrecia atacar con Guardia Real recien jugado,
pero `_declarar_ataque` solo exceptuaba Furia y lanzaba GameError (DAR C1c).

**Correccion:** admitir tambien `es_ataque_al_entrar` en la excepcion de C1c.

**Regresion:** `tests/test_regresiones_simulacion_compuestas.py`.

### 3. Activacion ofrecida sin objetivo obligatorio

**Sintoma:** Hacha Danesa activada desde Cementerio por #1030 se ofrecia aunque
no habia Aliado rival legal; al abrir el Paso A fallaba con
`no hay candidatas legales para el objetivo obligatorio 'aliado'`.

**Correccion:** `_acciones_habilidad_activada` no ofrece la activacion si una
ranura obligatoria no tiene candidatas. La comprobacion normaliza zonas
(`en_juego` y alias) y rellena `de`/`filtro` para no alterar la declaracion
original.

**Regresion:** `tests/test_regresiones_simulacion_compuestas.py`.

## Regresiones y falsos positivos

- La primera version de la comprobacion de objetivos obligatorios produjo
  8 `KeyError: 'filtro'` en `acciones_legales` (segunda pasada 392/400). Fue una
  regresion de la correccion, no un defecto previo; se corrigio con
  `filtro=None` y `de="cualquiera"`.
- Un falso positivo del arnes: una carta quedaba `jugandose` cuando la partida
  ya habia terminado (`fin`). Se excluye ese caso de las invariantes; no es un
  fallo de motor.

## Resultado tras las correcciones

| Pasada | OK | Incidencias |
|---|---:|---|
| 1 (sin correcciones) | 396/400 | 3 defectos reales (4 excepciones) |
| 2 (correccion de objetivos) | 392/400 | 8 `KeyError: 'filtro'` de la propia correccion |
| 3 (final) | **400/400** | 0 |

No aparecio una ambiguedad de reglas nueva: los tres casos eran huecos de
implementacion frente a textos claros. Las decisiones interpretativas siguen
siendo las AMB ya registradas.

## Reproduccion

```powershell
python tools/simular_compuestas.py --partidas 400 --desde 100000
```

El JSON con estadisticas y trazas esta en
`Documentacion/jugabilidad/SIMULACION_COMPUESTAS_2026_11_25.json`.
