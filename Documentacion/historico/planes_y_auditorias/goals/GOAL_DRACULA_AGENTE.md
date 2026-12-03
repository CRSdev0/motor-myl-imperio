# GOAL — Implementar las cartas de Drácula

**Rol:** implementador del motor MyL.  
**Objetivo:** implementar en Python las 240 cartas de la edición Drácula, por
lotes de 8–10, sin tocar el catálogo de Ángeles y Demonios ni las reglas
existentes.

## Estado de partida

- Rama `edicion-dracula`, commit `1192162`.
- Base separada `myl_dracula.sqlite`: 240 cartas, edición 167, números
  **1001..1240**.
- Catálogo `datos/programas_dracula/dracula.json`: 240 entradas, **0
  programas, 0 completas**.
- Catálogo común: `datos/programas_dracula/_comun.json`.
- Helpers: `tests/plantilla_dracula.py`.
- Tests de terreno y cobertura: `tests/test_dracula_terreno.py`,
  `tests/test_dracula_cobertura.py`.
- Perfil rápido: `python tests/run_all.py --perfil nuevo --jobs 6`.
- Manifiesto: `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`.
- Referencia de datos: `Documentacion/EDICION_DRACULA_TERRENO.md`.

**No ejecutes `tools/importar_dracula.py`**: regenera `dracula.json` y
sobrescribiría los programas implementados.

## Regla de oro: subagente especialista

Antes de resolver una **ambigüedad de reglas, timing, objetivo, coste,
interacción o texto**, despliega un subagente con el rol **“especialista”**
(usa el subagente general con un prompt de especialista). No implementes una
interpretación dudosa sin consultarlo.

Prompt mínimo para el especialista:

```text
Actúa como especialista en reglas de MyL y en el DAR. No implementes código.
Carta: #NNNN — NOMBRE
Texto literal: «...»
Pregunta concreta: ...
Contexto del motor: primitivas disponibles, cartas relacionadas y tests.
Opciones: A) ... B) ...
Devuelve: interpretación recomendada, fundamento (texto/DAR), confianza
(alta/media/baja), riesgos, prueba mínima y si debe quedar pendiente.
```

### Criterio conservador

Si el especialista no es concluyente, o no puedes consultarlo, toma la decisión
**más probable y conservadora**:

1. **Texto literal primero.** No añadas cláusulas, costes, objetivos ni
   restricciones que no estén escritos.
2. **No inventes primitivas.** Si falta una capacidad del motor, deja la carta
   en `completo_carta: false` con un `pendiente` exacto y repórtalo.
3. **Mínimo cambio.** Elige la interpretación que menos afecte a otras cartas y
   que preserve el comportamiento actual.
4. **Opcional sigue siendo opcional.** “Puedes” no se convierte en obligatorio;
   si el motor no soporta la elección, no lo fuerces.
5. **Ante la duda, no cierres.** Es preferible una carta parcial y bien probada
   que una completa con una regla inventada.

Registra cada consulta y decisión en
`Documentacion/jugabilidad/DRACULA_DECISIONES.md`:

```text
#NNNN — pregunta — texto literal — respuesta del especialista —
decisión — confianza — tests — fecha
```

Indica que es **criterio del subagente especialista**, no verificación oficial
del DAR.

## Flujo por carta

1. Lee la entrada del catálogo y el texto impreso.
2. Descompón el texto en cláusulas numeradas.
3. Comprueba si el motor ya tiene las primitivas y verbos necesarios.
4. Si hay duda, consulta al especialista y aplica el criterio conservador.
5. Implementa en `datos/programas_dracula/dracula.json`:
   `programa`, `activadas`, `continuas`, `restricciones`,
   `resolucion_talisman`, `coste_propio`, `limites`, etc.
6. Añade un test por cláusula en `tests/test_lote_dracula_XX.py`:
   `test_cNNNN_<clausula>_valido`, `_invalido` y `_limite` cuando aplique.
7. Actualiza `completo_carta`/`completo` **solo** si todas las cláusulas están
   implementadas y probadas. Si no, deja `pendiente` exacto.
8. Regenera el manifiesto:
   `python tools/manifiesto_cobertura_dracula.py`.
9. Ejecuta las pruebas del lote y la suite de la edición.
10. Cierra el lote con un commit y un breve informe.

## Lote 0 sugerido (calibración, 8 cartas)

Empieza por estas cartas cortas, que cubren Talismán, Aliado con ETB y Arma:

| # | Carta | Texto | Por qué |
|---:|---|---|---|
| 1164 | Llamar a la Manada | Única. Roba tres cartas de tu Castillo. | Robar + Única |
| 1159 | Bola de Fuego | Destruye una carta en juego que no sea un Oro. | Destruir con filtro |
| 1165 | Guillotín | Única. Busca una carta en tu Castillo y ponla en tu mano. | Buscar + mover |
| 1149 | Sir Persival | Cuando entra en juego, Baraja un Aliado oponente en juego. | ETB + Barajar |
| 1154 | Dragón de Magma | Cuando entra en juego, Destruye un Aliado oponente en juego. | ETB + Destruir |
| 1161 | Favor de la Corte | Sube una carta oponente en juego que no sea Oro a la Mano de su dueño. | Subir + control |
| 1158 | Draco Conjurador | Cuando entra en juego, puedes buscar un Oro en tu Castillo y ponerlo en tu Mano. | ETB opcional + buscar |
| 1162 | Espada Larga | El portador gana 1 de Fuerza. Cuando entra en juego, Roba dos cartas de tu Castillo. | Arma + ETB |

Si alguna resulta más compleja de lo previsto, sustitúyela por otra de texto
similar y documenta el cambio.

## Cierre de lote

```text
python -B -m unittest tests.test_lote_dracula_XX.py
python -B -m unittest tests.test_dracula_terreno tests.test_dracula_cobertura
python tools/manifiesto_cobertura_dracula.py --check-actualizado
python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
```

- **L3** al cerrar cada bloque de ~50 cartas.
- **L4** solo si el lote toca `myl/engine/*` o cierra una pieza.
- No hay `skip` silenciosos ni tests retirados.
- No se modifican `myl_vigilantes.sqlite`, `datos/programas/` ni las 302
  cartas de Ángeles y Demonios.

## Criterio de “carta terminada”

- Todas sus cláusulas tienen al menos un test `test_cNNNN_*`.
- Los tests válido, inválido y límite pasan.
- `completo_carta: true` refleja la realidad.
- El manifiesto está actualizado.
- La suite del lote y `--perfil nuevo` están verdes.
- Cualquier duda está registrada en `DRACULA_DECISIONES.md`.

## Entregables por lote

- Programas y declaraciones de las cartas del lote.
- `tests/test_lote_dracula_XX.py` registrado en `tests/run_all.py`.
- Manifiesto regenerado.
- Informe breve: cartas, cláusulas, tests, pendientes, ambigüedades y tiempos.
- Commit del lote.
