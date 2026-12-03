# CP-041 — Objetivo no vigente en el Paso E: falla solo su parte; resuelto sin efecto si fallan todos (F1 etapa 3 / Q6)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-006](../especialista_claude/ECL-006_objetivos_cancelar_disparadas.md), Q6); adopción provisional del director por delegación del usuario (2026-10-06, [F1_adopciones.md](../../jugabilidad/F1_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media-alta; la revalidación del filtro en el Paso E es de confianza media.

## Escenario

Un Talismán con `objetivos_declaracion` elige sus objetivos en el Paso A (antes del pago). Entre el Paso A y el Paso E un objetivo cambia de zona, vuelve como copia nueva (misma UID, otra identidad), cambia de controlador, deja de cumplir el filtro, deja de ser interactuable o gana una inmunidad frente al verbo (Indestructible, Indesterrable, «no puede ser afectado…»). Ejemplos de prueba: #193 Expulsar del Edén («Baraja una carta oponente de coste 2 o menos») y #273 Pecado Original («Baraja hasta dos cartas que no sean Oro»), solo la parte expresable.

## DAR literal citado

- `08_glosario.md:101-102` (Copia): al cambiar de zona se considera una copia distinta.
- DAR 7.3 E y Anexo 2 (`08_glosario.md:572-603`): el Paso E opera sobre el estado actual; resolución en la medida de lo posible; «sin efecto» cuando no queda nada que resolver.
- Citas completas y razonamiento: ECL-006, secciones «Fuentes consultadas» e «Interpretación y razonamiento» (Q6). El DAR no dice expresamente que se revalide el filtro en el Paso E.

## Decisión adoptada

1. **Falla solo la parte que usa ese objetivo.** Con varios objetivos en una ranura («hasta dos») cada uno se evalúa por separado. Las partes sin objetivo se aplican.
2. **Revalidación por objetivo, en este orden:** (a) misma copia en la misma zona; (b) filtro de la ranura (incluido el controlador relativo, «oponente»); (c) `puede_interactuar()`; (d) inmunidad frente al verbo concreto. Si falla cualquiera, esa parte no se aplica.
3. **Nunca** se sustituye, se re-elige ni se usa azar.
4. **Movimientos dentro del juego que renuevan `identidad_copia`** (Defensa↔Ataque, Reserva→Oro Pagado, cambio de lado) invalidan el objetivo (adoptado por el director, pregunta 1 del dictamen).
5. **Si fallan todos los objetivos y no queda otra parte del efecto**, la carta se resuelve sin efecto: va a su destino final, cuenta como jugada y como resuelta, **no** como anulada.
6. «Luego» tras una parte fallida (excepción literal del dictamen): los constructores aún no están certificados para Talismanes, por lo que no hay prueba; queda para cuando exista soporte.

## Contrato técnico

- `Game._normalizar_ranuras_talisman` / `_validar_resolucion_talisman`: validación sin efectos antes de declarar. Ranuras `{clave, clase: "carta", zonas, de, filtro, n, minimo}`; `jugada_en_curso`, `habilidad_en_curso` y `jugador` se rechazan (etapas 5–6); zonas privadas rechazadas; `ref` solo como único parámetro `carta` de `barajar`, `desterrar`, `destruir`.
- Paso A (`_declarar_objetivos_talisman`): una `EleccionPendiente` pública de cartas por ranura con decisión real, antes del pago; captura `{ref, uid, identidad_copia, zona, dueno, controlador_en_A}`. Evento público `objetivos_declarados`.
- `Game.objetivo_vigente` (pura) e `efectos._inmunidad_ante_verbo` (pura, reutiliza `_estado_destruccion` / `_estado_destierro` / `puede_salir_del_juego`).
- Paso E (`efectos._aplicar_paso_con_objetivo`): omite las partes no vigentes con el evento público `objetivo_no_vigente` (`carta`, `ref`, `objetivo`, `verbo`, `motivo` ∈ {`no_vigente`, `filtro`, `no_interactuable`, `inmunidad`}; ausencia y copia nueva son indistinguibles; no incluye zona). Marca `sin_efecto=True` en `talisman_resolucion_finalizada` cuando fallaron todos y no hay pasos sin objetivo.
- `destruir(carta=UID)`: modo puntual sobre `Game.destruir_varias`.

## Emisor y audiencia

