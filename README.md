# Motor MyL

Simulador *headless* (sin interfaz gráfica) de **Mitos y Leyendas** en **formato Imperio**, escrito en Python (`myl/engine/`). Está diseñado como un núcleo de reglas determinista, auditable y desacoplado de cualquier interfaz, orientado a simulación masiva, *playtest*, balance de mazos y bots de juego.

## Estado actual de las ediciones

| Edición | Base de datos | Programas declarativos | Cobertura |
|---|---|---|---|
| **Ángeles y Demonios: Vigilantes** | `myl_vigilantes.sqlite` | `datos/programas/` | 302 cartas con entrada (294 con `completo_carta: true`) |
| **Drácula** | `myl_dracula.sqlite` | `datos/programas_dracula/` | 240 / 240 cartas completas |
| **Libertadores** | `myl_libertadores.sqlite` | `datos/programas_libertadores/` | 256 / 256 cartas completas + las 6 reglas del FAQ oficial |
| **Onyria** | `myl_onyria.sqlite` | `datos/programas_onyria/` | 384 / 384 cartas completas (757 cláusulas, 938 tests) |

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
├── tests/                            # 630 suites en perfil completo + runner unificado (run_all.py)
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
python tests/run_all.py --perfil lote --jobs 6

# Perfil exhaustivo completo (L4: obligatorio antes de commitear cambios de núcleo)
python tests/run_all.py --perfil completo --jobs 10

# Validador de la matriz de trazabilidad y criterios provisionales
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py --self-test

# Verificación de integridad de datos y manifiestos de cobertura
python tools/generar_reimpresiones.py --check
python -m unittest tests.test_programas tests.test_catalogo_fragmentos tests.test_dracula_cobertura tests.test_libertadores_cobertura tests.test_onyria_cobertura
```

Para ejecutar simulaciones paralelas de las ediciones Libertadores y Onyria:

```bash
python -B tools/simular_libertadores.py --partidas 600 --workers 8 --timeout 45
python -B tools/simular_onyria.py --partidas 600 --workers 8 --timeout 45
```
(También disponibles como lanzadores directos en Windows: `ejecutar_simulacion_libertadores.bat`, `ejecutar_simulacion_30min.bat` y `ejecutar_prueba_onyria_4h.bat`).

## Gobernanza y reglas

- Las reglas de trabajo e invariantes del motor viven en [AGENTS.md](AGENTS.md) y [Documentacion/CONTEXTO_AGENTES.md](Documentacion/CONTEXTO_AGENTES.md).
- El **DAR** ([Documentacion/reglas_oficiales/dar/secciones/](Documentacion/reglas_oficiales/dar/secciones/)) y el **texto impreso** de las cartas son la fuente normativa principal; cualquier criterio interpretativo aplicado por el simulador se documenta por separado y se traza en [Documentacion/criterios_provisionales/](Documentacion/criterios_provisionales/README.md) (`CP-NNN`) y en [Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md](Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md). El índice completo está en [Documentacion/README.md](Documentacion/README.md).
- El **Mazo Soporte** se encuentra fuera del alcance actual del proyecto.
