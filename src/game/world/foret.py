"""Un sous-bois ouvert autour de clairières, de mares et de deux destinations."""
import math
import random

from game.world.batiments import Batiment, MAISON, PLAN_MAISON, PLANS
from game.world.jardin import SORTIE_BUISSON
from game.world.labyrinthe import distances_depuis, itineraire


CARDINALES = ((0,1), (-1,0), (0,-1), (1,0))


def decaler(position, direction, avant, cote=0):
    x,y = position
    dx,dy = direction
    return x+avant*dx-cote*dy,y+avant*dy+cote*dx


def ovale(centre, rx, ry):
    cx,cy = centre
    return {(cx+x,cy+y) for y in range(-ry,ry+1) for x in range(-rx,rx+1)
            if (x/rx)**2+(y/ry)**2 <= 1}


def liaison(a, b, rng):
    dx,dy = b[0]-a[0],b[1]-a[1]
    longueur = math.hypot(dx,dy)
    if longueur == 0:
        return {a}
    courbe = rng.uniform(-8,8)
    cases = set()
    pas = math.ceil(longueur*1.4)
    for i in range(pas+1):
        t = i/pas
        ecart = math.sin(t*math.pi)*courbe
        centre = round(a[0]+dx*t-dy*ecart/longueur),round(a[1]+dy*t+dx*ecart/longueur)
        cases.update(ovale(centre,2,2))
    return cases