`efectos._aplicar_paso_con_objetivo`, una vez por aplicación efectiva (por paso del programa en el que al menos un objetivo fue omitido). Escenario `OBJETIVO-NO-VIGENTE-OMITE-SOLO-SU-PARTE`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = controlador del Talismán. El motivo detallado podría delatar una zona privada a la que volvió la carta; el evento público `objetivo_no_vigente` solo lleva motivos genéricos. No se emite en consultas, rechazos previos al pago ni cuando todos los objetivos siguen vigentes.

## Pruebas

`tests/test_talismanes_objetivos.py` (50): `PasoADeclaracion` (elección pública previa al pago, sin candidatas no se ofrece, pago rechazado sin mutación, «hasta dos» con mínimo 0, P0/P1, Guerra, pureza), `ValidacionEstatica`, `PasoERevalidacion` (zona, copia nueva, identidad renovada, filtro, control, interactuabilidad, Indesterrable/Indestructible, uno de dos, todos fallan con y sin otra parte, `destino_final`, CP-041 solo auditoría), `DestruirCarta`. Además `tests/test_auditoria_destruir.py::DestruirCartaPuntual`.

## Precisión ECL-007 (2026-10-06)

Procedencia: Especialista Claude ([ECL-007](../especialista_claude/ECL-007_objetivos_declaracion_detalles.md)), adoptado provisionalmente por el director por delegación del usuario ([F1_adopciones.md](../../jugabilidad/F1_adopciones.md)). Interpretación de IA, no ruling oficial; el dictamen tiene confianza media (baja en «roba 0» y en la precisión de «sin efecto»). Implementación y pruebas: [F1_ecl007_y_fugas.md](../../jugabilidad/F1_ecl007_y_fugas.md). No cambia la revalidación por objetivo en el Paso E (puntos 1-4 de la decisión); precisa lo siguiente.

1. **Candidatas inmunes elegibles (Q2).** Una carta Indestructible, Indesterrable o «no puede ser afectada» se puede elegir en el Paso A; la parte que la usa vale 0 % y falla en E con motivo `inmunidad`. Solo «no puede ser objetivo» excluye a la carta de la elección (punto de extensión `Game._no_puede_ser_objetivo`; ninguna carta del catálogo lo tiene).
2. **Umbral del 0 % sobre la configuración declarada (Q2/Q4).** Antes del pago, `Game._umbral_declaracion` (pura) comprueba que la jugada declarada resuelva más de un 0 % en al menos una parte: un objetivo no inmune al verbo de su paso, una ranura «hasta» (mínimo 0) con 0 elegidos (cumplida al 100 %) o un paso sin objetivo cuya cantidad literal no es 0 (las fórmulas no se evalúan: se asume efecto). Si no lo supera, rechazo previo sin mutar; `acciones_legales` no ofrece la carta si ninguna configuración lo supera. La elección de objetivos que condenaría la jugada se rechaza (sin perder la elección).
3. **«Sin efecto» (Q4).** `talisman_resolucion_finalizada.sin_efecto` ocurre solo si ninguna parte se cumplió en más de un 0 %. Cuentan como cumplidas: un paso con objetivo con al menos un objetivo aplicado, una ranura «hasta» con 0 elegidos y un paso sin objetivo cuyo `hecho` no es vacío (heurística conservadora `efectos._resultado_sin_cambio`: «roba 0» no cuenta; un resultado sin `hecho` informativo, con elección pendiente o con errores se asume cambio). Precisa la implementación anterior, en la que cualquier paso sin objetivo evitaba `sin_efecto`.
3b. **Zonas fuera del juego (Q4, 08:646-651).** Una ranura solo de Cementerio/Destierro con menos candidatas que `n` se resuelve en la medida de lo posible (`min(n, candidatas)`, obligatorias); con 0 candidatas esa parte vale 0 % y sujeta al umbral. En juego se siguen exigiendo los `minimo` objetivos. Las zonas privadas siguen rechazadas (Q1).
4. **Misma carta en varias ranuras (Q3).** Dentro de una ranura las cartas son distintas. Con el campo opcional `distinta_de: [claves de ranuras anteriores]` (texto «otro») una ranura excluye las UID de esas ranuras. Sin él, una misma carta puede ocupar dos ranuras; las partes se resuelven en orden y, si la primera la movió, la segunda falla por CP-041 (`no_vigente`) sin sustitución.
