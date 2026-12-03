# CP-087 — «Ponlo en tu Oro Pagado como un Oro sin habilidad» entra ya convertido (#278/#295 Duelo Espacial), F3 etapa 8C-2 (reescrito por ECL-025)

Versión documental: **2026-10-23** (reescrito el mismo día por [ECL-025](../especialista_claude/ECL-025_prevenir_8c.md), decisión U1 del usuario; el identificador del aviso se conserva). Procedencia: criterio del implementador (agente de IA) por analogía con [ECL-023](../../jugabilidad/F3_ecl023.md) U1 / CP-077 y, tras la revisión del Especialista Claude, **decisión U1 del usuario (2026-10-23)**: se adopta el DAR literal `08:99-101` y se mantiene ECL-023 U1. Interpretación de IA; no ruling oficial.

## Escenario

P0 juega Duelo Espacial y busca un Aliado con ETB en un Castillo o Cementerio para ponerlo en su Oro Pagado «como un Oro sin habilidad». Otra carta de P0 o de P1 tiene una disparada de entrada («cuando un Oro entre en juego», «cuando un Aliado entre en juego»).

## DAR literal citado

- `08_glosario.md:99-101`: para disparar entradas o salidas «se consideran las características que tenía la carta en su zona de origen».
- `08_glosario.md` («Convertir»): la carta pasa a ser del tipo indicado y pierde su caja de texto.
- CP-077 / ECL-023 U1: la carta que se convierte al resolverse queda en la zona de su nuevo tipo como una entrada con las características de origen para las disparadas de **otras** cartas y sin ETB propio.

## Interpretación adoptada (decisión U1 del usuario)

La carta buscada **entra en juego** en su Oro Pagado ya convertida en un Oro sin habilidad, bajo el control del buscador (conserva su dueño):

- **Disparadas de entrada de otras cartas:** ven la carta con sus **características de origen** (tipo, habilidad y coste impresos en la zona de la que sale: Castillo o Cementerio). Un observador de «cuando un Oro entre» **no** la ve como Oro; uno de «cuando un Aliado entre» **sí** la ve como Aliado.
- **ETB propio:** **no** se dispara (entra «como un Oro sin habilidad»), igual que el Talismán de CP-077.
- **En juego** sigue siendo un Oro sin habilidad (también si se agrupa a la Reserva); al salir del juego es una copia nueva con sus características impresas. Mientras sea Oro no tiene coste (CP-044, ECL-025 U6).
- Alternativa descartada: ver la carta como un Oro ante los observadores de entrada (la lectura anterior de este CP, que contradecía `08:99-101`) o disparar su ETB propio.

## Contrato técnico

`buscar` con `convertir: {a: oro, sin_habilidad: true}` (solo `destino: oro_pagado`) → `Contexto.convertir_al_entrar` → `efectos._convertir_buscada_al_entrar` (forzado, sin avisos de CP-071). `Game._preparar_etb_lote` trata como entrada «sin ETB propio» a toda carta que llega al lote con una conversión vigente (`cards.conversion_de`): su `tipo` de entrada es el impreso (`definicion.tipo`) y no se captura su ETB; las disparadas de otras cartas se capturan contra ese tipo. Aviso `CP-087` (solo auditoría) por carta convertida al entrar.

## Ruta y pruebas

`tests/test_prevenir_8c2.py` (`BuscarConvertido`, adaptado: observador de Oro no la ve, observador de Aliado sí), `tests/test_cartas_F3_prevenir_8c2.py` (`Duelo`, `Duelo295`) y `tests/test_ecl025.py` (`P1EntradaConvertida`). Registros: [F3_etapa_8C2](../../jugabilidad/F3_etapa_8C2.md) y [F3_ecl025](../../jugabilidad/F3_ecl025.md).

## Dudas abiertas

Ninguna nueva. El tipo de entrada de una carta que, en una futura carta, entrara convertida en un tipo distinto de Oro seguiría la misma regla (características de origen para las disparadas ajenas).
