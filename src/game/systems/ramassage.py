"""Petites animations de ramassage synchronisées avec les pas de simulation."""
from array import array
from dataclasses import dataclass
from functools import lru_cache
import math
import random

import pygame as pg

from game.visuals.decor import centrer


TEINTES = {"cle": (255,213,122), "spray": (222,180,146),
           "bouteille": (172,214,188),
           "chiffon": (235,220,183), "allumettes": (237,164,110),
           "bandage": (162,213,177), "cle_maison": (183,208,218)}


@lru_cache(maxsize=6)
def bruit_pas(surface, course=False):
    """Un pas court et discret, sans dépendre d'un fichier audio externe.

    Les sons restent volontairement peu présents : ils donnent du poids au
    personnage sans masquer les ennemis ou les repères sonores du niveau.
    """
    config = pg.mixer.get_init()
    if not config or config[1] != -16:
        return None
    frequence, _, canaux = config
    duree = 0.105 if course else 0.135
    graine = {"beton": 17, "herbe": 31, "terre": 47}.get(surface, 17) + 101*course
    hasard = random.Random(graine)
    pcm = array("h")
    for i in range(round(frequence*duree)):
        t = i/frequence
        enveloppe = min(1,t*190)*math.exp(-t*(30 if course else 24))
        bruit = hasard.uniform(-1,1)
        if surface == "herbe":
            valeur = bruit*0.50 + math.sin(math.tau*104*t)*0.10
        elif surface == "terre":
            valeur = bruit*0.66 + math.sin(math.tau*83*t)*0.08
        else:
            valeur = bruit*0.22 + math.sin(math.tau*148*t)*0.34
        pcm.extend([round(1850*enveloppe*valeur)]*canaux)
    return pg.mixer.Sound(buffer=pcm.tobytes())


@lru_cache(maxsize=2)
def tintement(cle):
    config = pg.mixer.get_init()
    if not config or config[1] != -16:
        return None
    frequence, _, canaux = config
    notes = ((659,0.0),(988,0.095)) if cle else ((523,0.0),)
    duree = 0.48 if cle else 0.28
    pcm = array("h")
    for i in range(round(frequence*duree)):
        t = i/frequence
        valeur = 0.0
        for hz,debut in notes:
            dt = t-debut
            if dt >= 0:
                enveloppe = min(1,dt*180)*math.exp(-dt*13)*min(1,(duree-t)*80)
                valeur += enveloppe*(math.sin(math.tau*hz*dt)+0.23*math.sin(math.tau*hz*2*dt))
        pcm.extend([round(valeur*3400)]*canaux)
    return pg.mixer.Sound(buffer=pcm.tobytes())


@lru_cache(maxsize=1)
def bruit_manivelle():
    config = pg.mixer.get_init()
    if not config or config[1] != -16:
        return None
    frequence,_,canaux = config
    r = random.Random(31)
    pcm = array("h")
    for i in range(round(0.78*frequence)):
        t = i/frequence
        a = t%0.13
        attaque = min(1,a*650)*math.exp(-a*58)*min(1,(0.78-t)*45)
        dent = r.uniform(-1,1)*0.48+math.sin(math.tau*392*t)*0.35+math.sin(math.tau*858*t)*0.17
        pcm.extend([round(6800*attaque*dent)]*canaux)
    return pg.mixer.Sound(buffer=pcm.tobytes())


@dataclass
class Ramassage:
    nom: str
    pos: tuple
    debut: int

    @property
    def duree(self):
        return 80 if self.nom == "cle" else 45

    def dessiner(self, surface, atlas, camera, taille, instant, cible_cle):
        age = instant-self.debut
        x,y = (round((v+0.5)*taille-c) for v,c in zip(self.pos,camera))
        teinte = TEINTES[self.nom]
        etoiles = 10 if self.nom == "cle" else 6
        t = min(age/40,1.0)
        if t < 1:
            for i in range(etoiles):
                angle = math.tau*i/etoiles+0.22
                distance = taille*(0.16+(1-(1-t)**2)*(0.52+0.14*(i%3)))
                xx = round(x+math.cos(angle)*distance)
                yy = round(y+math.sin(angle)*distance-0.24*taille*t)
                r = max(1,round(taille*0.075*(1-t)))
                pg.draw.line(surface,teinte,(xx-r,yy),(xx+r,yy))
                pg.draw.line(surface,teinte,(xx,yy-r),(xx,yy+r))
        if self.nom == "cle":
            t = min(1,max(0,(age-15)/46))
            k = t*t*(3-2*t)
            tx,ty = cible_cle
            if age < 62:
                cx = x+(tx-x)*k
                cy = y+(ty-y)*k-taille*(0.30+1.6*math.sin(math.pi*t))
                centrer(surface,atlas.sprite("cle",max(10,round(taille*(0.64-0.22*k)))),
                        (cx,cy))
            else:
                t = (age-62)/18
                rayon = max(3,round(taille*(0.19+t*0.39)))
                for i in range(8):
                    a = math.tau*i/8
                    xx,yy = round(tx+math.cos(a)*rayon),round(ty+math.sin(a)*rayon)
                    pg.draw.circle(surface,teinte,(xx,yy),2 if t<0.6 else 1)
        else:
            t = age/self.duree
            taille_image = max(2,round(taille*0.50*min(1,3*(1-t))))
            centrer(surface,atlas.sprite(self.nom,taille_image),(x,y-taille*(0.2+t*0.75)))
