"""Effets de jeu du foyer au sol, en pas de simulation de 1/60 s."""
import math

import pygame as pg


DUREE = 5*60
EXPOSITION = 2*60
RAYON = 1.65


class Foyer:
    def __init__(self,position,jeu,mur_entre):
        self.position = position
        self.restant = DUREE
        self.etincelles = []
        for i in range(42):
            angle = i*2.399963
            d = RAYON*0.93*math.sqrt((i+0.5)/42)
            p = (position[0]+math.cos(angle)*d,position[1]+math.sin(angle)*d)
            if not mur_entre(position,p,jeu):
                self.etincelles.append((p,i))

    def touche(self,position,jeu,mur_entre):
        return math.dist(self.position,position)<=RAYON and not mur_entre(self.position,position,jeu)

    def dessiner(self,surface,projeter,taille):
        centre = projeter(*self.position)
        rayon = math.ceil(taille*(RAYON+0.65))
        cadre = pg.Rect(0,0,2*rayon,2*rayon)
        cadre.center = centre
        if not surface.get_rect().colliderect(cadre):
            return
        image = pg.Surface(cadre.size,pg.SRCALPHA)
        alpha = min(1,self.restant/25)
        age = DUREE-self.restant
        for (x,y),index in self.etincelles:
            sx,sy = projeter(x,y)
            sx,sy = sx-cadre.x,sy-cadre.y
            a = round(alpha*(45+index%5*6))
            pg.draw.ellipse(image,(173,79,32,a),(sx-taille*0.26,sy-taille*0.15,taille*0.52,taille*0.36))
            phase = (age/24+index*0.31)%1
            h = max(3,round(taille*(0.16+0.26*phase)*(1-0.7*phase)))
            largeur = max(2,round(taille*(0.10+0.09*(1-phase))))
            teinte = (246,132+round(74*phase),65+round(58*phase),round(alpha*(217-90*phase)))
            pg.draw.polygon(image,teinte,[(sx-largeur,sy),(sx-largeur//2,sy-h//2),
                                        (sx+round((phase-0.4)*largeur),sy-h),(sx+largeur,sy-1)])
        surface.blit(image,cadre)


def avancer_foyers(foyers,ennemis,jeu,mur_entre):
    for e in ennemis:
        dedans = any(f.touche((e.x,e.y),jeu,mur_entre) for f in foyers)
        e.exposition = e.exposition+1 if dedans else 0
    ennemis[:] = [e for e in ennemis if e.exposition <= EXPOSITION]
    for foyer in foyers:
        foyer.restant -= 1
    foyers[:] = [f for f in foyers if f.restant>0]
