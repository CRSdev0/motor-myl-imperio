# Traspaso Deep Seek — Edición Libertadores

**Fecha del traspaso:** 2026-11-27  
**Carpeta:** `Traspaso New/`  
**Plan copiado en esta carpeta:** `LIBERTADORES_PLAN_IMPLEMENTACION.md`

---

## 1. Objetivo

Implementar en el motor MyL las **256 fichas de la edición Libertadores**,
con una prueba por cláusula, hasta que el manifiesto acredite:

- 256 cartas completas.
- 0 parciales.
- 0 pendientes.
- 0 cartas completas sin prueba por cláusula.
- 0 textos divergentes.
- L3 y L4 verdes.

La L4 es obligatoria antes de cualquier commit porque se han tocado
`myl/engine/*`.

---

## 2. Estado real en el momento del traspaso

### 2.1 Cifras verificadas

La última ejecución del manifiesto dio:

```text
Libertadores: 256 cartas | completas 224 | parciales 0 | pendientes 32
Clausulas: 479 | tests: 765 | completas sin test por clausula: 0
Textos divergentes: 0 | Manifiesto al dia
```

Interpretación:

- **224 cartas completas.**
- **0 parciales.**
- **32 pendientes** (además de la parcial).
- **479 cláusulas** registradas.
- **765 pruebas** registradas.
- Ninguna carta marcada como completa carece de prueba por cláusula.

### 2.2 Verificación técnica

- Perfil `libertadores`: **117/117 suites**, pared 3,9 s, EXIT=0.
- L3 con **224 completas**: **583/583 suites**, pared 435,1 s, EXIT=0.
- **La L4 completa nunca se ha ejecutado.**
- No hay commits nuevos: todo el trabajo de la edición sigue sin commitear.
- Los cambios locales del usuario se han conservado
  (borrados de documentación antigua y carpetas de resoluciones).

### 2.3 Dónde está cada cosa

- Catálogo y estado de las 256 cartas:
  `datos/programas_libertadores/libertadores.json`
- Helpers de partida y colocación:
  `tests/plantilla_libertadores.py`
- Suites por lote:
  `tests/test_lote_libertadores_01.py` … `tests/test_lote_libertadores_112.py`
- Registro de suites:
  `tests/run_all.py`
- Manifiesto:
  `tools/manifiesto_cobertura_libertadores.py`
  → `Documentacion/jugabilidad/LIBERTADORES_COBERTURA.json` y `.md`
- Estado y verificación por lote:
  `Documentacion/EDICION_LIBERTADORES_TERRENO.md`
- Objetivo operativo:
  `Documentacion/goals/GOAL_EDICION_LIBERTADORES.md`
- Plan:
  `Documentacion/jugabilidad/LIBERTADORES_PLAN_IMPLEMENTACION.md`
  (copiado también en esta carpeta)
- Decisiones por lote y cambios de motor:
  `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_08_10.md`
- Registro de traspaso general:
  `Documentacion/TRASPASO_ARQUITECTO.md`

---

## 3. En qué se está trabajando ahora

### 3.1 Último lote cerrado: 116

Se acaba de cerrar **2215 Danza Celestial** y con ella la última parcial:

- Al jugarlo se destierra.
- Modo 1: Baraja hasta cuatro cartas del Cementerio y Roba tres.
- Modo 2: Destierra una carta propia sin habilidad de la mesa y juégala
  desde el Destierro reduciendo su coste en 1, mínimo 0.

Suite: `tests/test_lote_libertadores_116.py` (**5/5**).

Cambios de motor asociados:

- `desterrar` admite `deja_referencia`; deja las copias movidas para que
  `jugar_mostradas` juegue ESA misma carta desde el Destierro.
- El validador de `resolucion_talisman` permite `zonas` y
  `deja_referencia` junto al objetivo de `desterrar`.
- Interpretación: «sin habilidad» se lee por estado efectivo
  (`sin_habilidad_no_oro`), habilitado por conversión o silencio previos;
  el catálogo impreso no tiene cartas sin habilidad. Se exige propiedad,
  no solo control.

### 3.2 Siguiente paso inmediato

La L3 con 224 completas ya está ejecutada y anotada:
**583/583 suites**, pared 435,1 s, EXIT=0.
El siguiente paso es continuar con las 32 cartas pendientes y volver a
ejecutar L3 al cerrar el bloque. La L4 sigue pendiente antes de cualquier
commit.

### 3.3 Prioridad sugerida para seguir

