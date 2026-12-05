# Documentación — Motor MyL

Índice maestro de la documentación del simulador *headless* de **Mitos y Leyendas** (formato Imperio).

## Jerarquía normativa

Cuando exista duda o conflicto entre fuentes, la precedencia dentro del proyecto sigue este orden:

1. **Reglas oficiales y texto impreso ([reglas_oficiales/](reglas_oficiales/)):** el DAR oficial, las Fe de Erratas y el FAQ oficial de la edición mandan sobre cualquier criterio interno.
2. **Resoluciones consolidadas ([resoluciones/](resoluciones/)):** criterios cerrados sobre interacciones complejas (Portar Armas, Protección y Pérdida de Habilidades).
3. **Criterios provisionales y dictámenes ([criterios_provisionales/](criterios_provisionales/README.md)):** fichas `CP-NNN` trazadas en el log de auditoría, dictámenes de especialistas (`ECL`, `EIM`, `EDE`) y matriz de integración validada automáticamente.
4. **Jugabilidad, estrategia y defaults ([jugabilidad/](jugabilidad/ESTRATEGIA_PRUEBAS.md)):** estrategia de pruebas L0–L4, catálogo vivo de ambigüedades y defaults conservadores (`AMB-*`), manifiestos de cobertura y erratas/FAQ transcritas.
5. **Documentación técnica viva:** [CONTEXTO_AGENTES.md](CONTEXTO_AGENTES.md), [01_arquitectura.md](01_arquitectura.md), [EDICION_DRACULA_TERRENO.md](EDICION_DRACULA_TERRENO.md), [EDICION_LIBERTADORES_TERRENO.md](EDICION_LIBERTADORES_TERRENO.md) y [EDICION_ONYRIA_TERRENO.md](EDICION_ONYRIA_TERRENO.md).
6. **Archivo histórico ([historico/](historico/README.md)):** fases, lotes, traspasos, auditorías cerradas y dictámenes tempranos conservados para memoria técnica.

---

## Mapa de carpetas y documentos principales

| Ruta | Contenido |
|---|---|
| [CONTEXTO_AGENTES.md](CONTEXTO_AGENTES.md) | Guía técnica compacta del motor, módulos y reglas obligatorias de trabajo (complementa a [AGENTS.md](../AGENTS.md)). |
| [01_arquitectura.md](01_arquitectura.md) | Arquitectura del simulador y contrato de trazabilidad de avisos de criterios provisionales. |
| [EDICION_DRACULA_TERRENO.md](EDICION_DRACULA_TERRENO.md) | Reglas de terreno y decisiones de datos de la edición *Drácula*. |
| [EDICION_LIBERTADORES_TERRENO.md](EDICION_LIBERTADORES_TERRENO.md) | Reglas de terreno y decisiones de datos de la edición *Libertadores*. |
| [EDICION_ONYRIA_TERRENO.md](EDICION_ONYRIA_TERRENO.md) | Reglas de terreno, decisiones de datos y plan de lotes de la edición *Onyria*. |
| [reglas_oficiales/dar/](reglas_oficiales/dar/) | DAR oficial (`DAR_General_2026-04.pdf`/`.txt`, `DAR_Furia_Extendido_2023-01.pdf`, `Fe_de_Erratas_2026-05.pdf`, manuales iniciáticos y [secciones/](reglas_oficiales/dar/secciones/) en markdown). |
| [reglas_oficiales/fe_de_erratas/libertadores/](reglas_oficiales/fe_de_erratas/libertadores/) | PDFs oficiales de *Libertadores* (`12. FAQ Libertadores.pdf` y `Fe de Erratas JULIO 2026.pdf`). |
| [resoluciones/](resoluciones/) | Resoluciones consolidadas en `portar_armas/`, `proteccion_y_perdida/` y `mezcla_portar_y_proteccion/`. |
| [criterios_provisionales/](criterios_provisionales/README.md) | Fichas `CP-NNN`, series `ECL`/`EIM`/`EDE`, matriz maestra (`matriz_integracion_avisos_maestro.md`) y validador (`validar_matriz_integracion_avisos.py`). |
| [jugabilidad/](jugabilidad/) | [ESTRATEGIA_PRUEBAS.md](jugabilidad/ESTRATEGIA_PRUEBAS.md), [AMBIGUEDADES_Y_DEFAULTS.md](jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md), manifiestos `DRACULA_COBERTURA.*` y `LIBERTADORES_COBERTURA.*`, [LIBERTADORES_FAQ_ACLARACIONES.md](jugabilidad/LIBERTADORES_FAQ_ACLARACIONES.md) y [LIBERTADORES_ERRATA_JULIO_2026.md](jugabilidad/LIBERTADORES_ERRATA_JULIO_2026.md). |
| [historico/](historico/README.md) | Registro archivado de `traspasos/`, `vigilantes_inicial/`, `planes_y_auditorias/`, `dracula_lotes/`, `libertadores_lotes/`, `fases_f1_f3_f4/` y `especialista_inicial/` (incluyendo `dictamenes_dar/`). |
