# CP-072 — Una carta convertida en Aliado: Fuerza expresa, impresa o cero, F3 ECL-008 D5

Versión documental: **2026-10-12**. Procedencia: Especialista Claude (ECL-008, D5 (alta en Fuerza 0 sin indicación y en la coherencia con CP-025)); adoptado provisionalmente por el director el 2026-10-07 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Criterio aportado por el Especialista; interpretación de IA, no ruling oficial. Concreta CP-025 (conversión a Aliado conserva la Fuerza existente).

## Escenario

Un Tótem o un Oro se convierte en Aliado sin Fuerza expresa; un Aliado pasa a Oro y vuelve a Aliado; un Aliado de Fuerza impresa 3 se pone «como un Aliado Bestia sin habilidad» (#067).

## DAR literal citado

- `03_tipos_de_carta.md:143-144` (la Fuerza solo se imprime en Aliados) y `:258-259`.
- `08_glosario.md` («Fuerza»: Fuerza base más modificadores).

## Decisión adoptada

- Fuerza expresa en el texto (p. ej. #143, «igual a su coste») prevalece.
- Sin ella, un Aliado que vuelve a serlo recupera su Fuerza impresa (CP-025, no se sobrescribe con 0); una carta sin Fuerza impresa convertida en Aliado tiene 0.
- Los modificadores de Fuerza de la copia (`fuerza_mod`) se conservan y vuelven a aplicar al volver a ser Aliado (confianza baja).

## Contrato técnico

`GameState.fuerza_base_convertida` y `Game.fuerza_efectiva`; la Fuerza fijada vive en la conversión (`fuerza`), nunca en `CardDef`.

## Emisor y audiencia

`efectos._convertir_cartas`, al convertir en Aliado una carta que no lo era. Escenario `CONVERTIR-EN-ALIADO-FUERZA-EXPRESA-IMPRESA-O-CERO`; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas.

## Pruebas

tests.test_convertir (clase FuerzaCP025). Registro: [F3_etapa_6.md](../../jugabilidad/F3_etapa_6.md).