class Foret:
    def __init__(self,graine=None,reserves=False):
        self.graine = random.randrange(2**32) if graine is None else graine
        rng = random.Random(self.graine)
        w,h = self.largeur,self.hauteur = 216,172
        self.grille = [["#" if x in (0,w-1) or y in (0,h-1) else " "
                        for x in range(w)] for y in range(h)]
        mw,mh = len(PLAN_MAISON[0]),len(PLAN_MAISON)
        regions = [(w*(2*i+1)//6+rng.randint(-12,12), h*(2*j+1)//6+rng.randint(-7,7))
                   for j in range(3) for i in range(3)]

        # Le porche, le retour et le barrage changent de côté à chaque génération.
        district = rng.choice((0,2,3,5,6,8))
        mx,my = regions[district]
        self.maison = Batiment(MAISON,mx-mw//2,my-mh//2,True)
        px,py = self.maison.entree
        self.acces = tuple((px+round(math.sin(i/4)*2),py+i) for i in range(min(12,h-1-py)))
        regions[district] = self.acces[-1]
        self.note = self.maison.marquages("N")[0]
        self.cle = self.maison.marquages("H")[0]
        self.patrouille = tuple(sorted(self.maison.marquages("p"),
                                       key=lambda p:math.atan2(p[1]-my,p[0]-mx)))
        self.resident = self.maison.marquages("M")[0]
        sens = 1 if mx<w//2 else -1
        facade = self.maison.gauche+(mw-1 if sens==1 else 0)
        porte_puits = next(p for p in self.maison.marquages("D") if p[0]==facade)
        self.puits = (facade+sens*rng.randint(14,19),porte_puits[1]+rng.randint(-3,3))
        abord_puits = (self.puits[0],self.puits[1]+2)
        abord_maison = (facade+sens,porte_puits[1])

        bords = [((x,0),(0,1)) for x in range(19,w-19)]
        bords += [((x,h-1),(0,-1)) for x in range(19,w-19)]
        bords += [((0,y),(1,0)) for y in range(19,h-19)]
        bords += [((w-1,y),(-1,0)) for y in range(19,h-19)]
        self.retour,self.direction_retour = rng.choice(
            [(pos,d) for pos,d in bords if math.dist(pos,(mx,my))>=55])
        self.depart = decaler(self.retour,self.direction_retour,5)
        self.sortie,self.direction_police = rng.choice(
            [(pos,d) for pos,d in bords if d!=self.direction_retour
             and math.dist(pos,self.retour)>=112 and math.dist(pos,(mx,my))>=60])
        self.route = tuple(decaler(self.sortie,self.direction_police,i) for i in range(15))
        self.voitures = tuple(decaler(self.sortie,self.direction_police,4,c) for c in (-3,3))
        self.policiers = tuple(decaler(self.sortie,self.direction_police,5.7,c) for c in (-1.7,1.7))
        self.passages = {decaler(pos,d,0,c):signe for pos,d,signe in (
            (self.retour,self.direction_retour,"<"),(self.sortie,self.direction_police,"S"),
        ) for c in (-1,0,1)}

        # Un réseau de clairières praticables, sans piste dessinée entre elles.
        reserve = set()
        for i,pos in enumerate(regions):
            reserve.update(ovale(pos,rng.randint(4,7),rng.randint(3,6)))
            if i%3 < 2:
                reserve.update(liaison(pos,regions[i+1],rng))
            if i < 6:
                reserve.update(liaison(pos,regions[i+3],rng))
        for bord,direction in ((self.retour,self.direction_retour),(self.sortie,self.direction_police)):
            for i in range(16):
                for c in range(-5,6):
                    reserve.add(decaler(bord,direction,i,c))
            approche = decaler(bord,direction,14)
            for voisin in sorted(regions,key=lambda pos:math.dist(pos,approche))[:2]:
                reserve.update(liaison(approche,voisin,rng))
        for x,y in self.acces:
            reserve.update(ovale((x,y),2,2))
        reserve.update(ovale(self.puits,5,5))
        reserve.update(liaison(abord_puits,abord_maison,rng))
        reserve.update(liaison(abord_puits,min(regions,key=lambda p:math.dist(p,abord_puits)),rng))
        clairieres = [p for i,p in enumerate(regions) if i!=district]
        emplacements = rng.sample([p for p in clairieres if math.dist(p,self.puits)>13],3)
        abris = []
        for nom,(x,y) in zip(rng.sample(tuple(PLANS),3),emplacements):
            plan = PLANS[nom]
            abris.append(Batiment(nom,x-len(plan[0])//2,y-len(plan)//2,rng.choice((True,False))))
        self.abris = tuple(abris)
        batiments = (self.maison,*self.abris)
        for batiment in batiments:
            bw,bh = batiment.dimensions
            reserve.update((x,y)
                           for y in range(batiment.haut-4,batiment.haut+bh+5)
                           for x in range(batiment.gauche-4,batiment.gauche+bw+4))

        self.reperes = {"ruine":self.puits}
        clairieres = [p for p in clairieres if p not in emplacements]
        for nom,(x,y) in zip(("rocher","borne","arbre_mort"),rng.sample(clairieres,3)):
            pos = x+rng.choice((-2,2)),y+rng.choice((-2,2))
            self.reperes[nom] = pos
            reserve.update(ovale(pos,3,3))

        self.eau = set()
        for _ in range(rng.randint(3,5)):
            for _ in range(80):
                cx,cy = centre = rng.randint(18,w-19),rng.randint(15,h-16)
                rx,ry = rng.randint(6,15),rng.randint(5,12)
                phase = rng.uniform(0,math.tau)
                eau = {(cx+x,cy+y) for y in range(-ry,ry+1) for x in range(-rx,rx+1)
                       if (x/rx)**2+(y/ry)**2 < 0.83+0.14*math.sin(3*math.atan2(y,x)+phase)}
                if eau.isdisjoint(reserve) and ovale(centre,rx+4,ry+4).isdisjoint(self.eau):
                    self.eau.update(eau)
                    break

        self.arbres = {}
        a,b = rng.uniform(0,math.tau),rng.uniform(0,math.tau)
        for y in range(1,h-1):
            for x in range(1,w-1):
                pos = x,y
                densite = .15+.104*math.sin(x/10+y/13+a)+.083*math.cos(y/8-x/14+b)
                if pos in self.eau:
                    self.grille[y][x] = "#"
                elif pos not in reserve and rng.random()<densite:
                    self.grille[y][x] = "#"
                    self.arbres[pos] = int(rng.random()<.27)

        for x,y in self.reperes.values():
            self.grille[y][x] = "#"
        for pos in self.voitures:
            for x,y in (decaler(pos,self.direction_police,n) for n in (-1,0,1)):
                self.grille[y][x] = "#"
        for batiment in batiments:
            for x,y,signe in batiment.cases():
                self.grille[y][x] = "#" if signe in "#oW" else " "
        for (x,y),signe in self.passages.items():
            self.grille[y][x] = signe

        visites = distances_depuis(self.grille,self.depart)
        self.buissons = set()
        for y in range(1,h-1):
            for x in range(1,w-1):
                pos = x,y
                if self.grille[y][x]!="#" and pos not in visites:
                    self.grille[y][x] = "#"
                    self.arbres[pos] = 0
                elif pos in visites and pos not in reserve and rng.random()<0.027:
                    self.grille[y][x] = "B"
                    self.buissons.add(pos)
        libres = [p for p in clairieres if self.grille[p[1]][p[0]]==" "]
        self.objets = {rng.choice(libres):"P"}
        for batiment,signe in zip(rng.sample(self.abris,2),("P","V")):
            choix = [(x,y) for x,y,c in batiment.cases() if c=="." and (x,y) in visites]
            self.objets[rng.choice(choix)] = signe
        if reserves:
            for batiment,signe in zip(self.abris,("P","R","M")):
                choix = [(x,y) for x,y,c in batiment.cases()
                         if c=="." and (x,y) in visites and (x,y) not in self.objets]
                self.objets[rng.choice(choix)] = signe
        for (x,y),signe in self.objets.items():
            self.grille[y][x] = signe
        seuils = [(x,y+3*(1 if abri.au_nord else -1)) for abri in self.abris for x,y in (abri.entree,)]
        self.secteurs = tuple(rng.sample(libres+seuils,6))
        abords = [(x,y+(1 if abri.au_nord else -1)) for abri in self.abris for x,y in (abri.entree,)]
        self.chemins = self.relier_destinations(batiments,abord_puits,abord_maison,abords)
        self.degager_sentiers()

        self.grille_traqueurs = [ligne[:] for ligne in self.grille]
        self.grille_resident = [["#"]*w for _ in range(h)]
        for x,y,signe in self.maison.cases():
            self.grille_traqueurs[y][x] = "#"
            if signe not in "#oWD":
                self.grille_resident[y][x] = " "
        self.armoires = {(x,y):tuple((x+dx,y+dy) for dx,dy in CARDINALES
                                    if self.grille_resident[y+dy][x+dx]!="#")
                         for x,y in self.maison.marquages("W")}
        self.reprendre()

    def relier_destinations(self,batiments,abord_puits,abord_maison,abords):
        exterieur = [ligne[:] for ligne in self.grille]
        for batiment in batiments:
            for x,y,_ in batiment.cases():
                exterieur[y][x] = "#"
        destinations = ((self.depart,abord_puits),(abord_puits,abord_maison),
                        *((self.depart,pos) for pos in abords),(self.depart,self.route[-1]))
        limite = 2*(self.largeur+self.hauteur)
        chemins = [tuple(itineraire(exterieur,a,b,limite)) for a,b in destinations]
        chemins[-1] += self.route[-2::-1]
        return tuple(chemins)

    def degager_sentiers(self):
        bande = {(x+dx,y+dy) for chemin in (*self.chemins,self.acces) for x,y in chemin
                 for dx in (-1,0,1) for dy in (-1,0,1)}
        obstacles = (self.arbres.keys() | self.buissons) & bande
        for x,y in obstacles:
            self.arbres.pop((x,y),None)
            self.buissons.discard((x,y))
            self.grille[y][x] = " "

    def reprendre(self):
        self.cache = False
        self.ralenti = 0

    def couvert(self,case):
        avant = self.cache
        self.cache = case=="B"
        self.ralenti = SORTIE_BUISSON if self.cache or avant else max(0,self.ralenti-1)
