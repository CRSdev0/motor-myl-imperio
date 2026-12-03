# C.5A — Cierre técnico de C2-D1 y contrato C1-57

**Estado:** implementado y verificado.

**Alcance:** C2-D1 (ganancia puntual de Indestructible, protección directa,
sustitución y concesión continua) y pruebas persistentes de C1-57.

## 1. C2-D1

### Ganancia de habilidad

`conceder_estado` incorpora el parámetro booleano `gana_habilidad`. Solo cuando
es `true` consulta `continuas.prohibe_ganar_habilidades`. #238 Brujas de Belial
lo declara para su cláusula «gana Indestructible». Si la ganancia está prohibida,
no se concede y no se almacena el estado temporal.

### Protección directa

Una protección como «no puede ser destruido» se representa con una restricción
`ser_destruido` (C2-P1), no con `gana_habilidad`. El nuevo parámetro no bloquea
esas protecciones. La prueba `test_proteccion_directa_no_es_ganancia_de_habilidad`
comprueba que no se registra una ganancia ficticia.

### Sustitución de habilidad

«Cambia su habilidad por Indestructible» se modela con
`convertir(sin_habilidad=true, habilidad={keywords:[...]})`, no con
`perder_habilidad` seguido de `conceder_estado`. #085 Cam se ha convertido a esa
forma atómica. Si el objetivo no puede ganar habilidades, `_convertir_cartas`
omite la conversión completa: conserva su caja anterior, no se silencia y no se
fija su Fuerza por esa vía. La misma protección cubre #137 Corromper.

### Concesión continua

Las auras continuas siguen suspendiéndose y reanudándose mediante
`continuas.keywords_con_auras` y `prohibe_ganar_habilidades`; no se ha cambiado
esa ruta.

## 2. C1-57

No se modificó el motor de control de Armas. Se añadieron pruebas persistentes
del contrato aceptado:

- el Aliado cambia de controlador;
- el Arma restringida no lo acompaña;
- el Arma va al Cementerio de su dueño con razón `arma_sin_portador_control`;
- se conserva `controlador_previo` para la salida;
- la salida se dispara una vez y no se genera un evento de destrucción;
- en un intercambio de dos Aliados válidos, la caída del Arma anexada no invalida
  el intercambio;
- si el Arma restringida es una de las dos cartas cuyo intercambio se exige, el
  intercambio es ilegal y no se realiza parcialmente.

## 3. Pruebas

- `tests/test_c5a_lote.py`: 9/9.
- Suites dirigidas de C2/C1, Armas, control, APNAP, #085 y #238: OK.
- L3: `python tests/run_all.py --perfil lote --jobs 6` → **311/311 suites**,
  1439,2 s.
- L4: `python tests/run_all.py --perfil completo --jobs 10` → **312/312 suites**,
  3632,4 s.

`test_salida_apnap` se ejecutó directamente como script por el problema de
importación documentado; 11/11 OK.

## 4. Fuera de alcance

No se implementó C4-D3, no se modificaron #0091, #0092 ni #0021/#0040, y no se
alteraron los movimientos documentales del usuario.
