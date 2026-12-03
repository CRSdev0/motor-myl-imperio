# Motor MyL

> **Aviso legal y de proyecto no oficial**
>
> Este es un proyecto **independiente, educativo, sin fines de lucro y no oficial** inspirado en el juego de cartas coleccionables *Mitos y Leyendas* (formato *Imperio*).
> **No está afiliado, patrocinado ni avalado** por los titulares de la marca *Mitos y Leyendas*. Todas las marcas registradas, nombres de cartas y términos propios del juego pertenecen a sus respectivos propietarios.
>
> Por respeto a la propiedad intelectual y para mantener el repositorio liviano, **esta distribución pública excluye deliberadamente** imágenes de cartas, textos narrativos (*flavor text* / ambientación) y copias locales del DAR, manuales, FAQ o Fe de Erratas oficiales (los enlaces a las fuentes oficiales están en [Documentacion/reglas_oficiales/README.md](Documentacion/reglas_oficiales/README.md)).

---

## ¿Qué es Motor MyL?

**Motor MyL** es un **simulador *headless* (sin interfaz gráfica) de reglas de *Mitos y Leyendas* en formato Imperio**, implementado en Python (`myl/engine/`) usando únicamente la biblioteca estándar.

Está diseñado como un núcleo de reglas **determinista, auditable y desacoplado de cualquier UI**, pensado para:
- Modelar y verificar de forma reproducible el flujo completo de una partida (fases, prioridades, pasos A–E al jugar cartas o activar habilidades, Guerra de Talismanes, ventanas de respuesta, orden APNAP, combate, costes y efectos continuos).
- Ejecutar **simulación masiva de partidas**, *playtest* automatizado, detección de regresiones y análisis de interacciones complejas entre cartas.
- Servir de base para futuros bots de juego (heurísticos o de búsqueda) y un eventual cliente web/escritorio aislado del núcleo.

El motor **no interpreta texto libre automáticamente**: cada carta declara su comportamiento de forma estructurada en JSON (`datos/programas*/`), separado de las definiciones base en SQLite y de las reglas de resolución en `myl/engine/`.

---

## Estado actual del proyecto

El núcleo de reglas está operativo y cubierto por **592 módulos de prueba** (pruebas unitarias por cláusula, suites de núcleo, *fuzzing*, determinismo por `PYTHONHASHSEED` y regresión sobre 2.500 partidas).

| Edición | Base de datos | Programas declarativos | Estado de cobertura |
|---|---|---|---|
| **Ángeles y Demonios: Vigilantes** | `myl_vigilantes.sqlite` | `datos/programas/` | 302 cartas con entrada (294 con `completo_carta: true`) |
| **Drácula** | `myl_dracula.sqlite` | `datos/programas_dracula/` | 240 / 240 cartas completas |
| **Libertadores** | `myl_libertadores.sqlite` | `datos/programas_libertadores/` | 256 / 256 cartas completas + las 6 reglas del FAQ oficial |

### Capacidades y alcance
- **Implementado:** ciclos de turno, gestión de zonas (`Castillo` como `deque`, `Mano`, `Reserva`, `Oro Pagado`, `Defensa`, `Ataque`, `Apoyo`, `Cementerio`, `Destierro`), identidad de copia monotónica, costes atómicos y Oro virtual, disparadores APNAP, prevención/anulación/cancelación, conversiones permanentes y temporales, portar Armas, trazabilidad de criterios interpretativos provisionales (`CP-001`–`CP-101`) en el `EventLog` (con proyecciones privadas por jugador) y simulador paralelo.
- **Fuera de alcance actual:** *Mazo Soporte* e interfaz gráfica (el proyecto permanece *headless* en esta etapa).

---

## Estructura del repositorio