No todas las pendientes tienen el mismo coste. Las más abordables con las
primitivas actuales o con una extensión pequeña son:

| Prioridad | Carta | Qué falta / idea |
|---|---|---|
| Bloqueada | 2045 Carcancho | La rama «Descartar uno de tus Aliados» necesita una ranura de Mano propia, que el motor no admite como objetivo (zonas privadas). La rama Destruir y la comparación de Fuerza sí están preparadas, pero falta la alternativa. |
| Media | 2085 Gigantes de la Frontera | Reducción de 2 Oros mostrando dos Armas/Tótems de Mano y/o Cementerio; ETB de Barajar rival + Robar 3; aura a Aliados de coste ≥ 3 (+1 Fuerza, Indestructible, Indesterrable). |
| Media | 2018 Camahueto | Mostrar hasta tres Aliados de distinto coste y repartir uno a Mano y otro a Cementerio. La parte de “mostrar hasta tres” puede requerir un reparto de destinos. |
| Media | 2229 Haka Pei | El disparador de salida juega el Talismán, pero falta un gancho de zona final para desterrarlo solo en la jugada disparada. |
| Bloqueada | 2165 Peral Encantado | No hay Oros sin habilidad impresa y no hay efectos que silencien Oros en el Castillo. |
| Bloqueada | 2049 Casimiro | Falta seguimiento de “usaste ese Oro” para la última cláusula; la conversión de dos cartas de Cementerio/tope de Castillo también requiere una primitiva de selección combinada. |
| Bloqueada | 2052 Pihuchén | Peaje global para “poner Aliados de coste 2 o menos en juego” que alcance tanto jugar como efectos, con escape de Desterrar dos del tope. |
| Bloqueada | 2053 Amaru | “Tus Aliados de coste 3 o más ganan la habilidad” requiere conceder una activada a otras cartas. |

Antes de marcar una carta como completa hay que decidir si la aproximación
es fiel o si debe quedarse pendiente. **No se marca completa una carta con
una cláusula falseada.**

---

## 4. Forma de trabajar

### 4.1 Reglas de gobernanza

1. **No se modifica `CardDb` ni los textos impresos.**
2. **No se amplía el catálogo** ni se cambia `completo_carta` sin
   instrucción explícita.
3. **No se revierten cambios ajenos.** Antes de un cambio estructural se
   explica qué se va a cambiar y por qué.
4. Se distingue siempre:
   - texto literal del DAR;
   - criterio interpretativo del usuario/especialista.
   Los criterios interpretativos se documentan como tales, sin atribuirles
   verificación oficial.
5. **Mazo Soporte fuera de alcance.**
6. No se hacen commits salvo petición explícita. La L4 es obligatoria antes
   de commitear cambios de núcleo.

### 4.2 Flujo por lote

1. **Elegir una carta pendiente.**
2. **Leer su texto impreso** y compararlo con las primitivas existentes:
   - `myl/engine/efectos.py`
   - `myl/engine/game.py`
   - `myl/engine/continuas.py`
   - `myl/engine/costes.py`
   - `myl/engine/filtros.py`
   - `myl/engine/condiciones.py`
   - `datos/programas_libertadores/libertadores.json`
3. **Reutilizar** programas de cartas similares antes de inventar.
4. **Implementar el JSON** en `libertadores.json`:
   - `programa`, `activadas`, `continuas`, `restricciones`,
     `resolucion_talisman`, `coste_propio`, `limites`, etc.
5. **Crear la suite** `tests/test_lote_libertadores_NNN.py` con:
   - una prueba por cláusula (válida, inválida y límite cuando aplique);
   - prueba de configuración/contrato;
   - smoke de la carta.
6. **Registrar la suite** en `tests/run_all.py`.
7. **Regenerar el manifiesto**:

   ```text
   python tools/manifiesto_cobertura_libertadores.py
   python tools/manifiesto_cobertura_libertadores.py --check-actualizado
   ```

8. **Ejecutar**:
   - suite del lote;
   - `test_programas`;
   - `test_catalogo_fragmentos`;
   - `test_libertadores_cobertura`;
   - `test_costes` si el cambio toca costes o sus dependencias;
   - perfil `libertadores`.
9. **L3 al cerrar el lote**:

   ```text
   python tests/run_all.py --perfil lote --jobs 6
   ```

10. **L4 antes de commit** si se tocó `myl/engine/*`:

    ```text
    python tests/run_all.py --perfil completo --jobs 10
    ```

