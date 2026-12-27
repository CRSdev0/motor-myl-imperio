# Motor MyL

Simulador *headless* (sin interfaz gráfica) de **Mitos y Leyendas** en **formato Imperio**, escrito en Python (`myl/engine/`). Está diseñado como un núcleo de reglas determinista, auditable y desacoplado de cualquier interfaz, orientado a simulación masiva, *playtest*, balance de mazos y bots de juego.

## Estado actual de las ediciones

| Edición | Base de datos | Programas declarativos | Cobertura |
|---|---|---|---|
| **Ángeles y Demonios: Vigilantes** | `myl_vigilantes.sqlite` | `datos/programas/` | 302 cartas con entrada (299 con `completo_carta: true`) |
| **Drácula** | `myl_dracula.sqlite` | `datos/programas_dracula/` | 239 / 240 marcadas `completo_carta: true`; Chestnut Hill es parcial |
| **Libertadores** | `myl_libertadores.sqlite` | `datos/programas_libertadores/` | 256 / 256 marcadas `completo_carta: true` |
| **Onyria** | `myl_onyria.sqlite` | `datos/programas_onyria/` | 382 / 384 marcadas `completo_carta: true`; A Través del Espejo es parcial |
| **Kaiju vs Mecha: Titanes** | `myl_titanes.sqlite` | `datos/programas_titanes/` | 308 fichas locales; ver [alcance de integración](Documentacion/jugabilidad/INTEGRACION_TITANES.md) |

