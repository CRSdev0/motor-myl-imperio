"""Suite de suites con perfiles.

    python tests/run_all.py                      # completo (por defecto)
    python tests/run_all.py --perfil lote --jobs 6
    python tests/run_all.py --perfil nuevo --jobs 6   # solo Dracula
    python tests/run_all.py --perfil libertadores --jobs 6   # solo Libertadores
    python tests/run_all.py --perfil onyria --jobs 6   # solo Onyria
    python tests/run_all.py --perfil smoke
    python tests/run_all.py --suite costes --suite combate_eventos

Con `--jobs > 1`:
  * `robustez_f1`, `fuzz` y `determinismo_hashseed` se trocean por semillas y
    se agregan al final (la cobertura de robustez se comprueba sobre el total);
  * las suites pequenas se agrupan en workers persistentes (perfil `lote` y
    `nuevo`; `completo` las aisla salvo `--agrupar`);
  * se mide cada suite y se compara con `tests/linea_base_tiempos.json`
    (aviso >15 % en las suites largas y >20 % en el resto;
    `--actualizar-tiempos` para regenerar, `--estricto-tiempos` para fallar).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date

if __package__:
    from ._qa_checkpoint import Checkpoint, CheckpointError
else:
    from _qa_checkpoint import Checkpoint, CheckpointError

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUITES = [
    ("unidad", "test_unidad.py", 60),
    ("keywords", "test_keywords.py", 180),
    ("keywords_exhaustivo", "test_keywords_exhaustivo.py", 300),
    ("keyword_reglas", "test_keyword_reglas.py", 180),
    ("reglas", "test_reglas.py", 120),
    ("jugar_cartas", "test_jugar_cartas.py", 200),
    ("limite_activacion", "test_limite_activacion.py", 120),
    ("limite_defecto_dar75", "test_limite_defecto_dar75.py", 120),
    ("efectos_temporales", "test_efectos_temporales.py", 120),
    ("silenciar", "test_silenciar.py", 120),
    ("rendimiento_cache", "test_rendimiento_cache.py", 120),
    ("cache_catalogo_db", "test_cache_catalogo_db.py", 120),
    ("runner_suites", "test_runner_suites.py", 120),
    ("qa_checkpoint", "test_qa_checkpoint.py", 90),
    ("arranque_catalogos_edicion", "test_arranque_catalogos_edicion.py", 90),
    ("veredictos_cli", "test_veredictos_cli.py", 150),
    ("importacion_segura", "test_importacion_segura.py", 120),
    ("botar_simultaneo", "test_botar_simultaneo.py", 90),
    ("ediciones_mixtas", "test_ediciones_mixtas.py", 90),
    ("cruce_titanes_dracula", "test_cruce_titanes_dracula.py", 120),
    ("auditoria_dracula_f01", "test_auditoria_dracula_f01.py", 120),
    ("auditoria_dracula_f03_f04", "test_auditoria_dracula_f03_f04.py", 120),
    ("auditoria_dracula_f05", "test_auditoria_dracula_f05.py", 120),
    ("torneo_competitivo", "test_torneo_competitivo.py", 90),
    ("piloto_torneo_mixto", "test_piloto_torneo_mixto.py", 180),
    ("auditoria_731407", "test_auditoria_731407.py", 120),
    ("auditoria_943117", "test_recopia_943117.py", 90),
    ("sancho_bloqueo", "test_sancho_bloqueo.py", 90),
    ("fision_chestnut_diferida", "test_fision_chestnut_diferida.py", 90),
    ("estaca_chilpilla", "test_estaca_chilpilla.py", 120),
    ("contrato_opciones_paso_c", "test_contrato_opciones_paso_c.py", 120),
    ("importar_titanes", "test_importar_titanes.py", 90),
    ("competitiva_reglas", "test_competitiva_reglas.py", 80),
    ("competitiva_interfaz", "test_competitiva_interfaz.py", 80),
    ("titanes_pulso_mixto", "test_titanes_pulso_mixto.py", 80),
    ("titanes_reimpresiones", "test_titanes_reimpresiones.py", 80),
    ("titanes_destruccion_urbana", "test_titanes_destruccion_urbana.py", 80),
    ("paso_c_fase_final", "test_paso_c_fase_final.py", 120),
    ("paso_b_fase_final", "test_paso_b_fase_final.py", 120),
    ("cartas_F3_silenciar", "test_cartas_F3_silenciar.py", 120),
    ("triggers", "test_triggers.py", 120),
    ("reglas_dictamen", "test_reglas_dictamen.py", 200),
    ("generar_oro", "test_generar_oro.py", 120),
    ("generar_oro_seleccion", "test_generar_oro_seleccion.py", 120),
    ("generar_oro_expiracion", "test_generar_oro_expiracion.py", 120),
    ("generar_oro_auditoria_final", "test_generar_oro_auditoria_final.py", 120),
    ("filtros", "test_filtros.py", 220),
    ("costes", "test_costes.py", 120),
    ("coste_subir", "test_coste_subir.py", 180),
    ("coste_poner_en_castillo", "test_coste_poner_en_castillo.py", 180),
    ("constructores", "test_constructores.py", 120),
    ("elecciones", "test_elecciones.py", 120),
    ("desterrar", "test_desterrar.py", 120),
    ("auditoria_desterrar", "test_auditoria_desterrar.py", 120),
    ("descartar", "test_descartar.py", 120),
    ("auditoria_descartar", "test_auditoria_descartar.py", 120),
    ("cartas_ajenas_buscar_descartar", "test_cartas_ajenas_buscar_descartar.py", 120),
    ("descartar_disparadores", "test_descartar_disparadores.py", 120),
    ("arrastre_armas", "test_arrastre_armas.py", 120),
    ("poner_en_castillo", "test_poner_en_castillo.py", 120),
    ("poner_en_castillo_selector", "test_poner_en_castillo_selector.py", 180),
    ("poner_en_castillo_orden", "test_poner_en_castillo_orden.py", 180),
    ("destruir", "test_destruir.py", 120),
    ("auditoria_destruir", "test_auditoria_destruir.py", 120),
    ("auditoria_subir", "test_auditoria_subir.py", 120),
    ("selector_subir", "test_selector_subir.py", 120),
    ("robar_botar_barajar", "test_robar_botar_barajar.py", 120),
    ("auditoria_botar", "test_auditoria_botar.py", 120),
    ("cartas_botar_nivel1", "test_cartas_botar_nivel1.py", 120),
    # §2.1 residual: oferta/pago de Talismanes con modos y recargos.
    ("oferta_recargos", "test_oferta_recargos.py", 180),
    # Regresiones de partidas forzadas (?2.1 residual, semillas 710803/713410).
    ("partidas_forzadas", "test_partidas_forzadas.py", 300),
    # Verificacion externa fc274ea: respuesta con recargo y redireccion.
    ("verificacion_fc274ea", "test_verificacion_fc274ea.py", 300),
    ("barajar_en_juego", "test_barajar_en_juego.py", 120),
    ("repartir", "test_repartir.py", 120),
    ("barajar_destierro", "test_barajar_destierro.py", 120),
    ("mostrar", "test_mostrar.py", 120),
    # 78 tests, 66-90 s en solitario; con L3 paralela + subagentes llego a
    # 120 s. Margen de carga, no se salta ni se recorta ningun test.
    ("mostrar_auditoria", "test_mostrar_auditoria.py", 240),
    ("mirar", "test_mirar.py", 120),
    ("mirar_trono", "test_mirar_trono.py", 120),
    ("mirar_continuacion", "test_mirar_continuacion.py", 120),
    ("auditoria_mirar_cartas", "auditoria_mirar_cartas.py", 120),
    ("auditoria_robar", "test_auditoria_robar.py", 120),
    ("cartas_robar_nivel1", "test_cartas_robar_nivel1.py", 120),
    ("cartas_robar_nivel2", "test_cartas_robar_nivel2.py", 120),
    ("jugar_sin_coste", "test_jugar_sin_coste.py", 120),
    ("mar_de_azufre", "test_mar_de_azufre.py", 120),
    ("trono_cielo", "test_trono_cielo.py", 120),
    ("trono_faq", "test_trono_faq.py", 120),
    ("libro_revelaciones", "test_libro_revelaciones.py", 120),
    ("jugar_verbo", "test_jugar_verbo.py", 120),
    ("cartas_F3_jugar", "test_cartas_F3_jugar.py", 120),
    ("ecl021", "test_ecl021.py", 120),
    ("convertir", "test_convertir.py", 120),
    ("ecl022", "test_ecl022.py", 120),
    ("convertir_temporal", "test_convertir_temporal.py", 120),
    ("cartas_F3_convertir", "test_cartas_F3_convertir.py", 120),
    ("convertir_concedida", "test_convertir_concedida.py", 120),
    ("cartas_F3_convertir_concedida", "test_cartas_F3_convertir_concedida.py", 120),
    ("convertir_al_resolver", "test_convertir_al_resolver.py", 120),
    ("ecl023", "test_ecl023.py", 120),
    ("cartas_F3_convertir_resolver", "test_cartas_F3_convertir_resolver.py", 120),
    ("prevenir", "test_prevenir.py", 120),
    ("prevenir_evento", "test_prevenir_evento.py", 120),
    ("cartas_F3_prevenir", "test_cartas_F3_prevenir.py", 120),
    ("respuestas_modos", "test_respuestas_modos.py", 120),
    ("cartas_F3_respuestas", "test_cartas_F3_respuestas.py", 120),
    ("prevenir_8c2", "test_prevenir_8c2.py", 120),
    ("cartas_F3_prevenir_8c2", "test_cartas_F3_prevenir_8c2.py", 120),
    ("prevenir_8c3", "test_prevenir_8c3.py", 120),
    ("cartas_F3_prevenir_8c3", "test_cartas_F3_prevenir_8c3.py", 120),
    ("ecl025", "test_ecl025.py", 120),
    ("ecl026", "test_ecl026.py", 120),
    ("f3_cierre", "test_f3_cierre.py", 300),
    ("programas", "test_programas.py", 120),
    ("catalogo_fragmentos", "test_catalogo_fragmentos.py", 120),
    ("cartas_lote0", "test_cartas_lote0.py", 120),
    ("cartas_A10", "test_cartas_A10.py", 120),
    ("cartas_A1", "test_cartas_A1.py", 120),
    ("cartas_A2", "test_cartas_A2.py", 120),
    ("cartas_A3", "test_cartas_A3.py", 120),
    ("cartas_A5", "test_cartas_A5.py", 120),
    ("cartas_A6", "test_cartas_A6.py", 120),
    ("cartas_A7", "test_cartas_A7.py", 120),
    ("cartas_A9", "test_cartas_A9.py", 120),
    ("cartas_A12", "test_cartas_A12.py", 120),
    ("talismanes_declaracion_parcial", "test_talismanes_declaracion_parcial.py", 120),
    ("ecl012_adopciones", "test_ecl012_adopciones.py", 120),
    ("cartas_ecl012", "test_cartas_ecl012.py", 120),
    ("cartas_A4", "test_cartas_A4.py", 120),
    ("cartas_A8", "test_cartas_A8.py", 120),
    ("cartas_ecl011", "test_cartas_ecl011.py", 120),
    ("limite_defecto_disparadas", "test_limite_defecto_disparadas.py", 120),
    ("costes_oleada1", "test_costes_oleada1.py", 120),
    ("modificadores_coste", "test_modificadores_coste.py", 120),
    ("cartas_oleada1_costes", "test_cartas_oleada1_costes.py", 120),
    ("continuas_ampliadas", "test_continuas_ampliadas.py", 120),
    ("permite_jugar_ventanas", "test_permite_jugar_ventanas.py", 120),
    ("condiciones_declarativas", "test_condiciones_declarativas.py", 120),
    ("cartas_oleada1_continuas", "test_cartas_oleada1_continuas.py", 120),
    ("ventanas_turno", "test_ventanas_turno.py", 120),
    ("batalla_opcional", "test_batalla_opcional.py", 120),
    ("jugador_debe_atacar", "test_jugador_ataca.py", 120),
    ("peajes_ataque", "test_peajes_ataque.py", 120),
    ("limites_actfuera", "test_limites_actfuera.py", 120),
    ("cartas_oleada1_turno", "test_cartas_oleada1_turno.py", 120),
    ("cantidades_dinamicas", "test_cantidades_dinamicas.py", 120),
    ("cartas_oleada3_cant", "test_cartas_oleada3_cant.py", 120),
    ("modificar_fuerza", "test_modificar_fuerza.py", 120),
    ("cartas_oleada3_fuerza", "test_cartas_oleada3_fuerza.py", 120),
    ("marca_cronologica", "test_marca_cronologica.py", 90),
    ("transformacion_recargo", "test_transformacion_recargo.py", 90),
    ("historial_turno", "test_historial_turno.py", 120),
    ("historial_viaje", "test_historial_viaje.py", 120),
    ("cartas_oleada3_hist", "test_cartas_oleada3_hist.py", 120),
    ("disparadores_movimiento", "test_disparadores_movimiento.py", 120),
    ("cartas_oleada3_trigmov", "test_cartas_oleada3_trigmov.py", 180),
    ("miguel", "test_miguel.py", 120),
    ("ecl027", "test_ecl027.py", 180),
    ("ecl028", "test_ecl028.py", 180),
    ("ecl029", "test_ecl029.py", 180),
    ("ecl030", "test_ecl030.py", 180),
    ("disparadores_kwtemp", "test_disparadores_kwtemp.py", 120),
    ("cartas_oleada3_kwtemp", "test_cartas_oleada3_kwtemp.py", 120),
    ("ctortal", "test_ctortal.py", 120),
    ("cartas_oleada3_ctortal", "test_cartas_oleada3_ctortal.py", 180),
    ("dano_modificadores", "test_dano_modificadores.py", 120),
    ("dano_destino", "test_dano_destino.py", 120),
    ("dano_supresion", "test_dano_supresion.py", 120),
    ("combate_eventos", "test_combate_eventos.py", 120),
    ("momentos_fase", "test_momentos_fase.py", 120),
    ("control_ganar", "test_control_ganar.py", 120),
    ("contcem", "test_contcem.py", 120),
    ("nombrar", "test_nombrar.py", 120),
    ("eligerival", "test_eligerival.py", 120),
    ("purificar", "test_purificar.py", 120),
    ("espada_orden", "test_espada_orden.py", 120),
    ("pozo_impuro", "test_pozo_impuro.py", 120),
    ("clamor", "test_clamor.py", 120),
    ("rito_bandido", "test_rito_bandido.py", 120),
    ("stonehenge", "test_stonehenge.py", 120),
    ("baphomet", "test_baphomet.py", 120),
    ("gog", "test_gog.py", 120),
    ("turiel", "test_turiel.py", 120),
    ("sem", "test_sem.py", 120),
    ("titan_abismal", "test_titan_abismal.py", 120),
    ("morgana", "test_morgana.py", 120),
    ("wyrm", "test_wyrm.py", 120),
    ("salmon", "test_salmon.py", 120),
    ("jinete_peste", "test_jinete_peste.py", 120),
    ("nephilim", "test_nephilim.py", 120),
    ("sexto_sello", "test_sexto_sello.py", 120),
    ("valac", "test_valac.py", 120),
    ("angel_miguel", "test_angel_miguel.py", 120),
    ("jinete_muerte", "test_jinete_muerte.py", 120),
    ("monte_herman", "test_monte_herman.py", 120),
    ("cuerno_titan", "test_cuerno_titan.py", 120),
    ("juicio_vigilantes", "test_juicio_vigilantes.py", 120),
    ("versalles", "test_versalles.py", 120),
    ("espada_divina", "test_espada_divina.py", 120),
    ("escamas_azi", "test_escamas_azi.py", 120),
    ("cesares", "test_cesares.py", 120),
    ("adan", "test_adan.py", 120),
    ("serafurgia", "test_serafurgia.py", 120),
    ("samael", "test_samael.py", 120),
    ("manipular_destino", "test_manipular_destino.py", 120),
    ("ultima_bestia", "test_ultima_bestia.py", 120),
    ("rafael", "test_rafael.py", 120),
    ("sacrificio_solar", "test_sacrificio_solar.py", 120),
    ("lucha_celestial", "test_lucha_celestial.py", 120),
    ("cuarto_sello", "test_cuarto_sello.py", 120),
    ("voces_hielo", "test_voces_hielo.py", 120),
    ("nimrod", "test_nimrod.py", 120),
    ("marchosias", "test_marchosias.py", 120),
    ("remates_lote2", "test_remates_lote2.py", 120),
    ("remates_lote2b", "test_remates_lote2b.py", 120),
    ("remates_lote2c", "test_remates_lote2c.py", 120),
    ("remates_lote2d", "test_remates_lote2d.py", 120),
    ("behemot", "test_behemot.py", 120),
    ("canto_serafin", "test_canto_serafin.py", 120),
    ("paladin_david", "test_paladin_david.py", 120),
    ("el_abismo", "test_el_abismo.py", 120),
    ("garras_demonio", "test_garras_demonio.py", 120),
    ("el_arca", "test_el_arca.py", 120),
    ("cam", "test_cam.py", 120),
    ("arco_triunfo", "test_arco_triunfo.py", 120),
    ("marcados_belial", "test_marcados_belial.py", 120),
    ("huitzilin_anfibios", "test_huitzilin_anfibios.py", 120),
    ("quinto_colmillo", "test_quinto_colmillo.py", 120),
    ("vigilantes_revision", "test_vigilantes_revision.py", 120),
    ("titanes_revision", "test_titanes_revision.py", 120),
    ("envidia_espejo_mixto", "test_envidia_espejo_mixto.py", 120),
    ("interacciones_vigilantes_mixtas", "test_interacciones_vigilantes_mixtas.py", 300),
    ("valefor", "test_valefor.py", 120),
    ("arturo", "test_arturo.py", 120),
    ("danel", "test_danel.py", 120),
    ("tercer_sello", "test_tercer_sello.py", 120),
    ("azi", "test_azi.py", 120),
    ("heracles", "test_heracles.py", 120),
    ("falso_profeta", "test_falso_profeta.py", 120),
    ("gran_diluvio", "test_gran_diluvio.py", 120),
    ("ira_de_dios", "test_ira_de_dios.py", 120),
    ("identidad_continuidad", "test_identidad_continuidad.py", 120),
    ("identidad_redireccion", "test_identidad_redireccion.py", 120),
    ("ventanas_pago_oro", "test_ventanas_pago_oro.py", 120),
    ("angelus", "test_angelus.py", 120),
    ("canaan", "test_canaan.py", 120),
    ("armadura_celestial", "test_armadura_celestial.py", 120),
    ("rugido_titan", "test_rugido_titan.py", 120),
    ("matusalen", "test_matusalen.py", 120),
    ("matusalen_chestnut", "test_matusalen_chestnut.py", 120),
    ("conocimiento_prohibido", "test_conocimiento_prohibido.py", 120),
    ("ragnarok", "test_ragnarok.py", 120),
    ("acabar_la_esperanza", "test_acabar_la_esperanza.py", 120),
    ("escritura_sagrada", "test_escritura_sagrada.py", 120),
    ("mammon", "test_mammon.py", 120),
    ("expulsar_el_mal", "test_expulsar_el_mal.py", 120),
    ("tanin", "test_tanin.py", 120),
    ("bandido_egipcio", "test_bandido_egipcio.py", 120),
    ("cush", "test_cush.py", 120),
    ("tumba_esperanza", "test_tumba_esperanza.py", 120),
    ("hem_hem_real", "test_hem_hem_real.py", 120),
    ("altar_moloch", "test_altar_moloch.py", 120),
    ("arcanistas", "test_arcanistas.py", 120),
    ("antipas", "test_antipas.py", 120),
    ("daga_del_bandido", "test_daga_del_bandido.py", 120),
    ("lahmu_inmortal", "test_lahmu_inmortal.py", 120),
    ("principe_ur_nammu", "test_principe_ur_nammu.py", 120),
    ("eva", "test_eva.py", 120),
    ("noe", "test_noe.py", 120),
    ("lilith", "test_lilith.py", 120),
    ("monte_meguido", "test_monte_meguido.py", 120),
    ("gran_descenso", "test_c019_gran_descenso.py", 120),
    ("septimo_sello", "test_c042_septimo_sello.py", 120),
    ("juicio_metatron", "test_c101_juicio_metatron.py", 120),
    ("despertar_behemot", "test_c135_despertar_behemot.py", 120),
    ("trono_dragon", "test_trono_dragon.py", 120),
    ("gran_dragon", "test_gran_dragon.py", 120),
    ("libro_enoc", "test_libro_enoc.py", 120),
    ("pacto_sangriento", "test_pacto_sangriento.py", 120),
    ("cartas_batchL", "test_cartas_batchL.py", 120),
    ("cartas_batchN", "test_cartas_batchN.py", 120),
    ("c256_cannon_helios", "test_c256_cannon_helios.py", 120),
    ("c262_terminal_p12", "test_c262_terminal_p12.py", 120),
    ("terminal_lider_onyria", "test_terminal_lider.py", 120),
    ("c268_jinete_hambre", "test_c268_jinete_hambre.py", 120),
    ("c274_jugando_demonio", "test_c274_jugando_demonio.py", 120),
    ("c282_guerrillero", "test_c282_guerrillero.py", 120),
    ("c297_cambiar_tamano", "test_c297_cambiar_tamano.py", 120),
    ("estirpe_maldita", "test_estirpe_maldita.py", 120),
    ("marca_bestia", "test_marca_bestia.py", 120),
    ("grimorio", "test_grimorio.py", 120),
    ("asmodeus", "test_asmodeus.py", 120),
    ("elias", "test_elias.py", 120),
    ("caos", "test_caos.py", 120),
    ("guerra_celestial", "test_guerra_celestial.py", 120),
    ("cartas_sueltas", "test_cartas_sueltas.py", 120),
    ("filtro_declarativo", "test_filtro_declarativo.py", 120),
    ("cartas_oleada3_dano", "test_cartas_oleada3_dano.py", 120),
    ("agrupar_efecto", "test_agrupar_efecto.py", 120),
    ("exhumar", "test_exhumar.py", 120),
    ("cartas_F3_agrupar_exhumar", "test_cartas_F3_agrupar_exhumar.py", 120),
    ("momentos_defecto", "test_momentos_defecto.py", 120),
    ("salida_apnap", "test_salida_apnap.py", 120),
    ("ecl015", "test_ecl015.py", 120),
    ("ecl016", "test_ecl016.py", 120),
    ("ecl015_eventos", "test_ecl015_eventos.py", 120),
    ("ecl017", "test_ecl017.py", 120),
    ("ecl018", "test_ecl018.py", 120),
    ("ecl017b", "test_ecl017b.py", 120),
    ("u1_objetivos", "test_u1_objetivos.py", 120),
    ("ecl019", "test_ecl019.py", 120),
    ("ecl019b", "test_ecl019b.py", 120),
    ("auditoria_buscar", "test_auditoria_buscar.py", 180),
    ("auditoria_habilidades", "test_auditoria_habilidades.py", 120),
    ("auditoria_habilidades_catalogo", "test_auditoria_habilidades_catalogo.py", 120),
    ("portar_armas_ab", "test_portar_armas_ab.py", 120),
    ("portar_armas_b5", "test_portar_armas_b5.py", 120),
    ("c_bloque_aceptados", "test_c_bloque_aceptados.py", 120),
    ("c5a_lote", "test_c5a_lote.py", 120),
    ("armas_silencio_p1", "test_armas_silencio_p1.py", 120),
    ("fb_pa_complementaria_v", "test_fb_pa_complementaria_v.py", 120),
    ("md_pa_interacciones", "test_md_pa_interacciones.py", 180),
    ("dracula_terreno", "test_dracula_terreno.py", 120),
    ("dracula_cobertura", "test_dracula_cobertura.py", 120),
    ("dracula_lote_01", "test_lote_dracula_01.py", 120),
    ("dracula_lote_02", "test_lote_dracula_02.py", 120),
    ("dracula_lote_03", "test_lote_dracula_03.py", 120),
    ("dracula_lote_04", "test_lote_dracula_04.py", 120),
    ("dracula_lote_05", "test_lote_dracula_05.py", 120),
    ("dracula_lote_06", "test_lote_dracula_06.py", 120),
    ("dracula_lote_07", "test_lote_dracula_07.py", 120),
    ("dracula_lote_08", "test_lote_dracula_08.py", 120),
    ("dracula_lote_09", "test_lote_dracula_09.py", 120),
    ("dracula_lote_10", "test_lote_dracula_10.py", 120),
    ("dracula_lote_11", "test_lote_dracula_11.py", 120),
    ("dracula_lote_12", "test_lote_dracula_12.py", 120),
    ("dracula_lote_13", "test_lote_dracula_13.py", 120),
    ("dracula_lote_14", "test_lote_dracula_14.py", 120),
    ("dracula_lote_15", "test_lote_dracula_15.py", 120),
    ("dracula_lote_16", "test_lote_dracula_16.py", 120),
    ("dracula_lote_17", "test_lote_dracula_17.py", 120),
    ("dracula_lote_18", "test_lote_dracula_18.py", 120),
    ("dracula_lote_19", "test_lote_dracula_19.py", 120),
    ("dracula_lote_20", "test_lote_dracula_20.py", 120),
    ("dracula_lote_21", "test_lote_dracula_21.py", 120),
    ("dracula_lote_22", "test_lote_dracula_22.py", 120),
    ("dracula_lote_23", "test_lote_dracula_23.py", 120),
    ("dracula_lote_24", "test_lote_dracula_24.py", 120),
    ("dracula_lote_25", "test_lote_dracula_25.py", 120),
    ("dracula_lote_26", "test_lote_dracula_26.py", 120),
    ("dracula_lote_27", "test_lote_dracula_27.py", 120),
    ("dracula_lote_28", "test_lote_dracula_28.py", 120),
    ("dracula_lote_29", "test_lote_dracula_29.py", 120),
    ("dracula_lote_30", "test_lote_dracula_30.py", 120),
    ("dracula_lote_31", "test_lote_dracula_31.py", 120),
    ("dracula_lote_32", "test_lote_dracula_32.py", 120),
    ("dracula_lote_33", "test_lote_dracula_33.py", 120),
    ("dracula_lote_34", "test_lote_dracula_34.py", 120),
    ("dracula_lote_35", "test_lote_dracula_35.py", 120),
    ("dracula_lote_36", "test_lote_dracula_36.py", 120),
    ("dracula_lote_37", "test_lote_dracula_37.py", 120),
    ("dracula_lote_38", "test_lote_dracula_38.py", 120),
    ("dracula_lote_39", "test_lote_dracula_39.py", 120),
    ("dracula_lote_40", "test_lote_dracula_40.py", 120),
    ("dracula_lote_41", "test_lote_dracula_41.py", 120),
    ("dracula_lote_42", "test_lote_dracula_42.py", 120),
    ("dracula_lote_43", "test_lote_dracula_43.py", 120),
    ("dracula_lote_44", "test_lote_dracula_44.py", 120),
    ("dracula_lote_45", "test_lote_dracula_45.py", 120),
    ("dracula_lote_46", "test_lote_dracula_46.py", 120),
    ("dracula_lote_47", "test_lote_dracula_47.py", 120),
    ("dracula_lote_48", "test_lote_dracula_48.py", 120),
    ("dracula_lote_49", "test_lote_dracula_49.py", 120),
    ("dracula_lote_50", "test_lote_dracula_50.py", 120),
    ("dracula_lote_51", "test_lote_dracula_51.py", 120),
    ("dracula_lote_52", "test_lote_dracula_52.py", 120),
    ("dracula_lote_53", "test_lote_dracula_53.py", 120),
    ("dracula_lote_54", "test_lote_dracula_54.py", 120),
    ("dracula_lote_55", "test_lote_dracula_55.py", 120),
    ("dracula_lote_56", "test_lote_dracula_56.py", 120),
    ("dracula_lote_57", "test_lote_dracula_57.py", 120),
    ("dracula_lote_58", "test_lote_dracula_58.py", 120),
    ("dracula_lote_59", "test_lote_dracula_59.py", 120),
    ("dracula_lote_60", "test_lote_dracula_60.py", 120),
    ("dracula_lote_61", "test_lote_dracula_61.py", 120),
    ("dracula_lote_62", "test_lote_dracula_62.py", 120),
    ("dracula_lote_63", "test_lote_dracula_63.py", 120),
    ("dracula_lote_64", "test_lote_dracula_64.py", 120),
    ("dracula_lote_65", "test_lote_dracula_65.py", 120),
    ("dracula_lote_66", "test_lote_dracula_66.py", 120),
    ("dracula_lote_67", "test_lote_dracula_67.py", 120),
    ("dracula_white_worm_coste_mixto", "test_white_worm_coste.py", 90),
    ("dracula_lote_68", "test_lote_dracula_68.py", 120),
    ("dracula_lote_69", "test_lote_dracula_69.py", 120),
    ("dracula_lote_70", "test_lote_dracula_70.py", 120),
    ("dracula_lote_71", "test_lote_dracula_71.py", 120),
    ("dracula_lote_72", "test_lote_dracula_72.py", 120),
    ("dracula_lote_73", "test_lote_dracula_73.py", 120),
    ("dracula_lote_74", "test_lote_dracula_74.py", 120),
    ("dracula_lote_75", "test_lote_dracula_75.py", 120),
    ("dracula_lote_76", "test_lote_dracula_76.py", 120),
    ("dracula_lote_77", "test_lote_dracula_77.py", 120),
    ("dracula_lote_78", "test_lote_dracula_78.py", 120),
    ("dracula_lote_79", "test_lote_dracula_79.py", 120),
    ("dracula_lote_80", "test_lote_dracula_80.py", 120),
    ("bloqueo_obligatorio", "test_bloqueo_obligatorio.py", 120),
    ("dracula_lote_81", "test_lote_dracula_81.py", 120),
    ("dracula_lote_82", "test_lote_dracula_82.py", 120),
    ("dracula_lote_83", "test_lote_dracula_83.py", 120),
    ("dracula_lote_84", "test_lote_dracula_84.py", 120),
    ("dracula_lote_85", "test_lote_dracula_85.py", 120),
    ("dracula_lote_86", "test_lote_dracula_86.py", 120),
    ("dracula_lote_87", "test_lote_dracula_87.py", 120),
    ("dracula_lote_88", "test_lote_dracula_88.py", 120),
    ("dracula_lote_89", "test_lote_dracula_89.py", 120),
    ("dracula_lote_90", "test_lote_dracula_90.py", 120),
    ("dracula_lote_91", "test_lote_dracula_91.py", 120),
    ("dracula_lote_92", "test_lote_dracula_92.py", 120),
    ("dracula_lote_93", "test_lote_dracula_93.py", 120),
    ("dracula_lote_94", "test_lote_dracula_94.py", 120),
    ("dracula_lote_95", "test_lote_dracula_95.py", 120),
    ("dracula_lote_96", "test_lote_dracula_96.py", 120),
    ("dracula_lote_97", "test_lote_dracula_97.py", 120),
    ("oro_jugar_o_activar", "test_oro_jugar_o_activar.py", 120),
    ("usar_etb", "test_usar_etb.py", 120),
    ("cancelar_prohibir_nombre", "test_cancelar_prohibir_nombre.py", 120),
    ("dracula_lote_99", "test_lote_dracula_99.py", 120),
    ("dracula_lote_100", "test_lote_dracula_100.py", 120),
    ("dracula_lote_101", "test_lote_dracula_101.py", 120),
    ("dracula_lote_102", "test_lote_dracula_102.py", 120),
    ("reduccion_coste_carta", "test_reduccion_coste_carta.py", 120),
    ("dracula_lote_103", "test_lote_dracula_103.py", 120),
    ("refs_en_si_activadas", "test_refs_en_si_activadas.py", 120),
    ("respuesta_aliado_destruido", "test_respuesta_aliado_destruido.py", 120),
    ("pagar_hasta_dinamico", "test_pagar_hasta_dinamico.py", 120),
    ("dracula_lote_104", "test_lote_dracula_104.py", 120),
    ("dracula_lote_105", "test_lote_dracula_105.py", 120),
    ("dracula_lote_106", "test_lote_dracula_106.py", 120),
    ("dracula_lote_107", "test_lote_dracula_107.py", 120),
    ("dracula_lote_108", "test_lote_dracula_108.py", 120),
    ("dracula_lote_109", "test_lote_dracula_109.py", 120),
    ("dracula_lote_110", "test_lote_dracula_110.py", 120),
    ("dracula_lote_111", "test_lote_dracula_111.py", 120),
    ("dracula_lote_112", "test_lote_dracula_112.py", 120),
    ("dracula_lote_113", "test_lote_dracula_113.py", 120),
    ("dracula_lote_114", "test_lote_dracula_114.py", 120),
    ("dracula_lote_115", "test_lote_dracula_115.py", 120),
    ("dracula_lote_116", "test_lote_dracula_116.py", 120),
    ("dracula_lote_117", "test_lote_dracula_117.py", 120),
    ("dracula_lote_118", "test_lote_dracula_118.py", 120),
    ("dracula_lote_119", "test_lote_dracula_119.py", 120),
    ("dracula_lote_120", "test_lote_dracula_120.py", 120),
    ("dracula_lote_121", "test_lote_dracula_121.py", 120),
    ("dracula_lote_122", "test_lote_dracula_122.py", 120),
    ("dracula_lote_123", "test_lote_dracula_123.py", 120),
    ("dracula_lote_124", "test_lote_dracula_124.py", 120),
    ("dracula_lote_125", "test_lote_dracula_125.py", 120),
    ("dracula_lote_126", "test_lote_dracula_126.py", 120),
    ("dracula_lote_127", "test_lote_dracula_127.py", 120),
    ("dracula_lote_128", "test_lote_dracula_128.py", 120),
    ("dracula_lote_129", "test_lote_dracula_129.py", 120),
    ("dracula_lote_130", "test_lote_dracula_130.py", 120),
    ("dracula_lote_131", "test_lote_dracula_131.py", 120),
    ("dracula_lote_132", "test_lote_dracula_132.py", 120),
    ("dracula_lote_133", "test_lote_dracula_133.py", 120),
    ("dracula_lote_134", "test_lote_dracula_134.py", 120),
    ("dracula_lote_135", "test_lote_dracula_135.py", 120),
    ("libertadores_terreno", "test_libertadores_terreno.py", 120),
    ("libertadores_cobertura", "test_libertadores_cobertura.py", 120),
    ("libertadores_lote_01", "test_lote_libertadores_01.py", 120),
    ("libertadores_lote_02", "test_lote_libertadores_02.py", 120),
    ("libertadores_lote_03", "test_lote_libertadores_03.py", 120),
    ("libertadores_lote_04", "test_lote_libertadores_04.py", 120),
    ("libertadores_lote_05", "test_lote_libertadores_05.py", 120),
    ("libertadores_lote_06", "test_lote_libertadores_06.py", 120),
    ("libertadores_lote_07", "test_lote_libertadores_07.py", 120),
    ("libertadores_lote_08", "test_lote_libertadores_08.py", 120),
    ("libertadores_lote_09", "test_lote_libertadores_09.py", 120),
    ("libertadores_lote_10", "test_lote_libertadores_10.py", 120),
    ("libertadores_lote_11", "test_lote_libertadores_11.py", 120),
    ("libertadores_lote_12", "test_lote_libertadores_12.py", 120),
    ("libertadores_lote_13", "test_lote_libertadores_13.py", 120),
    ("libertadores_lote_14", "test_lote_libertadores_14.py", 120),
    ("libertadores_lote_15", "test_lote_libertadores_15.py", 120),
    ("libertadores_lote_16", "test_lote_libertadores_16.py", 120),
    ("libertadores_lote_17", "test_lote_libertadores_17.py", 120),
    ("libertadores_lote_18", "test_lote_libertadores_18.py", 120),
    ("libertadores_lote_19", "test_lote_libertadores_19.py", 120),
    ("libertadores_lote_20", "test_lote_libertadores_20.py", 120),
    ("libertadores_lote_21", "test_lote_libertadores_21.py", 120),
    ("libertadores_lote_22", "test_lote_libertadores_22.py", 120),
    ("libertadores_lote_23", "test_lote_libertadores_23.py", 120),
    ("libertadores_lote_24", "test_lote_libertadores_24.py", 120),
    ("libertadores_lote_25", "test_lote_libertadores_25.py", 120),
    ("libertadores_lote_26", "test_lote_libertadores_26.py", 120),
    ("libertadores_lote_27", "test_lote_libertadores_27.py", 120),
    ("libertadores_lote_28", "test_lote_libertadores_28.py", 120),
    ("libertadores_lote_29", "test_lote_libertadores_29.py", 120),
    ("libertadores_lote_30", "test_lote_libertadores_30.py", 120),
    ("libertadores_lote_31", "test_lote_libertadores_31.py", 120),
    ("libertadores_lote_32", "test_lote_libertadores_32.py", 120),
    ("libertadores_lote_33", "test_lote_libertadores_33.py", 120),
    ("libertadores_destierro_declaracion", "test_destierro_declaracion_libertadores.py", 90),
    ("libertadores_gurzil_pan", "test_gurzil_pan.py", 90),
    ("libertadores_chakram_mano_mixta", "test_chakram_mano_mixta.py", 90),
    ("libertadores_lote_34", "test_lote_libertadores_34.py", 120),
    ("libertadores_lote_35", "test_lote_libertadores_35.py", 120),
    ("libertadores_lote_36", "test_lote_libertadores_36.py", 120),
    ("libertadores_lote_37", "test_lote_libertadores_37.py", 120),
    ("libertadores_lote_38", "test_lote_libertadores_38.py", 120),
    ("libertadores_lote_39", "test_lote_libertadores_39.py", 120),
    ("libertadores_lote_40", "test_lote_libertadores_40.py", 120),
    ("libertadores_lote_41", "test_lote_libertadores_41.py", 120),
    ("libertadores_lote_42", "test_lote_libertadores_42.py", 120),
    ("libertadores_lote_43", "test_lote_libertadores_43.py", 120),
    ("libertadores_lote_44", "test_lote_libertadores_44.py", 120),
    ("libertadores_lote_45", "test_lote_libertadores_45.py", 120),
    ("libertadores_lote_46", "test_lote_libertadores_46.py", 120),
    ("libertadores_lote_47", "test_lote_libertadores_47.py", 120),
    ("libertadores_lote_48", "test_lote_libertadores_48.py", 120),
    ("libertadores_lote_49", "test_lote_libertadores_49.py", 120),
    ("libertadores_lote_50", "test_lote_libertadores_50.py", 120),
    ("libertadores_lote_51", "test_lote_libertadores_51.py", 120),
    ("libertadores_lote_52", "test_lote_libertadores_52.py", 120),
    ("libertadores_lote_53", "test_lote_libertadores_53.py", 120),
    ("libertadores_lote_54", "test_lote_libertadores_54.py", 120),
    ("libertadores_lote_55", "test_lote_libertadores_55.py", 120),
    ("libertadores_lote_56", "test_lote_libertadores_56.py", 120),
    ("libertadores_lote_57", "test_lote_libertadores_57.py", 120),
    ("libertadores_lote_58", "test_lote_libertadores_58.py", 120),
    ("libertadores_lote_59", "test_lote_libertadores_59.py", 120),
    ("libertadores_lote_60", "test_lote_libertadores_60.py", 120),
    ("libertadores_lote_61", "test_lote_libertadores_61.py", 120),
    ("libertadores_lote_62", "test_lote_libertadores_62.py", 120),
    ("libertadores_lote_63", "test_lote_libertadores_63.py", 120),
    ("libertadores_lote_64", "test_lote_libertadores_64.py", 120),
    ("libertadores_lote_65", "test_lote_libertadores_65.py", 120),
    ("libertadores_lote_66", "test_lote_libertadores_66.py", 120),
    ("libertadores_lote_67", "test_lote_libertadores_67.py", 120),
    ("libertadores_lote_68", "test_lote_libertadores_68.py", 120),
    ("libertadores_lote_69", "test_lote_libertadores_69.py", 120),
    ("libertadores_lote_70", "test_lote_libertadores_70.py", 120),
    ("libertadores_lote_71", "test_lote_libertadores_71.py", 120),
    ("libertadores_lote_72", "test_lote_libertadores_72.py", 120),
    ("libertadores_lote_73", "test_lote_libertadores_73.py", 120),
    ("libertadores_lote_74", "test_lote_libertadores_74.py", 120),
    ("libertadores_lote_75", "test_lote_libertadores_75.py", 120),
    ("libertadores_lote_76", "test_lote_libertadores_76.py", 120),
    ("libertadores_lote_77", "test_lote_libertadores_77.py", 120),
    ("libertadores_lote_78", "test_lote_libertadores_78.py", 120),
    ("libertadores_lote_79", "test_lote_libertadores_79.py", 120),
    ("libertadores_lote_80", "test_lote_libertadores_80.py", 120),
    ("libertadores_lote_81", "test_lote_libertadores_81.py", 120),
    ("libertadores_lote_82", "test_lote_libertadores_82.py", 120),
    ("libertadores_lote_83", "test_lote_libertadores_83.py", 120),
    ("libertadores_lote_85", "test_lote_libertadores_85.py", 120),
    ("libertadores_lote_86", "test_lote_libertadores_86.py", 120),
    ("libertadores_lote_87", "test_lote_libertadores_87.py", 120),
    ("libertadores_lote_88", "test_lote_libertadores_88.py", 120),
    ("libertadores_lote_89", "test_lote_libertadores_89.py", 120),
    ("libertadores_lote_90", "test_lote_libertadores_90.py", 120),
    ("libertadores_lote_91", "test_lote_libertadores_91.py", 120),
    ("libertadores_lote_92", "test_lote_libertadores_92.py", 120),
    ("libertadores_lote_93", "test_lote_libertadores_93.py", 120),
    ("libertadores_lote_94", "test_lote_libertadores_94.py", 120),
    ("libertadores_lote_95", "test_lote_libertadores_95.py", 120),
    ("libertadores_lote_96", "test_lote_libertadores_96.py", 120),
    ("libertadores_lote_97", "test_lote_libertadores_97.py", 120),
    ("libertadores_lote_98", "test_lote_libertadores_98.py", 120),
    ("libertadores_lote_99", "test_lote_libertadores_99.py", 120),
    ("libertadores_lote_100", "test_lote_libertadores_100.py", 120),
    ("libertadores_lote_101", "test_lote_libertadores_101.py", 120),
    ("libertadores_lote_102", "test_lote_libertadores_102.py", 120),
    ("libertadores_lote_103", "test_lote_libertadores_103.py", 120),
    ("libertadores_lote_104", "test_lote_libertadores_104.py", 120),
    ("libertadores_lote_105", "test_lote_libertadores_105.py", 120),
    ("libertadores_lote_106", "test_lote_libertadores_106.py", 120),
    ("libertadores_lote_107", "test_lote_libertadores_107.py", 120),
    ("libertadores_lote_108", "test_lote_libertadores_108.py", 120),
    ("libertadores_lote_109", "test_lote_libertadores_109.py", 120),
    ("libertadores_lote_110", "test_lote_libertadores_110.py", 120),
    ("libertadores_lote_111", "test_lote_libertadores_111.py", 120),
    ("libertadores_lote_112", "test_lote_libertadores_112.py", 120),
    ("libertadores_lote_113", "test_lote_libertadores_113.py", 120),
    ("libertadores_lote_114", "test_lote_libertadores_114.py", 120),
    ("libertadores_lote_115", "test_lote_libertadores_115.py", 120),
    ("libertadores_lote_116", "test_lote_libertadores_116.py", 120),
    ("libertadores_lote_117", "test_lote_libertadores_117.py", 120),
    ("libertadores_lote_118", "test_lote_libertadores_118.py", 120),
    ("libertadores_lote_119", "test_lote_libertadores_119.py", 120),
    ("libertadores_lote_120", "test_lote_libertadores_120.py", 120),
    ("libertadores_lote_121", "test_lote_libertadores_121.py", 120),
    ("libertadores_lote_122", "test_lote_libertadores_122.py", 120),
    ("libertadores_faq", "test_libertadores_faq.py", 120),
    ("sondeo_dracula", "test_sondeo_dracula.py", 120),
    ("sondeo_libertadores", "test_sondeo_libertadores.py", 120),
    ("sondeo_onyria", "test_sondeo_onyria.py", 120),
    ("onyria_terreno", "test_onyria_terreno.py", 120),
    ("onyria_cobertura", "test_onyria_cobertura.py", 120),
    ("onyria_lote_01", "test_lote_onyria_01.py", 120),
    ("onyria_lote_02", "test_lote_onyria_02.py", 120),
    ("onyria_lote_03", "test_lote_onyria_03.py", 120),
    ("onyria_lote_04", "test_lote_onyria_04.py", 120),
    ("onyria_lote_05", "test_lote_onyria_05.py", 120),
    ("onyria_lote_06", "test_lote_onyria_06.py", 120),
    ("onyria_lote_07", "test_lote_onyria_07.py", 120),
    ("onyria_lote_08", "test_lote_onyria_08.py", 120),
    ("onyria_lote_09", "test_lote_onyria_09.py", 120),
    ("onyria_lote_10", "test_lote_onyria_10.py", 120),
    ("onyria_lote_11", "test_lote_onyria_11.py", 120),
    ("onyria_lote_12", "test_lote_onyria_12.py", 120),
    ("onyria_lote_13", "test_lote_onyria_13.py", 120),
    ("onyria_lote_14", "test_lote_onyria_14.py", 120),
    ("onyria_lote_15", "test_lote_onyria_15.py", 120),
    ("onyria_lote_16", "test_lote_onyria_16.py", 120),
    ("onyria_lote_17", "test_lote_onyria_17.py", 120),
    ("onyria_lote_18", "test_lote_onyria_18.py", 120),
    ("onyria_lote_19", "test_lote_onyria_19.py", 120),
    ("onyria_lote_20", "test_lote_onyria_20.py", 120),
    ("onyria_lote_21", "test_lote_onyria_21.py", 120),
    ("onyria_lote_22", "test_lote_onyria_22.py", 120),
    ("onyria_sublote_f3a", "test_sublote_onyria_f3a.py", 120),
    ("onyria_sublote_f3b", "test_sublote_onyria_f3b.py", 120),
    ("onyria_sublote_f3c", "test_sublote_onyria_f3c.py", 120),
    ("onyria_sublote_f3d", "test_sublote_onyria_f3d.py", 120),
    ("onyria_sublote_f3e", "test_sublote_onyria_f3e.py", 120),
    ("onyria_sublote_f3f", "test_sublote_onyria_f3f.py", 120),
    ("onyria_sublote_f3g", "test_sublote_onyria_f3g.py", 120),
    ("onyria_sublote_f4a", "test_sublote_onyria_f4a.py", 120),
    ("onyria_sublote_f4b", "test_sublote_onyria_f4b.py", 120),
    ("onyria_sublote_f4c", "test_sublote_onyria_f4c.py", 120),
    ("onyria_sublote_f4d", "test_sublote_onyria_f4d.py", 120),
    ("onyria_regresiones_4h", "test_regresiones_onyria_4h.py", 120),
    ("nucleo_131", "test_nucleo_131_respuestas_anular.py", 180),
    ("nucleo_135", "test_nucleo_135_replay.py", 180),
    ("nucleo_pesados_det", "test_nucleo_pesados_determinismo.py", 240),
    ("nucleo_135_estres", "test_nucleo_135_estres.py", 240),
    ("nucleo_134_estres", "test_nucleo_134_estres.py", 240),
    ("nucleo_131_estres", "test_nucleo_131_estres.py", 240),
    ("nucleo_134", "test_nucleo_134_afectado.py", 180),
    ("nucleo_130", "test_nucleo_130_dano_aliado.py", 180),
    ("nucleo_1030", "test_nucleo_1030_activar_fuera.py", 180),
    ("regresiones_simulacion", "test_regresiones_simulacion_compuestas.py", 120),
    ("buscar_costes_adicionales", "test_buscar_costes_adicionales.py", 120),
    ("buscar_oro_pagado", "test_buscar_oro_pagado.py", 120),
    ("poner_en_oro_pagado", "test_poner_en_oro_pagado.py", 120),
    ("poner_en_oro_pagado_selector", "test_poner_en_oro_pagado_selector.py", 180),
    ("poner_en_juego", "test_poner_en_juego.py", 120),
    ("poner_en_juego_selector", "test_poner_en_juego_selector.py", 180),
    ("poner_en_juego_disparadores", "test_poner_en_juego_disparadores.py", 180),
    ("poner_en_juego_etapa5", "test_poner_en_juego_etapa5.py", 180),
    ("criterios_provisionales_eventos", "test_criterios_provisionales_eventos.py", 120),
    ("trazabilidad_criterios", "test_trazabilidad_criterios.py", 120),
    ("buscar_jugar", "test_buscar_jugar.py", 120),
    ("buscar_jugar_armas", "test_buscar_jugar_armas.py", 120),
    ("buscar_jugar_talismanes", "test_buscar_jugar_talismanes.py", 120),
    ("f1_control", "test_f1_control.py", 120),
    ("talismanes_ordinarios", "test_talismanes_ordinarios.py", 120),
    ("guerra_prioridad", "test_guerra_prioridad.py", 120),
    ("talismanes_objetivos", "test_talismanes_objetivos.py", 120),
    ("paso_d", "test_paso_d.py", 600),
    ("anular", "test_anular.py", 120),
    ("cancelar", "test_cancelar.py", 120),
    ("paso_d_disparadas", "test_paso_d_disparadas.py", 120),
    ("robustez_f1", "test_robustez_f1.py", 900),
    ("luego_buscar", "test_luego_buscar.py", 120),
    ("bandido_127", "test_bandido_127.py", 120),
    ("continuas", "test_continuas.py", 120),
    ("frontera", "test_frontera.py", 180),
    ("mulligan_dar", "test_mulligan_dar.py", 120),
    ("onyria_garfio_prioridad", "test_garfio_prioridad.py", 120),
    ("fision_nuclear", "test_fision_nuclear.py", 120),
    ("dano", "test_dano.py", 180),
    ("batalla", "test_batalla.py", 300),
    ("milestone1", "test_milestone1.py", 120),
    ("fuzz", "test_fuzz.py", 1800),
    ("regresion", "test_regresion.py", 3600),
    ("auditor", "test_auditor.py", 300),
    # F4 lote batch A: permisos de origen desde el Cementerio y activadas de
    # Oro (#253 Arpa de David y #284 Estrella de Kirin; #219/#239 viven en
    # test_cartas_A1.py).
    ("arpa_david", "test_arpa_david.py", 120),
    ("estrella_kirin", "test_estrella_kirin.py", 120),
    ("determinismo_hashseed", "test_determinismo_hashseed.py", 900),
]


#: Regresiones de unittest sin `__main__` propio o que importan `tests.*`: se
#: ejecutan con `python -m unittest` y deben acreditar al menos una prueba.
_ARCHIVOS_UNITTEST = (
    "test_activacion_publica_azi.py",
    "test_activacion_publica_serpiente.py",
    "test_activaciones_coste_l09.py",
    "test_activaciones_lab_campana.py",
    "test_auditoria_cruce_post_dracula.py",
    "test_auditoria_cruce_triple.py",
    "test_auditoria_cruce_triple_dracula.py",
    "test_auditoria_cruce_triple_lobo.py",
    "test_auditoria_dracula_c138_c139.py",
    "test_auditoria_dracula_c148_blajini.py",
    "test_auditoria_dracula_c154_alucard_pan.py",
    "test_auditoria_libertadores_contratos.py",
    "test_auditoria_libertadores_cruces_reglas.py",
    "test_auditoria_libertadores_reglas.py",
    "test_auditoria_onyria_agrupacion_v1.py",
    "test_auditoria_onyria_alicia_cancelacion_v1.py",
    "test_auditoria_onyria_contrato_v1.py",
    "test_auditoria_onyria_corsario_flint_condicional_v1.py",
    "test_auditoria_onyria_costes_publicos_v1.py",
    "test_auditoria_onyria_cthulhu_objetivos_v1.py",
    "test_auditoria_onyria_dhampir_eistibus_v1.py",
    "test_auditoria_onyria_dracula_ataques_v1.py",
    "test_auditoria_onyria_espejo_etb_v1.py",
    "test_auditoria_onyria_eventos_v1.py",
    "test_auditoria_onyria_flint_v1.py",
    "test_auditoria_onyria_gobogeg_concedido_v1.py",
    "test_auditoria_onyria_identidad_oro_v1.py",
    "test_auditoria_onyria_malevolente_prevencion_v1.py",
    "test_auditoria_onyria_menu27_v1.py",
    "test_auditoria_onyria_menu27x_v1.py",
    "test_auditoria_onyria_objetivos_copia_v1.py",
    "test_auditoria_onyria_ofertas_cap_v1.py",
    "test_auditoria_onyria_orp_ui_v1.py",
    "test_auditoria_onyria_orp_v1.py",
    "test_auditoria_onyria_p0_publico_modos_v2.py",
    "test_auditoria_onyria_pagos_modos_v1.py",
    "test_auditoria_onyria_panorama_guerra_v1.py",
    "test_auditoria_onyria_panorama_v1.py",
    "test_auditoria_onyria_panresp_v1.py",
    "test_auditoria_onyria_peacemaker_cuota_v1.py",
    "test_auditoria_onyria_peacemaker_ventanas_v1.py",
    "test_auditoria_onyria_pureza_ordinal_v1.py",
    "test_auditoria_xony_ballesta_ui_v1.py",
    "test_auditoria_xony_dracula_ui_v1.py",
    "test_auditoria_xony_lib_v3.py",
    "test_auditoria_xony_silverado_v1.py",
    "test_auditoria_xony_titanes_v1.py",
    "test_azi_tipo_efectivo.py",
    "test_belial_fenix_l11.py",
    "test_campana_02_ahu.py",
    "test_campana_dracu_qq.py",
    "test_campana_furia_4284.py",
    "test_campana_l3_contexto.py",
    "test_campana_misiles_4082.py",
    "test_cartera_compuestas.py",
    "test_chestnut_barrido.py",
    "test_colapso_chakram.py",
    "test_confirmar_cupo_actor_l06.py",
    "test_contrato_agentes.py",
    "test_daikaiju_combate_l08.py",
    "test_destinos_y_disparos_l08.py",
    "test_disparos_laboratorio_l07.py",
    "test_dracula_control_furia.py",
    "test_dragon_dorado_luego_l06.py",
    "test_escudo_estelar_respuesta.py",
    "test_estados_publicos_l07.py",
    "test_etiquetas_batalla_lote03.py",
    "test_familia_modo_auditado.py",
    "test_faq_titanes_correcciones.py",
    "test_fision_recargo_manuel.py",
    "test_furia_objetivo_paso_a.py",
    "test_hoshi_mostrar_juega.py",
    "test_killbird_una_busqueda_l07.py",
    "test_lab_compuestas_l10.py",
    "test_laboratorio_confirmar_parcial.py",
    "test_laboratorio_ia_doble.py",
    "test_lote_titanes_01.py",
    "test_lote_titanes_02.py",
    "test_lote_titanes_03.py",
    "test_lote_titanes_04.py",
    "test_lote_titanes_05.py",
    "test_mammon_fision.py",
    "test_meta_siete_reparaciones.py",
    "test_modo_publico_abadia.py",
    "test_modo_publico_altar.py",
    "test_modo_publico_dracu.py",
    "test_opciones_auditadas.py",
    "test_oro_inicio_vigilia_l06.py",
    "test_proyeccion_privada_campana.py",
    "test_pulso_kaiju_cementerio.py",
    "test_sublote_titanes_f1a.py",
    "test_sublote_titanes_f1b.py",
    "test_sublote_titanes_f1c.py",
    "test_sublote_titanes_f1d.py",
    "test_sublote_titanes_f1e.py",
    "test_sublote_titanes_f2a.py",
    "test_sublote_titanes_f2b.py",
    "test_sublote_titanes_f2c.py",
    "test_sublote_titanes_f2d.py",
    "test_sublote_titanes_f2e.py",
    "test_sublote_titanes_f3a.py",
    "test_sublote_titanes_f3b.py",
    "test_sublote_titanes_f3c.py",
    "test_sublote_titanes_f3d.py",
    "test_sublote_titanes_f3e.py",
    "test_sublote_titanes_f3f.py",
    "test_sublote_titanes_f3g.py",
    "test_sublote_titanes_f3h.py",
    "test_superficie_l12.py",
    "test_talismanes_impresiones.py",
    "test_tenshi_lamec_publico.py",
    "test_titanes_cobertura.py",
    "test_titanes_terreno.py",
    "test_totems_contexto.py",
    "test_totems_continuidad.py",
    "test_totems_proyeccion.py",
    "test_zeus_busqueda_unica.py",
)
SUITES += [(a[len("test_"):-len(".py")], a, 240) for a in _ARCHIVOS_UNITTEST]
SUITES_UNITTEST = frozenset(
    a[len("test_"):-len(".py")] for a in _ARCHIVOS_UNITTEST)
#: Comprobaciones por mutación: modifican el motor y se lanzan a mano.
ARCHIVOS_MUTACION = frozenset({"test_mutacion.py", "test_mutacion_bugs.py"})


PERFILES = ("smoke", "lote", "completo", "nuevo", "libertadores", "onyria")
SUITES_SMOKE = ("programas", "filtros")
SUITES_LOTE_SALTAR = ("determinismo_hashseed",)

#: Suites largas que se trocean por semillas. El valor es el maximo de shards;
#: en L3 se usan 2 y en L4 hasta 4 (nunca mas que `--jobs`).
SUITES_FRAGMENTABLES = {
    "robustez_f1": 4,
    "fuzz": 4,
    "determinismo_hashseed": 4,
}
#: Suites que no se agrupan en un worker persistente: o son largas, o ya
#: reparten su propio trabajo, o tocan el arbol de ficheros.
SUITES_SIN_AGRUPAR = frozenset({
    "regresion", "robustez_f1", "fuzz", "determinismo_hashseed",
    "paso_d", "f3_cierre", "mostrar_auditoria", "batalla", "auditor",
})
#: Cobertura que el runner agrega de todos los shards de robustez_f1.
ROBUSTEZ_COBERTURA_MINIMA = (
    "jugada_anulada", "habilidad_cancelada", "etb_dispara",
    "respuestas_en_ventana",
)
TAM_GRUPO = 8
RUTA_BASELINE = os.path.join(RAIZ, "tests", "linea_base_tiempos.json")


def _es_dracula(nombre: str, archivo: str) -> bool:
    return "dracula" in nombre.lower() or "dracula" in archivo.lower()


def _es_libertadores(nombre: str, archivo: str) -> bool:
    return "libertadores" in nombre.lower() or "libertadores" in archivo.lower()


def _es_onyria(nombre: str, archivo: str) -> bool:
    return "onyria" in nombre.lower() or "onyria" in archivo.lower()


def _n_shards(nombre: str, args) -> int:
    base = SUITES_FRAGMENTABLES.get(nombre, 1)
    if base <= 1 or args.sin_fragmentar or args.jobs <= 1:
        return 1
    tope = 2 if args.perfil == "lote" else base
    return max(1, min(base, tope, args.jobs))


def _limite_shard(limite: int, n: int) -> int:
    return max(120, int(limite / max(1, n)) + 120)


def _comando(nombre: str, archivo: str, args, shard=None,
             ruta_json: str | None = None, lote_l4=None) -> list[str]:
    cmd = [sys.executable, os.path.join(RAIZ, "tests", archivo)]
    if nombre in SUITES_UNITTEST:
        return [sys.executable, "-B", "-m", "unittest", "discover",
                "-s", os.path.join(RAIZ, "tests"), "-p", archivo]
    if nombre == "regresion":
        if lote_l4 is not None:
            cmd += ["--lote-l4", f"{lote_l4[0]}/{lote_l4[1]}"]
        if args.perfil == "lote":
            semillas = os.path.join(RAIZ, "tests", "semillas_cobertura.json")
            if os.path.exists(semillas):
                cmd += ["--semillas", semillas]
            else:
                cmd += ["--partidas", "300"]
        if args.jobs > 1:
            cmd += ["--jobs", str(args.jobs)]
    elif nombre == "fuzz" and args.perfil == "lote":
        cmd += ["--seeds", "10"]
    if shard is not None:
        cmd += ["--shard", f"{shard[0]}/{shard[1]}"]
    if ruta_json:
        cmd += ["--json", ruta_json]
    return cmd


def _ejecutar_tarea(tarea, args) -> dict:
    """Ejecuta una suite (o un shard) en un subproceso."""
    nombre = tarea["nombre"]
    archivo = tarea["archivo"]
    limite = tarea["limite"]
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=RAIZ)
    if args.perfil == "lote":
        env["ROBUSTEZ_PARTIDAS"] = "30"
    t0 = time.time()
    try:
        p = subprocess.run(
            _comando(nombre, archivo, args, tarea.get("shard"),
                     tarea.get("json"), tarea.get("lote_l4")),
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=limite, env=env, check=False, cwd=RAIZ,
        )
        salida = ((p.stdout or "") + (p.stderr or "")).rstrip()
        ok = p.returncode == 0
        if nombre in SUITES_UNITTEST:
            hechas = re.search(r"(?m)^Ran (\d+) tests? in ", salida)
            if hechas is None or int(hechas[1]) < 1:
                ok = False
                salida += "\n[FALLA] unittest no ejecutó ninguna prueba"
        dt = time.time() - t0
    except subprocess.TimeoutExpired:
        salida = f"TIMEOUT tras {limite}s"
        ok = False
        dt = float(limite)

    datos = None
    ruta_json = tarea.get("json")
    if ruta_json and os.path.exists(ruta_json):
        try:
            with open(ruta_json, encoding="utf-8") as fh:
                datos = json.load(fh)
        except (OSError, ValueError):
            datos = None
    return {
        "tipo": "suite", "nombre": nombre, "shard": tarea.get("shard"),
        "ok": ok, "dt": dt, "salida": salida, "json": datos,
    }


def _leer_jsonl(ruta: str) -> list[dict]:
    filas = []
    if not os.path.exists(ruta):
        return filas
    with open(ruta, encoding="utf-8") as fh:
        for linea in fh:
            linea = linea.strip()
            if not linea:
                continue
            try:
                filas.append(json.loads(linea))
            except ValueError:
                continue
    return filas


def _ejecutar_grupo(tarea, args) -> dict:
    """Ejecuta varias suites pequenas en un unico proceso (worker persistente)."""
    tmp = tempfile.mkdtemp(prefix="myl_grupo_")
    resultado = os.path.join(tmp, "resultado.jsonl")
    cmd = [sys.executable,
           os.path.join(RAIZ, "tests", "_runner_agrupado.py"),
           "--resultado", resultado]
    cmd += [os.path.join(RAIZ, "tests", a) for a in tarea["archivos"]]
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=RAIZ)
    if args.perfil == "lote":
        env["ROBUSTEZ_PARTIDAS"] = "30"
    t0 = time.time()
    salida = ""
    try:
        p = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=tarea["limite"], env=env, check=False)
        salida = ((p.stdout or "") + (p.stderr or "")).rstrip()
    except subprocess.TimeoutExpired:
        salida = f"TIMEOUT de grupo tras {tarea['limite']}s"

    filas = {f["archivo"]: f for f in _leer_jsonl(resultado)}
    miembros = []
    for nombre, archivo in zip(tarea["miembros"], tarea["archivos"]):
        fila = filas.get(archivo)
        if fila is None:
            miembros.append({
                "nombre": nombre, "ok": False, "dt": 0.0,
                "salida": salida or "sin resultado (timeout o caida del worker)",
            })
        else:
            miembros.append({
                "nombre": nombre, "ok": bool(fila.get("ok")),
                "dt": float(fila.get("dt") or 0.0),
                "salida": fila.get("salida") or "",
            })
    shutil.rmtree(tmp, ignore_errors=True)
    return {
        "tipo": "grupo", "nombre": tarea["nombre"],
        "ok": all(m["ok"] for m in miembros),
        "dt": time.time() - t0, "salida": salida, "miembros": miembros,
    }


def _planificar(suites, args, tmpdir: str) -> list[dict]:
    tareas: list[dict] = []
    agrupables: dict[str, list[tuple[str, str, int]]] = {
        "ayd": [], "dracula": [], "libertadores": [], "onyria": [],
    }
    for nombre, archivo, limite in suites:
        n = _n_shards(nombre, args)
        if n > 1:
            for k in range(n):
                tareas.append({
                    "tipo": "suite", "nombre": nombre, "archivo": archivo,
                    "limite": _limite_shard(limite, n), "shard": (k, n),
                    "json": (os.path.join(tmpdir, f"{nombre}_{k}.json")
                             if nombre == "robustez_f1" else None),
                })
        elif (args.agrupar and limite <= 180
              and nombre not in SUITES_SIN_AGRUPAR
              and nombre not in SUITES_FRAGMENTABLES):
            if _es_dracula(nombre, archivo):
                clave = "dracula"
            elif _es_libertadores(nombre, archivo):
                clave = "libertadores"
            elif _es_onyria(nombre, archivo):
                clave = "onyria"
            else:
                clave = "ayd"
            agrupables[clave].append((nombre, archivo, limite))
        else:
            tareas.append({
                "tipo": "suite", "nombre": nombre, "archivo": archivo,
                "limite": limite, "shard": None, "json": None,
            })

    for clave, lista in agrupables.items():
        for i in range(0, len(lista), TAM_GRUPO):
            grupo = lista[i:i + TAM_GRUPO]
            tareas.append({
                "tipo": "grupo",
                "nombre": f"grupo_{clave}_{i // TAM_GRUPO + 1}",
                "miembros": [g[0] for g in grupo],
                "archivos": [g[1] for g in grupo],
                "limite": min(sum(g[2] for g in grupo),
                              600 if args.perfil == "lote" else 900),
            })
    return tareas


def _agregar_shards(nombre: str, rs: list[dict]) -> dict:
    cobertura: Counter = Counter()
    fallos: list = []
    sin_json = []
    for r in rs:
        datos = r.get("json")
        if not datos:
            sin_json.append(r.get("shard"))
            continue
        cobertura.update(datos.get("cobertura") or {})
        fallos.extend(datos.get("fallos") or ())
    motivo = ""
    ok = all(r["ok"] for r in rs)
    if nombre != "robustez_f1":
        # fuzz/determinismo solo comunican exito/fallo por codigo de salida.
        if not ok:
            motivo = "algun shard devolvio error"
    elif sin_json:
        ok = False
        motivo = f"shards sin JSON de cobertura: {sin_json}"
    elif fallos:
        ok = False
        motivo = f"{len(fallos)} fallo(s), p. ej. {fallos[:1]}"
    elif not ok:
        motivo = "algun shard devolvio error"
    else:
        faltan = [c for c in ROBUSTEZ_COBERTURA_MINIMA if cobertura[c] <= 0]
        if faltan:
            ok = False
            motivo = f"sin cobertura agregada de {faltan}"
    salida = "\n".join(r["salida"] for r in rs)
    if motivo:
        salida += f"\n  [AGREGADO] {nombre}: {motivo}"
    return {
        "nombre": nombre, "ok": ok,
        "dt": max((r["dt"] for r in rs), default=0.0), "salida": salida,
    }


def _cargar_baseline() -> dict:
    try:
        with open(RUTA_BASELINE, encoding="utf-8") as fh:
            datos = json.load(fh)
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def _comparar_tiempos(finales, args) -> bool:
    """Avisa (y opcionalmente falla) si una suite sube sobre la linea base.

    Umbral: 15 % en robustez/fuzz/determinismo y 20 % en el resto.
    """
    datos = _cargar_baseline()
    ref = datos.get(args.perfil)
    if not isinstance(ref, dict):
        return False
    if ref.get("cpu") != os.cpu_count():
        print(f"\n  [tiempos] linea base de otra maquina "
              f"(cpu={ref.get('cpu')} vs {os.cpu_count()}); no se compara.")
        return False
    avisos = []
    for nombre, _ok, dt in finales:
        base = (ref.get("suites") or {}).get(nombre)
        if not base or base <= 0:
            continue
        # Las suites largas tienen un umbral mas estrecho (15 %); el resto, 20 %.
        umbral = 1.15 if nombre in SUITES_FRAGMENTABLES else 1.20
        if dt > base * umbral and dt - base > 2.0:
            avisos.append((nombre, float(base), dt, 100 * (dt / base - 1)))
    if not avisos:
        return False
    print(f"\n  [tiempos] AVISOS: {len(avisos)} suite(s) por encima del umbral "
          f"(15 % robustez/fuzz/determinismo; 20 % resto) en el perfil "
          f"{args.perfil}:")
    for nombre, base, dt, pct in sorted(avisos, key=lambda a: -a[3]):
        print(f"    {nombre:26} {base:7.1f}s -> {dt:7.1f}s (+{pct:.0f} %)")
        if nombre in SUITES_FRAGMENTABLES:
            print("      INVESTIGAR: es una de las suites largas "
                  "(robustez/fuzz/determinismo).")
    return bool(args.estricto_tiempos)


def _guardar_baseline(finales, args, pared: float) -> None:
    datos = _cargar_baseline()
    datos[args.perfil] = {
        "cpu": os.cpu_count(),
        "jobs": max(1, args.jobs),
        "fecha": date.today().isoformat(),
        "pared": round(pared, 1),
        "suites": {nombre: round(dt, 2) for nombre, _ok, dt in finales},
    }
    with open(RUTA_BASELINE, "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"\n  [tiempos] linea base de {args.perfil} actualizada en "
          f"{os.path.relpath(RUTA_BASELINE, RAIZ)}")


def _imprimir_resumen(finales, pared: float) -> None:
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)
    suma = sum(dt for _n, _ok, dt in finales)
    for nombre, ok, dt in finales:
        print(f"  {'OK   ' if ok else 'FALLA'}  {nombre:26} {dt:7.1f}s")
    print(f"\n  {sum(1 for _n, ok, _d in finales if ok)}/{len(finales)} "
          f"suites | suma {suma:.1f}s | pared {pared:.1f}s")


def _main_paralelo(suites, args, checkpoint=None) -> int:
    """L4/L3 con `--jobs > 1`: regresion primero y resto en pool."""
    inicio = time.perf_counter()
    regresion = [s for s in suites if s[0] == "regresion"]
    resto = [s for s in suites if s[0] != "regresion"]
    singles: dict[str, dict] = {}
    shards: dict[str, list[dict]] = {}
    grupos: dict[str, dict] = {}

    for nombre, archivo, limite in regresion:
        print(f"\n{'#' * 70}\n#  {nombre}  ({archivo})  [jobs={args.jobs}]\n"
              f"{'#' * 70}")
        tarea = {"tipo": "suite", "nombre": nombre, "archivo": archivo,
                 "limite": limite, "shard": None, "json": None}
        if checkpoint is None:
            singles[nombre] = _ejecutar_tarea(tarea, args)
            print(singles[nombre]["salida"])
        else:
            # 25 intervalos disjuntos, exactamente las 2500 semillas de L4.
            # El subproceso de cada intervalo usa sus dos workers; no se solapa
            # con otros intervalos ni con el pool de suites.
            lotes = []
            for k in range(25):
                bloque = dict(tarea, lote_l4=(k, 25), limite=max(300, limite // 25 + 120))
                r = checkpoint.recuperar(bloque)
                previo = r is not None
                if r is None:
                    r = _ejecutar_tarea(bloque, args)
                    checkpoint.registrar(bloque, r)
                print(f"\n  [regresión {k + 1}/25{' recuperada' if previo else ''}] "
                      f"{'OK' if r['ok'] else 'FALLA'}\n{r['salida']}", flush=True)
                lotes.append(r)
            singles[nombre] = {"ok": all(r["ok"] for r in lotes),
                               "dt": sum(r["dt"] for r in lotes)}

    tmpdir = tempfile.mkdtemp(prefix="myl_suites_")
    try:
        tareas = _planificar(resto, args, tmpdir)
        agrupadas = sum(1 for t in tareas if t["tipo"] == "grupo")
        print(f"\n{'#' * 70}\n#  {len(resto)} suites en {args.jobs} procesos "
              f"({len(tareas)} tareas, {agrupadas} grupos)\n{'#' * 70}")
        def resultados(ex):
            futuros = {}
            for t in tareas:
                previo = None if checkpoint is None else checkpoint.recuperar(t)
                if previo is not None:
                    yield previo, True
                else:
                    func = _ejecutar_tarea if t["tipo"] == "suite" else _ejecutar_grupo
                    futuros[ex.submit(func, t, args)] = t
            for fut in as_completed(futuros):
                r = fut.result()
                if checkpoint is not None:
                    checkpoint.registrar(futuros[fut], r)
                yield r, False

        with ProcessPoolExecutor(max_workers=max(1, args.jobs)) as ex:
            for r, previo in resultados(ex):
                if previo:
                    print(f"  [checkpoint] {r['nombre']} recuperada.", flush=True)
                if r["tipo"] == "grupo":
                    print(f"\n{'#' * 70}\n#  {r['nombre']}  "
                          f"({len(r['miembros'])} suites)\n{'#' * 70}")
                    for m in r["miembros"]:
                        print(f"  {'OK   ' if m['ok'] else 'FALLA'}  "
                              f"{m['nombre']:26} {m['dt']:6.1f}s")
                        grupos[m["nombre"]] = m
                        if not m["ok"]:
                            print(m["salida"])
                    if not r["ok"] and r["salida"]:
                        print(r["salida"])
                else:
                    etiqueta = (f"  [shard {r['shard'][0] + 1}/{r['shard'][1]}]"
                                if r["shard"] else "")
                    print(f"\n{'#' * 70}\n#  {r['nombre']}{etiqueta}\n"
                          f"{'#' * 70}\n{r['salida']}")
                    if r["shard"] is None:
                        singles[r["nombre"]] = r
                    else:
                        shards.setdefault(r["nombre"], []).append(r)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    finales: list[tuple[str, bool, float]] = []
    for nombre, _archivo, _limite in suites:
        if nombre in singles:
            r = singles[nombre]
            finales.append((nombre, r["ok"], r["dt"]))
        elif nombre in shards:
            r = _agregar_shards(nombre, shards[nombre])
            finales.append((nombre, r["ok"], r["dt"]))
            if not r["ok"]:
                print(r["salida"])
        elif nombre in grupos:
            m = grupos[nombre]
            finales.append((nombre, m["ok"], m["dt"]))
        else:
            finales.append((nombre, False, 0.0))

    pared = time.perf_counter() - inicio
    _imprimir_resumen(finales, pared)
    if args.actualizar_tiempos and all(ok for _n, ok, _d in finales):
        _guardar_baseline(finales, args, pared)
    fallo_tiempos = _comparar_tiempos(finales, args)
    return 0 if all(ok for _n, ok, _d in finales) and not fallo_tiempos else 1


def _main_serie(suites, args) -> int:
    inicio = time.perf_counter()
    finales: list[tuple[str, bool, float]] = []
    for nombre, archivo, limite in suites:
        print(f"\n{'#' * 70}\n#  {nombre}  ({archivo})\n{'#' * 70}")
        r = _ejecutar_tarea({
            "tipo": "suite", "nombre": nombre, "archivo": archivo,
            "limite": limite, "shard": None, "json": None,
        }, args)
        print(r["salida"])
        finales.append((nombre, r["ok"], r["dt"]))

    pared = time.perf_counter() - inicio
    _imprimir_resumen(finales, pared)
    if args.actualizar_tiempos and all(ok for _n, ok, _d in finales):
        _guardar_baseline(finales, args, pared)
    fallo_tiempos = _comparar_tiempos(finales, args)
    return 0 if all(ok for _n, ok, _d in finales) and not fallo_tiempos else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Runner de suites por perfiles")
    parser.add_argument("--perfil", choices=PERFILES, default="completo")
    parser.add_argument("--suite", action="append", default=[],
                        help="ejecuta solo esta suite (repetible)")
    parser.add_argument("--jobs", type=int, default=1,
                        help="procesos para regresion (y suites que lo acepten)")
    parser.add_argument("--sin-fragmentar", action="store_true",
                        help="no trocea robustez/fuzz/determinismo por semillas")
    parser.add_argument("--agrupar", dest="agrupar", action="store_true",
                        default=None,
                        help="agrupa suites pequenas en workers persistentes")
    parser.add_argument("--sin-agrupar", dest="agrupar", action="store_false",
                        help="aisla cada suite en su propio proceso")
    parser.add_argument("--checkpoint",
                        help="directorio externo para continuar L4 sobre el mismo candidato")
    parser.add_argument("--actualizar-tiempos", action="store_true",
                        help="guarda la linea base de tiempos del perfil")
    parser.add_argument("--estricto-tiempos", action="store_true",
                        help="falla si una suite sube >20%% sobre la linea base")
    args = parser.parse_args(argv)
    args.jobs = max(1, args.jobs)
    if args.agrupar is None:
        args.agrupar = args.perfil in ("lote", "nuevo", "libertadores", "onyria")
    if args.checkpoint and (args.perfil != "completo" or args.suite or args.jobs < 2
                            or args.actualizar_tiempos or args.estricto_tiempos):
        parser.error("--checkpoint sólo admite L4 completo, jobs >= 2 y sin comparar tiempos estrictos")

    suites = list(SUITES)
    if args.suite:
        pedidas = set(args.suite)
        desconocidas = pedidas - {s[0] for s in suites}
        if desconocidas:
            parser.error("Suites desconocidas: " + ", ".join(sorted(desconocidas)))
        suites = [s for s in suites if s[0] in pedidas]
    elif args.perfil == "smoke":
        suites = [s for s in suites if s[0] in SUITES_SMOKE]
    elif args.perfil == "lote":
        suites = [s for s in suites if s[0] not in SUITES_LOTE_SALTAR]
    elif args.perfil == "nuevo":
        suites = [s for s in suites if _es_dracula(s[0], s[1])]
        if not suites:
            print("No hay suites de Dracula registradas en SUITES.")
            return 2
    elif args.perfil == "libertadores":
        suites = [s for s in suites if _es_libertadores(s[0], s[1])]
        if not suites:
            print("No hay suites de Libertadores registradas en SUITES.")
            return 2
    elif args.perfil == "onyria":
        suites = [s for s in suites if _es_onyria(s[0], s[1])]
        if not suites:
            print("No hay suites de Onyria registradas en SUITES.")
            return 2

    print(f"PERFIL {args.perfil} | {len(suites)} suites | jobs={args.jobs} | "
          f"fragmentar={'no' if args.sin_fragmentar else 'si'} | "
          f"agrupar={'si' if args.agrupar else 'no'}")
    if args.jobs > 1:
        checkpoint = None
        if args.checkpoint:
            try:
                checkpoint = Checkpoint(args.checkpoint, RAIZ, {
                    "perfil": args.perfil, "jobs": args.jobs, "agrupar": args.agrupar,
                    "fragmentar": not args.sin_fragmentar, "suites": suites,
                    "lotes_regresion": 25,
                })
            except (OSError, CheckpointError) as exc:
                parser.error(str(exc))
            print(f"Candidato L4: {checkpoint.candidato}", flush=True)
        return _main_paralelo(suites, args, checkpoint)
    return _main_serie(suites, args)


if __name__ == "__main__":
    sys.exit(main())
