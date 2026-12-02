"""Les documents et les repères permanents de la campagne."""
import math
from dataclasses import dataclass

import pygame as pg

from game.world.labyrinthe import distances_depuis
from game.systems.qte import AppuisRepetes


CREDITS = (
    ("Iaroslav Lushcheko","Programmation et conception du jeu"),
    ("Eliott Raulet","Conception des niveaux et mécaniques"),
    ("Mohamed El Mekkawy","Interface et systèmes de jeu"),
    ("Ugo Guillemart","Conception sonore et essais"),
)


NOTES = {
    1: ("Feuillet froissé", (
        "Trouve les trois clés en laiton et ouvre la grille du jardin. C’est la seule sortie.",
        "Si tu lis ceci, tu as repris connaissance au sous-sol. Il se peut que même ton nom "
        "te soit étranger. Tu as demandé à venir ici de ton plein gré.",
        "Tu as quelque chose à accomplir. Commence par gagner l’air libre. La grille du jardin "
        "est hors tension et les deux générateurs sont à l’abri dans des bâtiments.",
        "Fais-les tourner tous les deux. Pour le reste, j’espère que ta mémoire te reviendra.",
    )),
    2: ("Le mot du jardin", (
        "Tu me demandais toujours de te retrouver dehors, près des bâtiments. La personne que "
        "tu cherches s’est réfugiée dans la Maison des Saules, près du vieux puits en pierre.",
        "Au puits, les traces de terre continuent vers les volets bleus. J’ai aperçu quelqu’un "
        "aller de fenêtre en fenêtre. J’ai préféré ne pas frapper.",
    )),
    3: ("Une lettre pliée", (
        "Papa,",
        "Tu m’avais promis de venir me sauver. Ils ont retrouvé la maison. J’ai entendu l’un "
        "d’eux dire qu’ils me ramèneraient sous l’hôpital, derrière la porte bleue B-04.",
        "J’ai laissé la clé près de cette lettre. Je me souviens de ta voix, même quand j’ai peur.",
        "Ta fille",
    )),
}

APPUIS_PRISE = 7
DUREE_PRISE = 168


class Prise(AppuisRepetes):
    def __init__(self,ennemi,e_enfoncee,restant=DUREE_PRISE,appuis=0,impulsion=0.195):
        super().__init__(e_enfoncee,restant,appuis,impulsion=impulsion)
        self.ennemi = ennemi


@dataclass(frozen=True)
class Porte:
    devant: tuple[int,int]
    position: tuple[int,int]
    direction: tuple[int,int]

    @property
    def derriere(self):
        return tuple(v+d for v,d in zip(self.position,self.direction))


def objets_sous_sol(grille,depart):
    distances = distances_depuis(grille,depart)
    candidats = []
    for (x,y),distance in distances.items():
        if distance<7 or grille[y][x]!=" ":
            continue
        for dx,dy in ((0,-1),(0,1),(-1,0),(1,0)):
            mx,my = x+dx,y+dy
            px,py = mx+dx,my+dy
            if not (2<=px<len(grille[0])-2 and 2<=py<len(grille)-2):
                continue
            if all(grille[yy][xx]=="#" for xx,yy in (
                    (mx,my),(px,py),(px+dx,py+dy),(px-dy,py+dx),(px+dy,py-dx),
                    (mx-dy,my+dx),(mx+dy,my-dx))):
                candidats.append((abs(distance-13),Porte((x,y),(mx,my),(dx,dy))))
    if not candidats:
        # Les galeries ont aussi des parois minces. La case de la porte suffit au seuil.
        for (x,y),distance in distances.items():
            if distance>=7 and 2<=x<len(grille[0])-2 and 2<=y<len(grille)-2 and grille[y][x]==" ":
                for dx,dy in ((0,-1),(0,1),(-1,0),(1,0)):
                    mx,my = x+dx,y+dy
                    if grille[my][mx]=="#":
                        candidats.append((abs(distance-13),Porte((x,y),(mx,my),(dx,dy))))
    porte = min(candidats,key=lambda candidat:candidat[0])[1]
    choix = ((x,y) for (x,y),d in distances.items() if 1<=d<=4 and grille[y][x]==" ")
    note = min(choix,key=lambda pos: (abs(distances[pos]-2),
                                     pos[0]!=depart[0] and pos[1]!=depart[1],pos[1]))
    return note,porte