El indicador expresa **cobertura declarada** del programa por impresión, no una
certificación oficial de todas las interacciones entre cartas. La cobertura de
Vigilantes es parcial en tres impresiones: Angelus (#0286) y Fisión Nuclear (#0254/#0292), que aún
no cubre todos los puntos de cobro de su protección. Siguen abiertos casos tardíos de Chestnut
Hill y reactivación de auras sin reingreso, sin veredicto general. Titanes se
carga junto a las otras cuatro bases para el laboratorio; no se homologa la colección para torneo.
Consulta los [límites y casos reproducidos](Documentacion/jugabilidad/PILOTO_LIMITES.md).

## Partidas con varias ediciones y validación de torneo

`CardDb.combinar(vigilantes, onyria, libertadores, dracula, titanes)` combina bases
monoedición cargadas explícitamente, sin cambiar sus IDs. Usa la base
combinada en los mazos nuevos y como segundo argumento de `Game`. El motor
valida y carga el catálogo propio de cada edición; rutas alternativas se
indican como `programas_dir={slug: ruta}`. IDs colisionantes, bases o
catálogos inconsistentes y mazos ajenos se rechazan. Una reimpresión mantiene
su programa por edición y número, no se sustituye por otra de igual nombre.

`mazo.validar()` conserva el modo laboratorio. `mazo.validar_torneo()` usa
la banlist versionada Imperio Racial del 03-12-2026 y aplica el DAR: una sola
raza y hasta cuatro copias de Aliados Sin Raza en el principal. Informa si hay errores
o impresiones cuya elegibilidad no fue verificada; no certifica solo por
estar una carta en SQLite. Encontrar una ficha de Titanes no autoriza toda
la edición: el [piloto acotado](Documentacion/jugabilidad/INTEGRACION_TITANES.md)
rechaza programas parciales y el [importador de staging](tools/IMPORTAR_TITANES.md)
sigue sin publicar ni completar programas.

El [piloto CLI mixto](tools/PILOTO_TORNEO_MIXTO.md) recibe dos archivos de mazo,
valida principal y banquillo, separa las impresiones no verificadas y emite un
resultado JSON reproducible para una semilla dada. No certifica todo Imperio ni
simula matches con cambios de banquillo.

## Estructura del repositorio

```text
Motor MyL/
├── AGENTS.md                         # Invariantes técnicos, reglas de gobierno y niveles de prueba
├── myl/
│   ├── engine/                       # Núcleo de reglas (game, efectos, costes, continuas, state, log, rng...)
│   └── bot/                          # Construcción de mazos y bots de juego
├── datos/
│   ├── programas/                    # Programas declarativos de Vigilantes (fragmentos por lote)
│   ├── programas_dracula/            # Programas declarativos de Drácula
│   ├── programas_libertadores/       # Programas declarativos de Libertadores
│   ├── programas_onyria/             # Programas declarativos de Onyria
│   ├── costes_alternativos.json      # Costes alternativos y vías gratuitas
│   ├── habilidades_6b.json           # Clasificación derivada de habilidades
│   └── reimpresiones.json            # Mapa de reimpresiones
├── tests/                            # Suites y runner unificado por perfiles (run_all.py)
├── tools/                            # Manifiestos, métricas, importadores y simulador paralelo
├── Edicion Dracula/                  # Fuente maestra de datos de Drácula
├── Edicion Libertadores/             # Fuente maestra de datos de Libertadores
├── Edicion Onyria/                   # Fuente maestra de datos de Onyria
└── Documentacion/                    # Toda la documentación unificada (ver Documentacion/README.md)
    ├── README.md                     # Índice maestro y jerarquía normativa
    ├── CONTEXTO_AGENTES.md           # Guía técnica compacta del motor
    ├── 01_arquitectura.md            # Arquitectura base y trazabilidad de avisos
    ├── reglas_oficiales/             # DAR oficial (PDFs + secciones markdown), FAQ y Fe de Erratas
    ├── resoluciones/                 # Criterios consolidados (Portar Armas, Protección y Pérdida)
    ├── criterios_provisionales/      # Fichas CP-NNN, dictámenes ECL/EIM/EDE y matriz de trazabilidad
    ├── jugabilidad/                  # Estrategia L0–L4, ambigüedades (AMB-*), cobertura y FAQ/errata
    └── historico/                    # Archivo histórico de fases, lotes, traspasos y auditorías cerradas
```

## Verificación y pruebas

El runner principal es `tests/run_all.py`, organizado por niveles según [Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md](Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md):

```bash
# Perfil rápido de lote (L3: ~300 partidas + suites dirigidas + fuzz reducido)
python -B tests/run_all.py --perfil lote --jobs 2

# Perfil exhaustivo completo (L4: obligatorio antes de commitear cambios de núcleo)
python -B tests/run_all.py --perfil completo --jobs 2

# Mismo L4, por intervalos y con posibilidad de reanudar tras detenerlo
python -B tests/run_all.py --perfil completo --jobs 2 --checkpoint ../myl-l4-candidato

# Validador de la matriz de trazabilidad y criterios provisionales
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py --self-test

# Verificación de integridad de datos y manifiestos de cobertura
python tools/generar_reimpresiones.py --check
python -m unittest tests.test_programas tests.test_catalogo_fragmentos tests.test_dracula_cobertura tests.test_libertadores_cobertura tests.test_onyria_cobertura
```

L4 ejecuta las 2.500 semillas de regresión, fuzz, determinismo entre procesos y
el registro completo de suites. Usa siempre un checkout aislado y conserva el
log y la huella del candidato. El modo `--checkpoint` conserva los intervalos
y fragmentos aprobados y vuelve a intentar los fallidos; si cambia el árbol de
fuentes, intérprete o plan, exige un directorio nuevo. Una ejecución parcial no
aprueba L4. `--jobs` controla concurrencia, **no** afinidad de CPU: un límite de
núcleos de la máquina se configura externamente antes de lanzar Python.

Para ejecutar simulaciones paralelas de las ediciones Libertadores y Onyria:

```bash
python -B tools/simular_libertadores.py --partidas 600 --workers 2 --timeout 45
python -B tools/simular_onyria.py --partidas 600 --workers 2 --timeout 45
```
(También disponibles como lanzadores directos en Windows: `ejecutar_simulacion_libertadores.bat`, `ejecutar_simulacion_30min.bat` y `ejecutar_prueba_onyria_4h.bat`).

Las tres herramientas de simulación requieren al menos una partida. En Onyria, el JSON
incluye `estado_fases` y `fases_exigidas`: las fases omitidas son `no_evaluada`.
`apto_general` indica éxito final **solo del alcance solicitado** (por ejemplo,
una simulación sin L4 no certifica L4 ni cobertura completa).

## Arranque e importación por edición

`Game(mazos, db)` selecciona el catálogo de efectos usando la edición de `CardDb`
y `datos/catalogos_edicion.json`. Un directorio explícito debe declarar la misma
edición en `_comun.json` y contener todas las fichas de esa base. Las rutas ausentes,
otra edición y los catálogos vacíos o incompletos fallan al arrancar, en vez de
dejar cartas sin sus programas. Una ficha presente con reglas parciales sigue
siendo válida y conserva su indicador de cobertura.

Los importadores de Drácula, Libertadores y Onyria **exportan, no reemplazan**.
Requieren `--destino` apuntando a una carpeta nueva con padre existente. Por defecto
exportan solo el SQLite; `--crear-catalogo` también prepara un esqueleto **sin
implementar**, separado del catálogo publicado. Revisa el contenido antes de
integrarlo a mano, y no copies el esqueleto encima de los programas existentes.

```bash
python -B tools/importar_onyria.py --destino export-onyria-base
python -B tools/importar_dracula.py --destino export-dracula-nuevo --crear-catalogo
```

## Gobernanza y reglas

- Las reglas de trabajo e invariantes del motor viven en [AGENTS.md](AGENTS.md) y [Documentacion/CONTEXTO_AGENTES.md](Documentacion/CONTEXTO_AGENTES.md).
- El **DAR** ([Documentacion/reglas_oficiales/dar/secciones/](Documentacion/reglas_oficiales/dar/secciones/)) y el **texto impreso** de las cartas son la fuente normativa principal; cualquier criterio interpretativo aplicado por el simulador se documenta por separado y se traza en [Documentacion/criterios_provisionales/](Documentacion/criterios_provisionales/README.md) (`CP-NNN`) y en [Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md](Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md). El índice completo está en [Documentacion/README.md](Documentacion/README.md).
- El **Mazo Soporte** se encuentra fuera del alcance actual del proyecto.
