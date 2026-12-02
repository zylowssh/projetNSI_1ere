"""Plans et simulation de l'hôpital avant sa fermeture. Positions en cases."""
import math
from collections import deque

import pygame as pg

from game.visuals.decor import distance_mur
from game.world.labyrinthe import itineraire


PORTAIL = (33, 35)
ENTREE = (34, 17)
SERVICE = (53, 8)
ESCALIER = (44, 25)
SOUS_SOL = (3, 5)
CLE = (6, 5)
REGISTRE = (17, 15)
DEPART = (33, 40)
PERSONNEL = (33, 34)


def case(position):
    return tuple(math.floor(a + .5) for a in position)


def tourner(angle, cible, vitesse):
    delta = (cible - angle + 180) % 360 - 180
    return angle + max(-vitesse, min(vitesse, delta))


def orientation(depart, arrivee):
    return math.degrees(math.atan2(arrivee[1]-depart[1], arrivee[0]-depart[0]))


class Plan:
    def __init__(self, lieu, simple=False, difficile=False):
        self.lieu = lieu
        w, h = (68, 47) if lieu == "parc" else (50, 32)
        self.grille = [["#"] * w for _ in range(h)]
        self.elements = []
        self.patrouilles = []
        self.bouteilles = set()
        if lieu == "parc":
            self.parc()
            if simple:
                self.bouteilles.update(((29,36),(38,24)))
        else:
            self.interieur(lieu == "etage")
            if simple:
                self.bouteilles.add((41,15))
        if difficile:
            self.bouteilles.discard((36,23) if lieu=="parc" else (42,8))
        self.bouteilles_depart = self.bouteilles.copy()

    def remplir(self, zone, valeur):
        x,y,w,h = zone
        for ligne in self.grille[y:y+h]:
            ligne[x:x+w] = [valeur]*w

    def poser(self, genre, zone, solide=True):
        self.elements.append((genre,zone))
        if solide:
            self.remplir(zone, "#")

    def parc(self):
        self.remplir((1,1,66,45), " ")
        for zone in ((5,2,58,1),(5,3,1,30),(62,3,1,30),(5,33,8,1),(15,33,15,1),(37,33,26,1)):
            self.poser("mur" if zone[1]==33 and zone[0]<30 else "fer",zone)
        self.poser("portail",(30,33,7,1))
        self.poser("hopital",(18,4,35,13))
        self.poser("voiture",(35,39,2,4))
        for x,y,w,h in ((14,21,8,2),(24,24,2,4),(40,22,6,2),(50,27,6,2),(10,9,2,6)):
            self.poser("haie",(x,y,w,h))
        for x,y in ((8,29),(11,18),(26,20),(46,28),(57,18),(57,7),(27,29),(20,38),
                    (9,40),(23,43),(48,38),(53,41),(57,35),(3,36),(3,19),(64,25),
                    (65,10),(60,42),(17,26),(8,6),(26,38),(43,42)):
            self.poser("arbre",(x,y,1,1))
        for x,y in ((26,22),(46,19),(38,29),(9,26)):
            self.poser("banc",(x,y,2,1))
        self.patrouilles = [
            [(27,25),(34,25),(34,19),(29,19)],
            [(47,26),(55,26),(55,17),(48,17)],
            [(11,28),(20,28),(20,24),(12,24)],
        ]
        self.bouteilles.update(((13,37),(23,30),(36,23),(59,21)))

    def interieur(self, haut):
        # Des portes aux deux extrémités de chaque aile créent des boucles d'évitement.
        self.remplir((2,2,46,28), " ")
        for y in (11,19):
            self.remplir((2,y,46,1), "#")
            for x in (4,10,16,22,28,34,40,45):
                self.remplir((x,y,2,1), " ")
        for x in (13,25,37):
            self.remplir((x,2,1,9), "#")
            self.remplir((x,20,1,10), "#")
            for y in (7,24):
                self.remplir((x,y,1,2), " ")
        for genre,zone in (
            ("comptoir",(18,14,6,1)),("banc",(30,17,3,1)),("banc",(8,13,3,1)),
            ("casiers",(39,3,1,3)),("bureau",(19,4,3,2)),("bureau",(27,23,3,2)),
            ("armoire",(16,21,1,4)),("chariot",(35,8,1,1)),
        ):
            self.poser(genre,zone)
        for x,y in ((4,22),(8,26),(29,3),(33,7),(20,26),(40,21)):
            self.poser("lit" if haut or x in (4,8) else "chariot",(x,y,2,1))
        if haut:
            self.poser("casiers",(4,3,6,1))
            self.poser("bureau",(5,4,3,1))
            for x,y in ((16,3),(16,6),(26,4),(27,26),(39,7)):
                self.poser("chariot",(x,y,1,1))
            for zone in ((21,12,4,1),(24,13,1,2),(4,24,4,1),(28,6,3,1),(29,27,3,1)):
                self.poser("rideau",zone)
            for zone in ((3,8,2,1),(7,8,2,1),(22,22,1,3)):
                self.poser("archives",zone)
        else:
            for zone in ((7,15,2,1),(10,15,2,1),(38,5,3,1),(30,14,3,1)):
                self.poser("sieges",zone)
            for zone in ((16,4,1,2),(28,27,4,1),(23,3,1,3)):
                self.poser("archives",zone)
            for x,y in ((3,17),(25,13),(40,18),(22,28)):
                self.poser("plante",(x,y,1,1))
        self.bouteilles.update(((12,16),(35,22),(42,8)))
        self.patrouilles = ([[(11,8),(20,8),(20,16),(11,16)],
                             [(30,13),(43,13),(43,23),(34,23)]]
                            if haut else [[(16,16),(33,16),(33,10),(21,10)],
                                          [(26,23),(35,23),(35,17),(24,17)]])

    def libre(self, p):
        for a in (-.31,.31):
            for b in (-.31,.31):
                x,y = case((p[0]+a,p[1]+b))
                if not (0<=y<len(self.grille) and 0<=x<len(self.grille[0])) or self.grille[y][x]=="#":
                    return False
        return True