def portes_de_service(grille, depart, porte_bleue):
    """Creuse de courtes traversées dans les cloisons et laisse leur porte fermée."""
    distances = distances_depuis(grille,depart)
    largeur,hauteur = len(grille[0]),len(grille)
    trouees = {}
    for ax,ay in distances:
        if grille[ay][ax]!=" ":
            continue
        for dx,dy in ((1,0),(0,1)):
            tunnel = []
            for pas in range(1,7):
                x,y = ax+pas*dx,ay+pas*dy
                if not (1<=x<largeur-1 and 1<=y<hauteur-1):
                    break
                if grille[y][x]!="#":
                    break
                if (grille[y+dx][x+dy]!="#" or grille[y-dx][x-dy]!="#" or
                        math.dist((x,y),porte_bleue.position)<6 or math.dist((x,y),depart)<5):
                    break
                tunnel.append((x,y))
            if not tunnel or (x,y) not in distances or grille[y][x]!=" ":
                continue
            if (x,y) in distances_depuis(grille,(ax,ay),14):
                continue
            vx,vy = tunnel[len(tunnel)//2]
            porte = Porte((vx-dx,vy-dy),(vx,vy),(dx,dy))
            trouees[porte] = (tunnel,min(distances[ax,ay],distances[x,y]))

    candidats = list(trouees)
    portes = []
    if candidats:
        portes.append(min(candidats,key=lambda p:abs(trouees[p][1]-12)))
    while candidats and len(portes)<8:
        candidats = [p for p in candidats if all(math.dist(p.position,q.position)>=10 for q in portes)]
        if candidats:
            portes.append(max(candidats,key=lambda p:min(math.dist(p.position,q.position) for q in portes)))
    for porte in portes:
        for x,y in trouees[porte][0]:
            if (x,y)!=porte.position:
                grille[y][x] = " "
    return tuple(portes)


def pictogrammes_histoire(atlas):
    for ouverte in (False,True):
        image = pg.Surface((32,32),pg.SRCALPHA)
        image.fill((32,49,60),(1,1,30,30))
        pg.draw.rect(image,(105,150,160),(2,2,28,27),2)
        if ouverte:
            image.fill((15,24,28),(5,5,22,22))
            pg.draw.polygon(image,(61,100,120),[(5,6),(13,11),(13,24),(5,28)])
        else:
            image.fill((55,91,115),(5,5,22,22))
            pg.draw.line(image,(76,122,146),(7,7),(7,24),2)
            pg.draw.line(image,(43,69,87),(24,7),(24,25),2)
            image.fill((203,173,113),(21,16,3,4))
        image.fill((23,41,53),(8,8,15,8))
        mini = pg.font.Font(None,10).render("B-04",False,(223,213,178))
        image.blit(mini,mini.get_rect(center=(16,12)))
        atlas.images["porte_bleue_ouverte" if ouverte else "porte_bleue"] = image

        service = pg.Surface((32,32),pg.SRCALPHA)
        if ouverte:
            service.fill((102,91,93),(4,0,24,32))
            for y in (6,16,25):
                pg.draw.line(service,(141,124,116),(5,y),(26,y-1))
            service.fill((61,53,64),(2,1,4,30))
            service.fill((61,53,64),(26,1,4,30))
            pg.draw.polygon(service,(130,108,92),((5,6),(11,9),(10,25),(5,30)))
            pg.draw.line(service,(211,162,97),(9,17),(10,17),2)
        else:
            pg.draw.rect(service,(47,42,52),(1,1,30,30),border_radius=2)
            pg.draw.rect(service,(136,112,98),(3,3,26,26),2)
            pg.draw.rect(service,(103,84,82),(6,6,20,20))
            pg.draw.rect(service,(157,135,116),(8,8,12,6),1)
            pg.draw.rect(service,(65,66,75),(9,9,10,4))
            pg.draw.line(service,(192,146,91),(21,17),(24,17),2)
        atlas.images["service_ouverte" if ouverte else "service_fermee"] = service