```text
motor-myl-publico/
├── AGENTS.md                         # Invariantes técnicos, reglas de gobierno y niveles de prueba
├── myl/
│   ├── engine/                       # Núcleo de reglas (game, efectos, costes, continuas, state, log, rng...)
│   └── bot/                          # Construcción de mazos y bots de juego
├── datos/
│   ├── programas/                    # Programas declarativos de Vigilantes (fragmentos por lote)
│   ├── programas_dracula/            # Programas declarativos de Drácula
│   ├── programas_libertadores/       # Programas declarativos de Libertadores
│   ├── costes_alternativos.json      # Costes alternativos y vías gratuitas
│   ├── habilidades_6b.json           # Clasificación derivada de habilidades
│   └── reimpresiones.json            # Mapa de reimpresiones
├── tests/                            # 592 módulos de prueba + runner unificado (run_all.py)
├── tools/                            # Manifiestos, métricas, importadores y simulador paralelo
├── Edicion Dracula/                  # Datos estructurales maestros de Drácula (sin texto narrativo)
├── Edicion Libertadores/             # Datos estructurales maestros de Libertadores (sin ambientación)
└── Documentacion/                    # Documentación unificada (ver Documentacion/README.md)
    ├── README.md                     # Índice maestro y jerarquía normativa
    ├── CONTEXTO_AGENTES.md           # Guía técnica compacta del motor
    ├── 01_arquitectura.md            # Arquitectura base y trazabilidad de avisos
    ├── reglas_oficiales/             # Enlaces a las fuentes oficiales (DAR, Banlist, FAQ y Fe de Erratas)
    ├── resoluciones/                 # Criterios consolidados (Portar Armas, Protección y Pérdida)
    ├── criterios_provisionales/      # Fichas CP-NNN, dictámenes ECL/EIM/EDE y matriz de trazabilidad
    ├── jugabilidad/                  # Estrategia L0–L4, ambigüedades (AMB-*), cobertura y aclaraciones
    └── historico/                    # Archivo histórico de fases, lotes, traspasos y auditorías cerradas
```

---

## Requisitos y ejecución

- **Python 3.11+** (solo utiliza la **biblioteca estándar de Python**, sin dependencias externas).

### Pruebas y validadores

El runner principal es `tests/run_all.py`, organizado por niveles según [Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md](Documentacion/jugabilidad/ESTRATEGIA_PRUEBAS.md):

```bash
# Perfil rápido de lote (L3: ~300 partidas + suites dirigidas + fuzz reducido)
python tests/run_all.py --perfil lote --jobs 6

# Perfil exhaustivo completo (L4: 2.500 partidas, fuzz completo y determinismo)
python tests/run_all.py --perfil completo --jobs 10

# Validador de la matriz de trazabilidad y criterios provisionales
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py
python Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py --self-test

# Verificación de integridad de datos y manifiestos de cobertura
python tools/generar_reimpresiones.py --check
python -m unittest tests.test_programas tests.test_catalogo_fragmentos tests.test_dracula_cobertura tests.test_libertadores_cobertura
```

### Simulación masiva paralela (Libertadores)

```bash
python -B tools/simular_libertadores.py --partidas 600 --workers 8 --timeout 45
```

*(En Windows también están disponibles los lanzadores `ejecutar_simulacion_libertadores.bat` y `ejecutar_simulacion_30min.bat`).*

---

## Gobernanza y trazabilidad reglamentaria

- Los invariantes técnicos del motor y las reglas de desarrollo viven en [AGENTS.md](AGENTS.md) y [Documentacion/CONTEXTO_AGENTES.md](Documentacion/CONTEXTO_AGENTES.md).
- El texto normativo oficial de referencia es el DAR y las Fe de Erratas/FAQ oficiales ([Documentacion/reglas_oficiales/README.md](Documentacion/reglas_oficiales/README.md)).
- Cualquier interpretación ante ambigüedades reglamentarias se separa explícitamente de las reglas oficiales y queda documentada y trazada en [Documentacion/criterios_provisionales/](Documentacion/criterios_provisionales/README.md) (`CP-NNN`) y en [Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md](Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md).
