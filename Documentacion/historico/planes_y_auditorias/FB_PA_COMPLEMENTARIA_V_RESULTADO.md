# FB-PA complementaria — Resultado V1–V6

Fecha: 2026-11-11  
Estado del repositorio al iniciar: `HEAD = b8c575e` (`Corrige ARMAS-FINAL.2`).  
Estado del repositorio al cerrar: mismo `HEAD`; se añade la suite
`tests/test_fb_pa_complementaria_v.py`, una línea de registro en
`tests/run_all.py` y este informe. No se modifica el motor ni
`datos/programas/`.

## A. Resumen ejecutivo

- Se ejecutaron **20 sondas** del script complementario (V1–V6) y **1 sonda
  adicional** de coste real con #235: **21/21 PASS**.
- Se añadieron **23 pruebas persistentes** en
  `tests/test_fb_pa_complementaria_v.py`, registradas como suite
  `fb_pa_complementaria_v`.
- Suites dirigidas finales: **301/301 pruebas OK** (16,73 s), incluyendo la
  suite nueva, `armas_silencio_p1`, `portar_armas_ab`, `portar_armas_b5`,
  `arrastre_armas`, `control_ganar`, `cartas_oleada3_trigmov`,
  `cartas_F3_silenciar` y `silenciar`.
- `test_programas` + `test_catalogo_fragmentos`: **10/10 OK**.
- Regresión L3 (`--perfil lote --jobs 6`): **313/313 suites OK** en
  **1313,0 s**.
- No se confirmó ningún defecto de comportamiento. Las carencias detectadas
  son de **carta real inexistente** en Ángeles y Demonios, no de mecánica
  incorrecta.

## B. Tabla de los seis grupos

