# CP-055 — Activada sin indicación de momento: Vigilia propia y Guerra de Talismanes (F3 / ECL-014 Q2)

Versión documental: **2026-10-09**. Procedencia: Especialista Claude ([ECL-014](../especialista_claude/ECL-014_agrupar_exhumar.md), Q2, que aplica ECL-004 Q4); decisión del usuario el 2026-10-09 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: **alta** en incluir la Guerra de ambos jugadores (literal y ya adoptado); **media-alta** en excluir la Vigilia rival.

## Escenario

Una habilidad activada cuyo texto no dice cuándo se usa (segunda activada de #144 Magog, segunda de #190 Laboratorio Maldito, #004, #123, #202, #265, #285, #031, #215, #225, #233, #246, #051…): ¿en qué momentos puede declararse? El motor solo la ofrecía en la Vigilia propia, aunque ECL-004 Q4 (adoptado) ya fijaba Vigilia propia y Guerra por defecto.

## DAR literal citado

- 7.2 (`07_habilidades.md:22-23`, `:37-40`): las activadas se pueden utilizar «en cualquier momento a voluntad de su controlador»; la prueba es si puedes usarla en el momento que quieras «dentro de la Vigilia o Guerra de Talismanes».
- Vigilia (`05_fases.md:39`): «El jugador activo puede jugar cartas o utilizar habilidades». Guerra (`05_fases.md:77-79`, `:89-91`): pueden usarse habilidades «que puedan ser usadas en esta fase», con prioridad alterna.
- 7.3 (`07_habilidades.md:46-49`): para usar una habilidad deben cumplirse sus condiciones, «la fase correcta, etc.».

## Decisión adoptada

1. Sin indicación, una activada se declara en la **Vigilia propia** y en la **Guerra de Talismanes de cualquier turno**, con prioridad. Nunca en la Vigilia rival, la Agrupación, los pasos C1, C2 y C4, la Fase Final ni el Paso D (salvo un modo de respuesta).
2. «En tu Vigilia» (`momentos: ["vigilia_propia"]`): solo la Vigilia propia, ni siquiera la Guerra propia (la Guerra es un paso de la Batalla Mitológica, no de la Vigilia). Cartas: #016, #076, #142, #143, #144 (primera), #182, #188, #190 (primera), #204.
3. «(Una vez) en tu turno» (`limite: "en_tu_turno"`, con los momentos por defecto): Vigilia propia y Guerra del turno propio; nunca la Guerra rival. Carta: #064 El Abismo.
4. El límite de usos por turno no cambia (7.5; contador por copia).

## Contrato técnico

- `Game._momentos_de(None)` y sin clave `momentos` = `{"vigilia_propia", "guerra"}`.
- `datos/programas/*.json`: `momentos: ["vigilia_propia"]` en las activadas cuyo texto empieza por «En tu Vigilia»; `limite: "en_tu_turno"` en las que dicen «(una vez) en tu turno». Una carta nueva con esos textos debe declararlos (guardián en `tests/test_momentos_defecto.py`).

## Emisor y audiencia

`Game._avisar_cp055`, en la activación efectiva (junto con `habilidad_activada`) de una activada **sin** `momentos` ni `respuesta` mientras la fase es la Guerra de Talismanes: es donde el criterio cambia el resultado (antes solo se habría ofrecido en la Vigilia propia). Escenario `ACTIVADA-SIN-INDICACION-VIGILIA-PROPIA-Y-GUERRA`; `destinatarios=()`, `solo_auditoria=True`; una vez por activación. No se emite en la Vigilia propia, en activadas con `momentos` explícito, en modos de respuesta ni desde consultas (`acciones_legales`, `_ventana_activacion`).

## Pruebas

`tests/test_momentos_defecto.py` (valor por defecto; Magog en la Guerra rival con prioridad; sin prioridad no; Vigilia rival no; «En tu Vigilia» en ninguna Guerra; #190 segunda activada en la Guerra; #064 solo en el turno propio; Agrupación y Fase Final no; CP-055 solo en Guerra y solo auditoría; guardián del catálogo). Las huellas de `tests/paso_d_referencia.json` se regeneraron (ver `F3_ecl014.md`).

## Fuera de alcance (no decidido)

Vigilia rival para activadas explícitamente «en cualquier momento» (alternativa descartada por `05_fases.md:39`).