11. **Documentar**:
    - `EDICION_LIBERTADORES_TERRENO.md`;
    - `GOAL_EDICION_LIBERTADORES.md`;
    - `LIBERTADORES_PLAN_IMPLEMENTACION.md`;
    - `LIBERTADORES_DECISIONES_LOTE_08_10.md`;
    - `TRASPASO_ARQUITECTO.md`.

### 4.3 Cambios de motor

Cuando una carta necesita una primitiva nueva:

1. Se hace el cambio **mínimo y localizado**.
2. Se documenta en la sección de decisiones del lote.
3. Se añade o ajusta una prueba dirigida.
4. Se ejecuta `test_costes` si afecta a costes.
5. Se ejecuta L3 después del cambio.
6. La L4 sigue siendo obligatoria antes de commit.

Los cambios de motor acumulados en esta edición incluyen, entre otros:

- orígenes combinados de búsqueda Castillo + Cementerio;
- `suma_coste_max` en búsqueda y `min/max` coherentes;
- `regla_global_batalla` con `duracion: "fin_resolucion"`;
- `reduccion_por_descarte` con `por_carta`;
- `reduccion_por_destruir` con `n`;
- evento `robo` con `fuente_tipo`;
- despacho de observadores `movida` de otra carta;
- condición `ataca_solo`;
- `duplicar_fuerza` y `destruir` con referencias/fuente.

### 4.4 Criterio ante bloqueos

Si una cláusula no se puede implementar con fidelidad:

- **No se marca la carta como completa.**
- Se deja `completo: false`, `completo_carta: false`.
- Se escribe en `pendiente` exactamente qué falta y por qué.
- Se documenta la decisión.
- Se sigue con otra carta.

Ejemplos actuales:

- **2215 Danza Celestial:** no hay cartas sin habilidad en la edición.
- **2165 Peral Encantado:** no hay Oros sin habilidad impresa.
- **2229 Haka Pei:** falta el destierro posterior a una jugada disparada.
- **2049 Casimiro:** falta el seguimiento de “usaste ese Oro”.

### 4.5 Estilo de verificación

Cada cierre debe aportar evidencia textual:

- salida del manifiesto;
- resultado de la suite del lote;
- resultado del perfil `libertadores`;
- resultado de L3/L4;
- resultado de `test_costes` cuando aplique.

No se acepta “debería funcionar”: se muestran comandos y resultados.

---

## 5. Riesgos y avisos para quien continúe

1. **La L4 nunca se ha ejecutado.** Es el riesgo principal antes de
   commitear.
2. **Hay cambios de núcleo acumulados** de muchos lotes. La L3 ha ido
   verde, pero la L4 es la validación exigida.
3. **No confundir “completo” con “aproximado”.** Si una aproximación
   cambia una regla, la carta no debe marcarse completa.
4. **No tocar los catálogos de Ángeles y Demonios ni Drácula.**
5. **No reordenar el Castillo** al resolver `botar`; usar `list(p.castillo)`
   en aserciones.
6. **No comparar `p.castillo == [...]`**: es un `deque`.
7. **El manifiesto debe regenerarse** después de cada cambio de estado.
8. **Las suites nuevas deben registrarse en `run_all.py`** o el perfil no
   las ejecutará.

---

## 6. Comandos útiles

```text
python tools/manifiesto_cobertura_libertadores.py
python tools/manifiesto_cobertura_libertadores.py --check-actualizado

python -B -m unittest tests.test_lote_libertadores_NNN
python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos
python -B tests/test_costes.py

python tests/run_all.py --perfil libertadores --jobs 6
python tests/run_all.py --perfil lote --jobs 6
python tests/run_all.py --perfil completo --jobs 10
```

---

## 7. Resumen para retomar

- **Estado:** 224 completas, 0 parciales, 32 pendientes.
- **Manifiesto:** 479 cláusulas, 765 pruebas, 0 completas sin prueba.
- **Perfil:** 117/117 suites.
- **Última L3:** 583/583 con 224 completas (pared 435,1 s).
- **Pendiente inmediato:** continuar con las 32 pendientes.
- **L4:** nunca ejecutada; obligatoria antes de commit.
- **Siguiente carta recomendada:** 2085 Gigantes de la Frontera o 2052
  Pihuchén, tras decidir la primitiva mínima necesaria.
- **Regla de oro:** no marcar completa una carta cuya cláusula no esté
  implementada y probada con fidelidad.
