# MD-PA — Plan de implementación (borrador de trabajo)

**Estado:** pendiente de contraste con el documento de respuestas del
especialista. No se ha modificado el motor todavía.

## 1. Principios

- Los cambios son **genéricos y declarativos**; no excepciones por nombre,
  número ni identificador de carta.
- Los campos nuevos son **opcionales** y su valor por defecto conserva el
  comportamiento actual.
- No se toca `datos/programas/` ni el catálogo real de 302 cartas.
- Las cartas ficticias viven solo en `tests/` con prefijo `FIC-MDPA-` y un
  `CardDb` propio por partida; nunca se cargan desde `datos/`.
- Toda interpretación provisional se registra como criterio provisional y se
  puede revertir sin tocar las reglas ya aceptadas.

## 2. Mecanismos candidatos

| ID | Mecanismo | Casos | Funciones previstas | Riesgo |
|---|---|---|---|---|
| M1 | Objetivo de restricción `portador` | C01–C03, C05–C07, C06 | `continuas.SELECTORES`, `restriccion_alcanza_carta`, `_protegidas` | Medio: no debe alcanzar a otros Aliados |
| M2 | Punto fijo de revalidación de Armas | A02, A09, D07, D08, E05, G05, H01, H03, H05, H07, H08 | `_revalidar_armas`, `_revalidar_armas_estable`, `despachar_armas_sin_portador`, `_concluir_efectos_de_turno` | Alto: bucles y regresiones de salida |
| M3 | Arma que no cuenta para el límite | A05, A06 | `Aura.no_cuenta_limite`, `capacidad_armas`, `_revalidar_armas`, `_validar_portador_arma` | Medio |
| M4 | Capacidad auto-habilitante del Arma entrante | A04 | `capacidad_armas(..., arma_entrante=...)`, `_validar_portador_arma` | Medio |
| M5 | Requisito de portador por controlador | E04, E06 | `_cumple_requisitos_portador`, `filtros.py` | Bajo |
| M6 | `ref="portador"` en concesiones | H04 | `efectos._keyword_verbo`, `conceder_estado` | Bajo |
| M7 | Evento de portación/anexión | B07, D01 | `EVENTOS_CONOCIDOS`, `_preparar_etb_lote`, `disparar_evento_lote` | Alto: APNAP y orden con ETB |
| M8 | Consistencia de «entra sin habilidad» | B07, F07 | `keywords_con_auras`, `fuerza_efectiva`, `State.convertir` | Medio: C2-D4 |
| M9 | Atomicidad de silencio multiobjetivo | B08, C03, C04 | `perder_habilidad`, `_silenciar_cartas` | Medio |
| M10 | Conversión de Arma: desanexar | F01, F04, F08 | `State.convertir`, `_revalidar_armas` | Medio |
| M11 | Requisitos silenciables | F06, G08 | `_cumple_requisitos_portador`, `_Declaracion` | Bajo si es opt-in |
| M12 | Raza concedida por aura | G04 | `Aura.raza`, `Game.raza_efectiva`, `_cumple_requisitos_portador` | Medio |
| M13 | «La Fuerza no puede modificarse» | G06 | `_puede_modificar_fuerza`, `restricciones_sobre` | Bajo |
| M14 | Capacidad ilimitada | A09 | `Aura.capacidad_armas_ilimitada`, `capacidad_armas` | Bajo |
| M15 | Desempate de anexión simultánea | A07, A08 | `efectos.poner_en_juego`, orden de `armas` | Medio: decisión provisional |
| M16 | Revalidación de activada pendiente | D03 | `habilidad_programa_paso_e` | Alto: C3-50 |
| M17 | Zona de Arma al cambiar control sola | E08 | `_mover_control` | Bajo |

## 3. Cartas ficticias de laboratorio

Convención:

- `FIC-MDPA-<caso>-<variante>`.
- `CardDef` con `id` alto (≥ 900000), `numero` `FIC...`, nombre visible
  `FIC-MDPA-...`, y `habilidad` con el texto declarativo exacto.
- Se inyectan en un `CardDb` copiado por partida (`tests/ficticias_md_pa.py`);
  no se añaden a `datos/programas/` ni al catálogo real.
- Cada carta ficticia se usa solo en las pruebas del caso que la justifica.

## 4. Estrategia de pruebas

1. Una prueba por caso MD-PA (66), usando la carta real si existe o la
   ficticia `FIC-MDPA-*` si no.
2. Pruebas de regresión por mecanismo, no solo por caso:
   - protección del portador y no de otros Aliados;
   - punto fijo y corte de bucle;
   - capacidad/exceso/dueños;
   - conversión y reingreso;
   - silencio atómico y secuencial.
3. Suites dirigidas: `test_fb_pa_complementaria_v`, `test_armas_silencio_p1`,
   `test_portar_armas_ab`, `test_portar_armas_b5`, `test_c_bloque_aceptados`,
   `test_arrastre_armas`, `test_control_ganar`, `test_convertir`,
   `test_silenciar`, `test_cartas_F3_silenciar`.
4. L3 al cerrar el lote; L4 si hay cambios de núcleo relevantes.
5. Informe final con matriz caso → mecanismo → prueba → resultado.

## 5. Pendiente

- Recibir el documento del especialista.
- Ajustar M1–M17 a sus respuestas y a su nivel de confianza.
- Implementar primero M1, M2, M3, M4, M6, M10 y M17, que son los huecos con
  mayor impacto y menor ambigüedad; después M7, M8, M9, M11–M16 según el
  dictamen.
