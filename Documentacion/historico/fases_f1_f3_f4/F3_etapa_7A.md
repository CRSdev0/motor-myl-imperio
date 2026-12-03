# F3 etapa 7A: conversión temporal y su expiración

Sin commits. Criterios: ECL-008 D4/D5 y P1 (`F3_adopciones.md`, que manda), ECL-013 (silencio), ECL-014 (momentos por defecto), ECL-022. CP nuevo: **CP-074** (expiración de una conversión: recuperar tipo y zona). Último CP usado: CP-074.

## Alcance y cambios

- **Verbo `convertir` (`efectos.py`):** `duracion` admite `permanente` (por defecto), `fin_de_turno` («por el turno», expira en el paso c de la Fase Final) y `proximo_turno` («hasta tu próximo turno», expira al comenzar el siguiente turno de quien controla el efecto). Cualquier otra duración se rechaza (`ErrorDeEfecto`). El silencio de `sin_habilidad` comparte la expiración de la conversión.
- **Expiración (`state.py`):** `expirar_efectos_fin_turno` y `expirar_efectos_comienzo_turno` usan el nuevo `_expirar_efectos`: tras quitar los efectos vencidos, si el tipo efectivo de una carta EN JUEGO cambia, `_reubicar_tras_expirar_conversion` la lleva a la zona de su controlador que corresponde a su tipo recuperado cuando su zona actual no lo admite (CP-071 en sentido inverso: sin ETB ni salida, conserva `turno_entrada_juego`), envía al Cementerio las Armas de un Aliado que deja de serlo, registra `conversion_expira` y emite CP-074 (solo auditoría). Tipo, Fuerza y caja de texto se recuperan solos al desaparecer el efecto (los `fuerza_mod` se conservaron).
- **Cambio de copia:** ya cubierto por ECL-008 P1 (la purga en `_renovar_identidad_copia`); se añadieron pruebas.
- No se modificó `completo_carta` ni `datos/programas/`.

## Selección de cartas

Texto leído en `myl_vigilantes.sqlite`. Ninguna de las ocho cartas es una conversión temporal sin más; la parte temporal de #151/#152 se prueba en el motor con sus definiciones reales, pero no se conectan:

| Carta | Cláusula de conversión | Destino |
|---|---|---|
| #151 Azi Demoniaco | Aliado a Oro hasta tu próximo turno, con habilidad concedida, a Oro Pagado | Parte temporal probada aquí; habilidad concedida: **7B**. Sin conectar |
| #152 Azi del Abismo | ídem, con habilidad que reduce el daño al Castillo | ídem (7B). Sin conectar |
| #288 Lucha Celestial, #289 Los Olvidados | Convierte y concede habilidad (permanente) | 7B (7C para «cuando se resuelva» de #289) |
| #275 Aniquilar Titanes, #263 Serafurgia | Conversión permanente, de la carta que resuelve o de un objetivo, a Oro sin habilidad | 7C / permanente ya soportada (otras cláusulas pendientes) |
| #087 Abel | No convierte: sobrecoste de «Convertir o Barajar Aliados Héroe» | Coste impuesto por otra carta (hueco anotado en el traspaso, §2.6) |
| #136 Fin de Travesía | Baraja cartas ya convertidas; no convierte | Prevenir (etapa 8) y filtro por conversión |
| #143 Puerta del Firmamento (no en la lista) | Temporal «por el turno» con Furia y Fuerza = coste | 7B (palabra clave concedida) |

Ninguna carta pasa a `completo_carta: true` en 7A.

## Pruebas

`tests/test_convertir_temporal.py` (17), registrada en `tests/run_all.py`: duración en el verbo y rechazo de duraciones desconocidas; fin de turno y próximo turno (sin expirar antes, beneficiario correcto); #151 (Oro Pagado, vuelve a Línea de Defensa) y #152 (Fuerza impresa más bonos); silencio asociado; Oro a Aliado y Armas al expirar; flujo real `_concluir_efectos_de_turno` + `_avanzar_turno`; conversión permanente subyacente; sin cambio de tipo no reubica ni avisa; la permanente no expira; purga al salir del juego; fuera del juego no se reubica; CP-074 solo auditoría y ausente de las vistas.

`tests/test_convertir.py`: la prueba «solo permanente» pasa a comprobar que se rechaza una duración desconocida.

**Roja:** antes del cambio 15 de las 17 pruebas fallaban (`ErrorDeEfecto`: «convertir solo admite duracion permanente»); las dos restantes (la permanente no expira, la purga ya existente) pasaban por ser comportamiento previo.

## Resultados

- `python tests/run_all.py`: **139/139** suites (138 previas más `convertir_temporal`), 738,7 s, ejecutado una vez al final sin cambios posteriores.
- `tests/test_costes.py` OK; `unittest` de criterios y trazabilidad: 68 OK; validador (131 filas, 99 enlaces) y `--self-test` OK; `py_compile` de los archivos tocados OK; `tools/auditar_partidas.py` sin hallazgos; `tools/generar_reimpresiones.py --check` OK.
- Huellas de referencia: sin cambios, no se regeneró nada. Documentación de CP-074 actualizada (ficha, matriz, plan de trazabilidad, registro de eventos, README, índice ECL y `CONTEXTO_AGENTES.md`; constantes del validador 131 filas y 99 enlaces).

## DUDAS (sin decidir; conservador aplicado)

1. **Expiración en pleno combate.** Con los momentos actuales (paso c de la Fase Final y comienzo del turno) nunca ocurre durante la Batalla, por lo que no se modeló ni se llama a la retirada de combate de CP-073. Si una duración condicional o un efecto futuro la hiciera expirar en combate, no hay regla adoptada.
2. **Zona ya no admitida.** Al recuperar el tipo la carta va a la zona de su tipo bajo el control del controlador actual, sin comprobar límites de copias ni «Única» (coherente con ECL-022 Q5). No hay dictamen sobre qué ocurre si el tipo recuperado no puede estar en juego (p. ej. una Única duplicada).
3. **Duración condicional («mientras se cumpla una condición»).** Ninguna de las cartas elegidas la usa; no se implementó.
4. **Reinicio de «una vez por turno».** La reubicación al expirar renueva `identidad_copia` y reinicia los usos por turno (D3, igual que al convertir). No hay dictamen específico para la expiración.
5. **Orden de expiración.** Si en el mismo instante vencen varias cartas, se reubican en el orden de recorrido de las zonas, sin ordenar por antigüedad; no hay disparadas implicadas.

> **Nota (2026-10-18):** las dudas de este registro quedaron resueltas por ECL-023 (adopción en `F3_adopciones.md`); aplicación y pruebas en [F3_ecl023.md](F3_ecl023.md).