class Veilleur:
    def __init__(self, circuit):
        self.circuit = circuit
        self.p = pg.Vector2(circuit[0])
        self.angle = orientation(self.p,circuit[1])
        self.index = 0
        self.mode = "ronde"
        self.chemin = deque()
        self.attente = .7
        self.temps = self.soupcon = 0
        self.bruit = None

    def route(self, plan, cible):
        self.chemin = itineraire(plan.grille,case(self.p),case(cible),180)

    def entendre(self, plan, bruit):
        if self.p.distance_to(bruit)>9 or self.soupcon>.86:
            return
        trajet = itineraire(plan.grille,case(self.p),case(bruit),15)
        if trajet:
            self.chemin = trajet
            self.mode, self.attente, self.bruit = "ecoute",1.15,tuple(bruit)

    def avancer(self, plan, dt, vitesse, autres):
        while self.chemin and self.p.distance_to(self.chemin[0])<.04:
            self.chemin.popleft()
        if not self.chemin:
            return False
        cible = self.chemin[0]
        delta = pg.Vector2(cible)-self.p
        self.angle = tourner(self.angle, orientation(self.p,cible), dt*180)
        essai = self.p+delta.normalize()*min(delta.length(),vitesse*dt)
        if all(essai.distance_to(q)>=.62 or essai.distance_to(q)>self.p.distance_to(q) for q in autres):
            self.p = essai
        return True

    def pas(self, plan, joueur, dt, regles, autres):
        self.temps += dt
        if self.mode == "ecoute":
            self.angle = tourner(self.angle,orientation(self.p,self.bruit),125*dt)
            self.attente -= dt
            if self.attente<=0:
                self.mode = "enquete"
        elif self.mode == "observe":
            self.attente -= dt
            self.angle += math.cos(2.6*self.attente)*115*dt
            if self.attente<=0:
                self.mode = "ronde"
                self.route(plan,self.circuit[self.index])
        elif self.attente>0:
            self.attente -= dt
        elif not self.avancer(plan,dt,(.92 if self.mode=="enquete" else 1.28)*regles.vitesse,autres):
            if self.mode=="enquete":
                self.mode,self.attente = "observe",3.4
            else:
                self.index = (self.index+1)%len(self.circuit)
                self.route(plan,self.circuit[self.index])
                self.attente = .8
        diff = joueur-self.p
        dist = diff.length()
        portee = 7.0 if regles.reserves else (9.1 if regles.palette_uniforme else 8.0)
        angle = abs((orientation(self.p,joueur)-self.angle+180)%360-180)
        voit = dist<portee and (dist<1.55 or angle<45) and (
            dist<.01 or distance_mur(plan.grille,self.p+(.5,.5),diff.x/dist,diff.y/dist,dist)>=dist-.01)
        delai = 3.8 if regles.reserves else (1.85 if regles.palette_uniforme else 2.8)
        self.soupcon = max(0,min(1,self.soupcon + dt*((1.30-.45*dist/portee)/delai if voit else -.42)))


