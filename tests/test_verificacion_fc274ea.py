"""Regresiones de la verificación externa `verificacion_fc274ea`.

Reproduce las semillas del auditor con su mismo arnés: mazo forzado con hasta
tres copias de la carta sustituidas en `construir_mazo` (en AMBOS jugadores) y
bot aleatorio sobre `acciones_legales()`. No valida el mazo (el arnés externo
tampoco lo hace) para que el escenario sea el mismo.

Semillas y cartas:
* 721902 (#220 Grimorio): Invocar Anfibios se ofrecía con 1 Oro y el pago
  pedía 2 por el recargo «afectar» (#037/Heracles).
* 721002 (#211 Santa Diestra): La Ira de Dios, mismo defecto.
* 925103 (#252 Torre de Babel): Visión de Enoc, mismo defecto.
* 900802 (#009 Satanás): La Ira de Dios, mismo defecto.
* 714205 (#143 Puerta del Firmamento): la elección de objeto de La Ira de Dios
  ofrecía una carta sin alternativa válida para la ranura `nuevo`.
* 722300 (#224 Abu Simbel): mismo defecto de la ranura `nuevo`.

Antes de las correcciones estos seis casos daban EXC o `jugada_no_realizada`.
"""
from __future__ import annotations

import os
import random
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, Game  # noqa: E402
from myl.engine.cards import Deck  # noqa: E402

DB = CardDb.load()
NUMEROS = sorted(d.numero for d in DB.all() if d.numero)
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote",
         "eterno", "bestia", "dragon", "faerie"]


def _carta_de(seed: int):
    """``(numero, semilla_externa)``: base 9xxxxx o 7xxxxx, como el auditor."""
    if 900000 <= seed < 1000000:
        indice = (seed - 900000) // 100
    else:
        indice = (seed // 100) % 1000
    return NUMEROS[indice]


def _mazo_forzado(numero: str, seed: int, i: int) -> Deck:
    d = next(x for x in DB.all() if x.numero == numero)
    raza = RAZAS[(seed + i) % len(RAZAS)]
    dk = construir_mazo(DB, seed=seed * 11 + i, nombre=f"p{i}",
                        raza=raza, racial=raza is not None)
    main = list(dk.main)
    if d.tipo is not None:
        idx = [k for k, c in enumerate(main) if DB.get(c).tipo is d.tipo][:3]
        for k in idx:
            main[k] = d.id
    return Deck(main, DB, nombre=f"p{i}")


def _jugar(seed: int) -> tuple[str, str]:
    try:
        numero = _carta_de(seed)
        decks = [_mazo_forzado(numero, seed, 0),
                 _mazo_forzado(numero, seed, 1)]
        g = Game(decks, DB, seed=seed, nombres=("A", "B"),
                 partida_id=f"verif-{seed}")
        rng = random.Random(seed)
        while g.pendientes_mul:
            g.aplicar(rng.choice(g.acciones_legales()))
        pasos = 0
        while g.st.ganador is None:
            pasos += 1
            if pasos > 15000 or g.st.turno > 400:
                return "ERR", "no termina"
            if not g.elecciones:
                g.auto_avanzar()
                if g.st.ganador is not None:
                    break
            acc = g.acciones_legales()
            if not acc:
                return "ERR", f"sin acciones en {g.st.tp}"
            no_pasar = [a for a in acc
                        if a.tipo.name not in ("PASAR", "NO_RESPONDER")]
            a = (rng.choice(no_pasar)
                 if no_pasar and rng.random() < 0.75 else rng.choice(acc))
            n0 = len(g.state.log.events)
            g.aplicar(a)
            for e in g.state.log.events[n0:]:
                if e.tipo in ("habilidad_no_activada", "jugada_no_realizada",
                              "accion_rechazada", "accion_ilegal"):
                    return "ERR", f"{e.tipo}: {e.datos.get('motivo')}"
        for p in g.st.jugadores:
            if p.indice != g.st.ganador and len(p.castillo) != 0:
                return "ERR", "perdedor con castillo"
        return "ok", ""
    except Exception as exc:  # noqa: BLE001
        import traceback

        return "EXC", f"{type(exc).__name__}: {exc}\n" + traceback.format_exc()[-600:]


class VerificacionExterna(unittest.TestCase):
    def _limpia(self, seed: int) -> None:
        estado, dato = _jugar(seed)
        self.assertEqual(estado, "ok", f"semilla {seed}: {dato}")

    def test_721902_invocar_anfibios_paga_el_recargo_afectar(self):
        self._limpia(721902)

    def test_721002_la_ira_de_dios_paga_el_recargo_afectar(self):
        self._limpia(721002)

    def test_925103_vision_de_enoc_paga_el_recargo_afectar(self):
        self._limpia(925103)

    def test_900802_la_ira_de_dios_paga_el_recargo_afectar(self):
        self._limpia(900802)

    def test_714205_la_ira_de_dios_solo_ofrece_objetos_redirigibles(self):
        self._limpia(714205)

    def test_722300_la_ira_de_dios_solo_ofrece_objetos_redirigibles(self):
        self._limpia(722300)

    def test_710010_grimorio_no_cobra_dos_veces_su_propio_oro(self):
        # #220 Grimorio desde el Oro Pagado: la reanudacion no vuelve a pagar
        # la fuente (regresion del bot aleatorio).
        self._limpia(710010)

    def test_701100_matusalen_no_arrastra_un_arma_convertida(self):
        # Un Arma anexada que deja de ser Arma se desanexa al mover al
        # portador al fondo del Castillo (regresion del bot aleatorio).
        self._limpia(701100)


if __name__ == "__main__":
    unittest.main()
