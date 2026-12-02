"""Plans des bâtiments du jardin et de la Maison des Saules."""
from dataclasses import dataclass


PLANS = {
    "Remise": (
        "#####D#####",
        "#..o....L.#",
        "#..o......#",
        "#L...G....#",
        "#......o..#",
        "#.L....o.L#",
        "#....L....#",
        "#####D#####",
    ),
    "Serre": (
        "#######D#######",
        "#.L.........L.#",
        "#..ooo...ooo..#",
        "#..ooo...ooo..#",
        "#......G......#",
        "#..ooo...ooo..#",
        "#.L.........L.#",
        "#...L.........#",
        "#######D#######",
    ),
    "Infirmerie": (
        "#######D#######",
        "#.L..#...#..L.#",
        "#.oo.#...#..o.#",
        "#.............#",
        "###..#...#..###",
        "#.L..#...#....#",
        "#.o.....G...o.#",
        "#...........L.#",
        "#.....L.......#",
        "#######D#######",
    ),
    "Atelier": (
        "#####D#######",
        "#..L....o...#",
        "#.ooo...o.L.#",
        "#...........#",
        "####.###..###",
        "#L........#L#",
        "#.....G.....#",
        "#..oo.......#",
        "#.L.........#",
        "#######D#####",
    ),
    "Pavillon": (
        "#######D#######",
        "#..L.......L..#",
        "#.o.........o.#",
        "#....o...o....#",
        "D......G......#",
        "#....o...o....D",
        "#..L..........#",
        "#......L...L..#",
        "#######D#######",
    ),
}

MAISON = "Maison des Saules"


def plan_maison():
    largeur, hauteur = 33, 23
    plan = [["#" if x in (0, largeur-1) or y in (0, hauteur-1) else "."
             for x in range(largeur)] for y in range(hauteur)]

    # Les ouvertures de chaque aile donnent plusieurs chemins vers le hall.
    for x, ouvertures in ((10, (4, 5, 11, 12, 17, 18)), (22, (5, 6, 10, 11, 18, 19))):
        for y in range(1, hauteur-1):
            if y not in ouvertures:
                plan[y][x] = "#"
    for y, debut, fin, ouvertures in (
        (7, 1, 10, (3, 4)), (14, 1, 10, (7, 8)),
        (8, 23, 32, (27, 28)), (15, 23, 32, (25, 26)),
        (6, 11, 22, (14, 15, 20, 21)), (16, 11, 22, (11, 12, 18, 19)),
    ):
        for x in range(debut, fin):
            if x not in ouvertures:
                plan[y][x] = "#"

    for signe, positions in {
        "D": ((0, 11), (32, 17), (16, 22)),
        "W": ((7, 2), (17, 2), (24, 3), (2, 9), (30, 10), (6, 20), (28, 19)),
        "o": ((3, 2), (4, 2), (7, 5), (15, 2), (19, 4), (28, 2), (30, 5),
              (5, 9), (5, 10), (3, 12), (16, 9), (17, 9), (17, 10),
              (25, 12), (26, 12), (28, 13), (3, 17), (4, 17), (5, 17),
              (13, 19), (21, 20), (26, 20), (29, 21)),
        "L": ((2, 5), (12, 4), (25, 5), (8, 11), (20, 11), (30, 13),
              (4, 20), (14, 20), (24, 17)),
        "p": ((8, 4), (14, 4), (28, 6), (28, 11), (26, 18), (18, 19), (5, 18), (5, 11)),
        "M": ((19, 12),),
        "N": ((27, 2),),
        "H": ((26, 2),),
    }.items():
        for x, y in positions:
            plan[y][x] = signe
    return tuple("".join(ligne) for ligne in plan)


PLAN_MAISON = plan_maison()


@dataclass(frozen=True)
class Batiment:
    nom: str
    gauche: int
    haut: int
    au_nord: bool

    @property
    def plan(self):
        return PLAN_MAISON if self.nom==MAISON else PLANS[self.nom]

    @property
    def dimensions(self):
        return len(self.plan[0]),len(self.plan)

    def cases(self):
        return ((self.gauche+x,self.haut+y,signe) for y,ligne in enumerate(self.plan)
                for x,signe in enumerate(ligne))

    def marquages(self,signe):
        return tuple((x,y) for x,y,c in self.cases() if c==signe)

    @property
    def centre(self):
        largeur,hauteur = self.dimensions
        return self.gauche+largeur//2,self.haut+hauteur//2

    @property
    def entree(self):
        portes = self.marquages("D")
        return portes[-1] if self.au_nord else portes[0]

    def contient(self,position):
        x,y = position
        largeur,hauteur = self.dimensions
        return (self.gauche-0.5<=x<self.gauche+largeur-0.5 and
                self.haut-0.5<=y<self.haut+hauteur-0.5)