class Infiltration:
    def __init__(self, regles):
        self.regles = regles
        self.plans = {nom:Plan(nom,regles.reserves,regles.palette_uniforme) for nom in ("parc","rdc","etage")}
        self.patrouilles = {}
        self.cle = False
        self.stock = 0
        self.fin = False
        self.message = ""
        self.duree_message = self.animation = 0
        self.sons = []
        self.changer("parc",DEPART)

    def changer(self, lieu, depart):
        self.lieu = lieu
        self.plan = self.plans[lieu]
        if lieu not in self.patrouilles:
            self.patrouilles[lieu] = [Veilleur(points) for points in self.plan.patrouilles]
        self.acteurs = self.patrouilles[lieu]
        self.joueur = pg.Vector2(depart)
        self.vols, self.eclats = [], []
        self.message,self.duree_message = "",0
        self.garde = None
        self.escorte = 0
        self.garde_bloque = 0
        self.fondu = .65

    def dire(self, message):
        self.message,self.duree_message = message,3.8

    def centres(self):
        return [v.p for v in self.acteurs]+([pg.Vector2(PERSONNEL)] if self.lieu=="parc" else [])

    def marcher(self, direction, dt, course=False):
        d = pg.Vector2(direction)
        if self.garde or not d.length_squared():
            return
        d.scale_to_length((6.2 if course else 4.25)*dt)
        for axe in (0,1):
            cible = self.joueur.copy()
            cible[axe] += d[axe]
            if self.plan.libre(cible) and all(cible.distance_to(p)>=.62 or
                cible.distance_to(p)>self.joueur.distance_to(p) for p in self.centres()):
                self.animation += abs(d[axe])
                self.joueur = cible

    def action_proche(self):
        if self.garde:
            return None
        if self.lieu=="parc":
            points = ((PORTAIL,"portail"),(ENTREE,"entree"),(SERVICE,"service"))
        else:
            points = ((ESCALIER,"descendre" if self.lieu=="etage" else "monter"),)
            if self.lieu=="rdc":
                points += ((SOUS_SOL,"sous_sol"),(REGISTRE,"registre"))
            elif not self.cle:
                points += ((CLE,"cle"),)
        return next((action for p,action in points if self.joueur.distance_to(p)<=1.55),None)

    def agir(self):
        action = self.action_proche()
        if action=="service":
            self.changer("rdc",(46,16))
        elif action=="monter":
            self.changer("etage",(44,24))
        elif action=="descendre":
            self.changer("rdc",(44,24))
        elif action=="cle":
            self.cle = True
            self.sons.append("cle")
            self.dire("obtenue")
        elif action=="sous_sol" and self.cle:
            self.fin = True
            self.sons.append("verrou")
        elif action:
            self.dire("dit_"+action)

    def lancer(self, point):
        if self.garde or not self.stock:
            return
        direction = pg.Vector2(point)-self.joueur
        distance = min(9,direction.length())
        if distance<.1:
            return
        direction = direction.normalize()
        distance = min(distance,max(0,distance_mur(self.plan.grille,self.joueur+(.5,.5),
                         direction.x,direction.y,distance)-.04))
        self.vols.append([self.joueur.copy(),direction,distance])
        self.stock -= 1

    def alarme(self):
        # Le garde entre par un passage praticable, puis rejoint réellement l'intrus.
        origine = case(self.joueur)
        bords = ([(33,31),(53,18),(15,29)] if self.lieu=="parc" else [(44,24),(46,16),(4,9)])
        depart = min((p for p in bords if math.dist(p,origine)>3.5),key=lambda p:math.dist(p,origine))
        grille=[ligne.copy() for ligne in self.plan.grille]
        for corps in self.acteurs:
            x,y=case(corps.p)
            for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                pos=(x+dx,y+dy)
                if math.dist(corps.p,pos)<1.02 and pos!=origine:
                    grille[pos[1]][pos[0]]="#"
        # La sécurité peut aussi intervenir par un autre couloir si un patient obstrue le premier.
        trajets = [(p,itineraire(grille,p,origine,180)) for p in (depart,*bords) if grille[p[1]][p[0]]!="#"]
        depart, chemin = next(((p,c) for p,c in trajets if c and math.dist(p,origine)>3.5),(depart,deque()))
        if not chemin:
            # Un intrus acculé ne laisse pas forcément la place de le rejoindre.
            accessibles = [(x,y) for y in range(max(1,origine[1]-3),min(len(grille)-1,origine[1]+4))
                           for x in range(max(1,origine[0]-3),min(len(grille[0])-1,origine[0]+4))
                           if grille[y][x]!="#"]
            for proche in sorted(accessibles,key=lambda p:math.dist(p,origine)):
                chemin=itineraire(grille,depart,proche,180)
                if chemin:
                    break
        self.garde = Veilleur([depart,origine])
        self.garde.chemin = chemin
        self.sons.append("alarme")
        self.dire("alarme")

    def expulser(self):
        self.patrouilles.clear()
        for plan in self.plans.values():
            plan.bouteilles = plan.bouteilles_depart.copy()
        self.stock = 0
        self.changer("parc",DEPART)
        self.dire("expulse")

    def avancer(self, dt):
        self.fondu = max(0,self.fondu-dt)
        self.duree_message = max(0,self.duree_message-dt)
        if self.garde:
            if self.garde.p.distance_to(self.joueur)>.76 and self.garde.chemin and self.garde_bloque<.9:
                avant = self.garde.p.copy()
                self.garde.avancer(self.plan,dt,5.6,self.centres()+[self.joueur])
                self.garde_bloque = self.garde_bloque+dt if self.garde.p==avant else 0
            else:
                self.escorte += dt
                if self.escorte>1.45:
                    self.expulser()
            return
        for pos in tuple(self.plan.bouteilles):
            if self.joueur.distance_to(pos)<.68:
                self.stock += 1
                self.plan.bouteilles.remove(pos)
                self.sons.append("objet")
        for vol in self.vols[:]:
            pas = min(dt*13,vol[2])
            vol[0] += vol[1]*pas
            vol[2] -= pas
            if vol[2]<.001:
                self.eclats.append((vol[0],.85))
                for v in self.acteurs:
                    v.entendre(self.plan,vol[0])
                self.vols.remove(vol)
                self.sons.append("verre")
        self.eclats = [(p,t-dt) for p,t in self.eclats if t>dt]
        for v in self.acteurs:
            # La grille de fer sépare la file de visiteurs et la cour.
            if self.lieu=="parc" and self.joueur.y>=33:
                cible = pg.Vector2(-100,-100)
            else:
                cible = self.joueur
            v.pas(self.plan,cible,dt,self.regles,[self.joueur]+[a.p for a in self.acteurs if a is not v])
            if v.soupcon>=1:
                self.alarme()
                break
