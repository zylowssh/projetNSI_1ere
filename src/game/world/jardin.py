"""Plan du jardin et interactions au rythme de 60 pas par seconde."""
import math
import random
from game.world.batiments import Batiment, PLANS
from game.systems.qte import AppuisRepetes


DUREE_TROU = 15
DUREE_PIEGE = 150
APPUIS_PIEGE = 6
SORTIE_BUISSON = 60
DUREE_RELAIS = 78
APPUIS_CALIBRAGE = 6
DUREE_CALIBRAGE = 150
DEBUT_BRUIT = 12
RELAIS_REQUIS = 2
PORTEE_RELAIS = 1.3


def sentier_en_courbes(points):
    chemin = [points[0]]
    for (debut, y0), (fin, y1) in zip(points, points[1:]):
        y = y0
        for x in range(debut+1, fin+1):
            t = (x-debut)/(fin-debut)
            cible = round(y0+(y1-y0)*(1-math.cos(math.pi*t))/2)
            chemin.append((x, y))
            while y != cible:
                y += 1 if cible > y else -1
                chemin.append((x, y))
    return chemin


class Jardin:
    def __init__(self, graine=None, reserves=False, duree_relais=DUREE_RELAIS):
        self.graine = random.randrange(2**32) if graine is None else graine
        r = random.Random(self.graine)
        self.duree_relais = duree_relais
        w,h = self.largeur,self.hauteur = 192,82
        self.grille = [["#" if x in (0,w-1) or y in (0,h-1) else " "
                        for x in range(w)] for y in range(h)]
        xs = (1,23,47,72,96,120,145,169,w-1)
        ys = r.sample(range(29,53),len(xs))
        self.sentier = sentier_en_courbes(list(zip(xs,ys)))
        self.depart,self.sortie = self.sentier[0],self.sentier[-1]
        self.retour = (0,self.depart[1])
        self.grille[self.retour[1]][0] = "<"
        self.grille[self.sortie[1]][self.sortie[0]] = "S"
        reserve = set(self.sentier)
        reserve.update((x+dx,y+dy) for x,y in (self.depart,self.sortie)
                       for dx in range(-3,4) for dy in range(-3,4))

        self.batiments = []
        self.acces = {}
        self.relais = {}
        self.relais_batiments = {}
        self.buissons = set()
        self.objets = {}
        choix = r.sample(tuple(PLANS),3)
        reserve_seule = r.choice(choix)
        nord = r.choice((True,False))
        for i,nom in enumerate(choix):
            gauche = r.randint(27+58*i,38+58*i)
            haut = r.randint(8,17) if nord else r.randint(58,67)
            batiment = Batiment(nom,gauche,haut,nord)
            self.batiments.append(batiment)
            largeur,hauteur = batiment.dimensions
            reserve.update((x,y) for x in range(gauche-2,gauche+largeur+2)
                           for y in range(haut-2,haut+hauteur+2))
            porte_x,porte_y = batiment.entree
            allee_y = next(y for x,y in self.sentier if x==porte_x)
            sens = 1 if nord else -1
            chemin = [(porte_x,y) for y in range(allee_y,porte_y-sens,-sens)]
            self.acces[batiment] = chemin
            reserve.update(chemin)
            for x,y,signe in batiment.cases():
                if signe in ("#","o"):
                    self.grille[y][x] = "#"
                elif signe == "G" and nom != reserve_seule:
                    position_relais = (x,y)
                    self.relais[position_relais] = nom
                    self.relais_batiments[position_relais] = batiment
                elif signe == "G":
                    self.note = (x,y)
            # Une cachette latérale laisse une issue après le départ de la manivelle.
            for x,y in (batiment.marquages("D")[0],batiment.marquages("D")[-1]):
                dehors = -1 if y == haut else 1
                couvert = {(x+dx,y+dehors*3) for dx in (-2,-1,0)}
                self.buissons.update(couvert-reserve)
                reserve.update(couvert)
            loot = ("R","V","M") if nom==reserve_seule else ("P",)
            for pos,signe in zip(r.sample(batiment.marquages("L"),len(loot)),loot):
                self.objets[pos] = signe
            if reserves:
                self.objets[r.choice(batiment.marquages("."))] = ("P","R","M")[i]
            nord = not nord

        # The garden is read from left to right: the first relay restores
        # power, then the farther relay becomes a more urgent calibration.
        self.relais_ordre = tuple(sorted(self.relais,key=lambda position:position[0]))
        self.relais_modes = {position:("demarrer" if index==0 else "calibrer")
                             for index,position in enumerate(self.relais_ordre)}

        axes = set(self.sentier).union(*self.acces.values())
        reserve.update((x+dx,y+dy) for x,y in axes for dx in (-1,0,1) for dy in (-1,0,1))
        candidats = [(x,y) for y in range(2,h-2) for x in range(2,w-2)]
        disponibles = set(candidats)-reserve
        r.shuffle(candidats)
        self.arbres = {}
        bosquets = [(r.randint(8+17*i,22+17*i),r.randint(9,h-10)) for i in range(10)]
        groupes = [p for p in candidats if any(math.dist(p,b)<=9 for b in bosquets)]
        for limite,courants in ((270,groupes),(520,candidats)):
            for x,y in courants:
                if len(self.arbres)>=limite:
                    break
                if (x,y) in disponibles and all((x+i,y+j) not in self.arbres
                        for i in (-1,0,1) for j in (-1,0,1)):
                    self.arbres[x,y] = int(r.random()<0.23)
        for x,y in self.arbres:
            self.grille[y][x] = "#"
        disponibles.difference_update(self.arbres)
        r.shuffle(candidats)
        for x,y in candidats:
            if len(self.buissons)>=352:
                break
            if (x,y) not in disponibles or any((x+i,y+j) in self.buissons
                    for i in range(-2,3) for j in range(-2,3)):
                continue
            forme = r.choice((((0,0),(1,0)),((0,0),(0,1),(1,1)),((0,0),(1,0),(2,0))))
            self.buissons.update((x+i,y+j) for i,j in forme if (x+i,y+j) in disponibles)
        for x,y in self.buissons:
            self.grille[y][x] = "B"
        disponibles.difference_update(self.buissons)

        # De petites caches à l'écart de l'allée, une par secteur.
        self.caches = {}
        bande = {(x+dx,y+dy) for x,y in self.sentier for dx in range(-5,6) for dy in range(-5,6)
                 if dx*dx+dy*dy<=25}
        chemin_proche = {(x+dx,y+dy) for x,y in self.sentier for dx in range(-2,3) for dy in range(-2,3)}
        for i,signe in enumerate(("R","V","P","M","R","V")):
            choix_cache = [p for p in candidats if p in disponibles and p in bande and p not in chemin_proche
                          and 11+29*i<=p[0]<29+29*i]
            if choix_cache:
                pos = r.choice(choix_cache)
                self.caches[pos] = signe
                disponibles.remove(pos)
        self.objets.update(self.caches)
        self.placer_dangers(candidats,axes,bande,r)
        for signe,cases in (("T",self.pieges),("O",self.trous)):
            for x,y in cases:
                self.grille[y][x] = signe
        for (x,y),signe in self.objets.items():
            self.grille[y][x] = signe
        self.relais_actifs = set()
        self.reprendre()

    def placer_dangers(self,candidats,axes,bande,r):
        portes = tuple(p for batiment in self.batiments for p in batiment.marquages("D"))
        libres = {(x,y) for x,y in candidats
                  if self.grille[y][x]==" " and (x,y) not in self.objets
                  and min(math.dist((x,y),self.depart),math.dist((x,y),self.sortie))>=6
                  and all(math.dist((x,y),p)>=2.8 for p in portes)
                  and not any(b.contient((x,y)) for b in self.batiments)}
        detours = set()
        self.pieges, self.trous = set(), set()

        def repartir(groupe,nombre,zone,ecart,interdits=(),sur_axe=False):
            if nombre<=0:
                return
            choix = sorted(libres & zone)
            r.shuffle(choix)
            for x,y in choix:
                case = (x,y)
                if case not in libres or any(math.dist(case,p)<ecart for p in groupe):
                    continue
                if any(math.dist(case,p)<2.5 for p in interdits):
                    continue
                if sur_axe:
                    anneau = {(x+dx,y+dy) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy}
                    if any(self.grille[vy][vx]!=" " or (vx,vy) in groupe for vx,vy in anneau):
                        continue
                    detours.update(anneau)
                    libres.difference_update(anneau)
                libres.remove(case)
                groupe.add(case)
                nombre -= 1
                if not nombre:
                    break

        axe_principal = set(self.sentier)
        for index,position in enumerate(self.relais_ordre):
            acces = set(self.acces[self.relais_batiments[position]])-axe_principal
            repartir(self.pieges,1 if index==0 else 2,acces,4,sur_axe=True)
        repartir(self.pieges,5,axe_principal,9,sur_axe=True)
        repartir(self.pieges,26-len(self.pieges),libres-axes,2.4)

        # Les trous mordent sur les bas-côtés et les cours, en dehors des passages.
        abords = {(x+dx,y+dy) for x,y in self.sentier for dx in range(-2,3) for dy in range(-2,3)
                  if dx*dx+dy*dy<=4}
        hors_route = libres-axes-detours
        repartir(self.trous,4,abords & hors_route,3.2,self.pieges)
        for position in self.relais_ordre:
            b = self.relais_batiments[position]
            w,h = b.dimensions
            cour = {(x,y) for y in range(b.haut-5,b.haut+h+5) for x in range(b.gauche-5,b.gauche+w+5)}
            repartir(self.trous,1 if self.relais_modes[position]=="demarrer" else 2,
                     cour & hors_route,3.1,self.pieges)
        repartir(self.trous,24-len(self.trous),hors_route-bande,2.1,self.pieges)

    def reprendre(self):
        self.cache = False
        self.ralenti = self.attente_trou = 0
        self.piege = None
        self.trou_actif = None
        self.relais_en_cours = None
        self.progression = 0
        self.calibrage = None
        self.calibrage_position = None

    @property
    def porte_ouverte(self):
        return len(self.relais_actifs) >= RELAIS_REQUIS

    def relais_a_portee(self,position):
        for batiment in self.batiments:
            if not batiment.contient(position):
                continue
            pos = batiment.marquages("G")[0]
            if pos in self.relais and math.dist(pos,position)<=PORTEE_RELAIS:
                return pos
        return None

    def relais_est_deverrouille(self,position):
        try:
            index = self.relais_ordre.index(position)
        except ValueError:
            return False
        return all(precedent in self.relais_actifs for precedent in self.relais_ordre[:index])

    def mode_relais(self,position):
        return self.relais_modes.get(position)

    @property
    def progression_relais(self):
        if self.calibrage is not None:
            return self.calibrage.charge
        return self.progression/self.duree_relais

    def avancer(self,position,action=False,e_enfoncee=False):
        x,y = (int(v+0.5) for v in position)
        case = self.grille[y][x]
        if self.piege:
            if self.piege.avancer():
                self.piege = None
            elif self.piege.restant<=0:
                self.piege = None
                return "blessure_piege",(x,y)
            return None
        etait_cache = self.cache
        self.cache = case == "B"
        if self.cache or etait_cache:
            self.ralenti = SORTIE_BUISSON
        else:
            self.ralenti = max(0,self.ralenti-1)

        if case == "S" and self.porte_ouverte:
            return "foret",(x,y)
        if case == "<":
            return "vers_hopital",(x,y)
        if case == "T":
            self.piege = AppuisRepetes(e_enfoncee,DUREE_PIEGE,impulsion=0.22)
            self.grille[y][x] = "t"
            self.relais_en_cours = None
            self.progression = 0
            self.trou_actif = None
            self.attente_trou = 0
            return None
        if case == "O":
            self.attente_trou = self.attente_trou+1 if self.trou_actif == (x,y) else 1
            self.trou_actif = (x,y)
            if self.attente_trou >= DUREE_TROU:
                return "chute",(x,y)
        else:
            self.trou_actif = None
            self.attente_trou = 0

        # The first relay is a hold-to-start generator. The second is a
        # distinct signal calibration that asks for repeated, deliberate taps.
        proche = self.relais_a_portee(position)
        if self.calibrage is not None:
            if proche != self.calibrage_position:
                self.calibrage = self.calibrage_position = None
                return None
            self.calibrage.touche(action)
            if self.calibrage.avancer():
                position_relais = self.calibrage_position
                self.relais_actifs.add(position_relais)
                self.calibrage = self.calibrage_position = None
                return "relais",position_relais
            if self.calibrage.restant<=0:
                self.calibrage = self.calibrage_position = None
            return None

        if proche is None or proche in self.relais_actifs:
            self.relais_en_cours = proche
            self.progression = 0
            return None
        if not self.relais_est_deverrouille(proche):
            self.relais_en_cours = None
            self.progression = 0
            return None
        if self.mode_relais(proche)=="calibrer":
            self.relais_en_cours = None
            self.progression = 0
            if action:
                self.calibrage_position = proche
                self.calibrage = AppuisRepetes(False,DUREE_CALIBRAGE,impulsion=1/APPUIS_CALIBRAGE)
                self.calibrage.touche(True)
                return "bruit_relais",proche
            return None

        if proche != self.relais_en_cours or not action:
            self.relais_en_cours = proche if action else None
            self.progression = 0
        if action:
            self.progression += 1
            if self.progression == self.duree_relais:
                self.relais_actifs.add(proche)
                self.relais_en_cours = None
                self.progression = 0
                return "relais",proche
            if self.progression == DEBUT_BRUIT:
                return "bruit_relais",proche
        return None