| Grupo | Resultado esperado | Resultado observado | Clasificación | Evidencia |
|---|---|---|---|---|
| **FB-PA-V1** | A protegido por su Arma; B no protegido por compartir controlador; la protección cesa si el Arma se silencia o sale. | El motor no tiene selector de restricción `portador`. Con `objetivo="aliado"` + `alcance="controlador"` protege a A y a B (sobre-amplio); con filtro `portando_arma` protege también a B si porta otra Arma. El cese al silenciar o retirar el Arma sí funciona. #224 real protege a todos tus Aliados. | `SIN CARTA REAL / NO SOPORTADO` (objetivo `portador`) + `COBERTURA PARCIAL` (cese) | `test_fb_pa_complementaria_v.py::FBPAV1ProteccionDelPortador` |
| **FB-PA-V2** | Capacidad propia 2; al perderla queda la última Arma y la anterior va al Cementerio de su dueño, sin destrucción. | Una continua propia con `ambito="solo_fuente"` concede capacidad 2; al silenciar al Aliado cae a 1; `_revalidar_armas` conserva la última y manda la anterior al Cementerio del dueño con razón `capacidad_armas`. Con una sola Arma no se retira. La capacidad externa sobrevive al silencio del Aliado. | `SIN CARTA REAL / CONFIRMADO EQUIVALENTE` | `FBPAV2CapacidadPropia` |
| **FB-PA-V3** | Aliado de P0 y Arma de P1: cada carta a la zona de su dueño; distinguir arrastre, retirada por portador inválido y destrucción. | Destruir, desterrar y barajar al portador mandan al Aliado a la zona de P0 y al Arma a la misma zona de P1. Convertir al Aliado en Oro (deja de ser Aliado sin salir del juego) manda el Arma al Cementerio de P1 con razón `portador_deja_de_ser_aliado`, sin evento de destrucción. Destruir el Arma por separado la manda al Cementerio de P1 y deja vivo al Aliado. | `CONFIRMADO EXACTO` | `FBPAV3DuenosDistintos` |
| **FB-PA-V4** | Distinguir “cuando sea portada/anexada” de “cuando entre en juego”; un efecto resuelto no se revierte ni se repite. | No hay carta ni evento de portación/anexión en el catálogo. Sí existen `etb` (#171) y `jugada` “cuando juegues un Arma” (#071), que el motor distingue. Ambos se dispararon una vez; silenciar al portador y a #071 y expirar el silencio no revirtió ni repitió nada. | `SIN CARTA REAL / CONFIRMADO EQUIVALENTE` | `FBPAV4Disparadores` |
| **FB-PA-V5** | Ejecutar la activada del Arma con el portador silenciado y comprobar el control negativo al silenciar el Arma. | #187: la activada se ofrece, se ejecuta, baraja al Aliado rival y roba. #235: se paga el coste real “Destruir esta Arma”, el Arma va al Cementerio y se roban tres. #142: con el Arma silenciada la activada no se ofrece ni es ejecutable. | `CONFIRMADO EXACTO` | `FBPAV5ActivarElArma` |
| **FB-PA-V6** | Indestructible real del Arma; bloquear una destrucción; dejar de conceder si el Arma se silencia; volver al expirar. | #171 + #123: con el portador silenciado conserva Indestructible y `E.destruir` devuelve `[]` con evento `indestructible`. Si se silencia el Arma, la destrucción procede. Al expirar el silencio vuelve a conceder, sin reanexar, y la destrucción vuelve a bloquearse. | `CONFIRMADO EXACTO` | `FBPAV6IndestructibleReal` |

## C. Defectos demostrados

**Ninguno.** No se encontró una prueba exacta que produjera un resultado
contrario a los diez criterios adoptados.

## D. Funcionalidades no soportadas

### Mecánicas necesarias para cartas actuales de Ángeles y Demonios

Ninguna detectada. Las tres carencias siguientes no las exige ninguna de las
302 cartas actuales:

- Restricción con objetivo `portador` (“solo el Aliado que porta ESTA Arma no
  puede perder su habilidad”). `SELECTORES` solo admite `oro`, `aliado`,
  `totem`, `carta` y `propia`.
- Disparador de “cuando sea portada/anexada”. `EVENTOS_CONOCIDOS` no tiene ese
  evento; el catálogo no usa esa cláusula.
- Capacidad impresa 2 en un Aliado. El motor la puede representar como continua
  propia `ambito="solo_fuente"`, pero no hay carta real que la use.

### Mecánicas que solo aparecen en escenarios sintéticos

- Protección específica del portador mediante restricción.
- Disparador específico de anexión/portación.
- Capacidad 2 declarada como habilidad propia.

## E. Cobertura pendiente

- **V1:** no se puede probar con carta real la distinción A/B, porque no existe
  un Arma que proteja solo a su portador. Se probó el mecanismo equivalente
  (#224 y restricción sintética) y se demostró que el selector `aliado` es
  sobre-amplio.
- **V2:** no hay Aliado real con capacidad 2. La prueba usa la forma estándar
  de una continua propia; si en el futuro entra una carta con esa cláusula,
  debe añadirse su prueba exacta.
- **V3:** el escenario cruzado se construye con una copia de P1 controlada por
  P0 y se valida con `_validar_portador_arma`; las operaciones de movimiento,
  arrastre y destino son las reales del motor. No se encontró una ruta de
  “jugar desde la mano” para un Arma ajena que no dependa de una carta
  concreta, y no se inventó.
- **V4:** no hay carta con disparador de portación/anexión. Se cubren las dos
  rutas reales existentes (`etb` y `jugada`) y la no repetición.
- **V5:** #141 tiene una activada de respuesta con coste “Destruir el
  portador”; no se ejecutó porque exige una ventana de respuesta con un
  Talismán en curso. #235 cubre el pago de un coste real y la resolución
  completa.

## F. Conclusión

1. **¿Existe algún error real confirmado?** No.
2. **¿Falta implementar alguna capacidad exigida por las cartas actuales?**
   No. Las únicas ausencias (objetivo `portador`, evento de anexión, capacidad
   impresa 2) no las requiere ninguna carta del catálogo actual.
3. **¿Qué pruebas agregaste?** 23 pruebas en
   `tests/test_fb_pa_complementaria_v.py`, registradas en `tests/run_all.py`.
4. **¿Podemos cerrar definitivamente FB-PA?** Sí, para el alcance de las 302
   cartas de Ángeles y Demonios. No se puede declarar cobertura exacta de
   cartas que no existen; V1, V2 y V4 quedan como `SIN CARTA REAL` con
   mecanismo equivalente verificado.
5. **¿Qué trasladar a MD-PA?** Las preguntas de dificultad media/alta sobre
   identidad portador/Arma, continuas frente a disparadas, dueño frente a
   controlador, distinción de eventos y costes de activadas. En particular:
   protección dirigida al portador, disparador de anexión, capacidad propia y
   activadas de respuesta con coste.

## Comandos ejecutados

```text
python -B -m unittest tests.test_fb_pa_complementaria_v
python -B -m unittest tests.test_fb_pa_complementaria_v tests.test_armas_silencio_p1 tests.test_portar_armas_ab tests.test_portar_armas_b5 tests.test_arrastre_armas tests.test_control_ganar tests.test_cartas_oleada3_trigmov tests.test_cartas_F3_silenciar tests.test_silenciar
python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos
python tests/run_all.py --suite fb_pa_complementaria_v
python tests/run_all.py --perfil lote --jobs 6
```

Resultados: 23/23, 301/301, 10/10, 1/1 y 313/313 suites. Sin fallos ni errores
de infraestructura.
