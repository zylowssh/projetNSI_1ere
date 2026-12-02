"""Règles choisies au début d'une campagne."""
from dataclasses import dataclass

from game.chapters.histoire import APPUIS_PRISE, DUREE_PRISE
from game.world.jardin import DUREE_RELAIS


@dataclass(frozen=True)
class Difficulte:
    nom: str
    resume: str
    reaction: int
    vitesse: float = 1.0
    reserves: bool = False
    sentiers_complets: bool = False
    palette_uniforme: bool = False
    recettes_exigeantes: bool = False
    appuis: int = APPUIS_PRISE
    temps_prise: int = DUREE_PRISE
    temps_relais: int = DUREE_RELAIS
    impulsion: float = 0.195


DIFFICULTES = {
    "simple": Difficulte("Simple","Zombies plus lents, ravitaillement et sentiers continus",120,
                        vitesse=0.86,reserves=True,sentiers_complets=True,impulsion=0.225),
    "normale": Difficulte("Normale","L’expérience standard",60),
    "difficile": Difficulte("Difficile","Réactions rapides, fabrication et dégagement plus exigeants",30,
                           palette_uniforme=True,recettes_exigeantes=True,appuis=9,temps_prise=132,temps_relais=126,
                           impulsion=0.165),
}
