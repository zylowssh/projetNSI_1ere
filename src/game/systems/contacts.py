"""Corps des personnages et retour visuel et sonore des attaques."""
from array import array
from functools import lru_cache
import math
import random

import pygame as pg


ECART_CORPS = 0.56


def fraction_avance(depart,arrivee,centres,ecart=ECART_CORPS):
    """Première intersection du déplacement avec un corps circulaire."""
    dx,dy = arrivee[0]-depart[0],arrivee[1]-depart[1]
    longueur2 = dx*dx+dy*dy
    disponible = 1.0
    if not longueur2:
        return disponible
    for x,y in centres:
        ox,oy = depart[0]-x,depart[1]-y
        projection = ox*dx+oy*dy
        if projection>=0:
            continue  # On s’éloigne, y compris si la case d’arrivée était occupée au chargement.
        ecart2 = ox*ox+oy*oy-ecart*ecart
        discriminant = projection*projection-longueur2*ecart2
        if discriminant>0:
            contact = (-projection-math.sqrt(discriminant))/longueur2
            disponible = min(disponible,max(0,contact))
    return disponible


def mouvement_libre(depart,arrivee,centres,ecart=ECART_CORPS):
    return fraction_avance(depart,arrivee,centres,ecart)>=1


@lru_cache(maxsize=3)
def son_impact(nature):
    config = pg.mixer.get_init()
    if not config or config[1]!=-16:
        return None
    frequence,_,canaux = config
    rng = random.Random(976 if nature=="brendan" else 351)
    duree = 0.50 if nature=="morsure" else 0.38
    pcm = array("h")
    grave = phase = 0
    for i in range(round(frequence*duree)):
        t = i/frequence
        bruit = rng.uniform(-1,1)
        grave += 0.045*(bruit-grave)
        if nature=="brendan":
            # Coup mat, puis froissement du manteau.
            phase += math.tau*(46+95*math.exp(-t*36))/frequence
            impact = math.sin(phase)*math.exp(-t*17)+grave*math.exp(-abs(t-0.085)*23)
        else:
            # Grondement rauque et claquements de mâchoire décalés.
            phase += math.tau*(72+34*math.sin(13*t))/frequence
            dents = math.exp(-t*65)+0.70*math.exp(-abs(t-0.09)*85)
            impact = (math.sin(phase+2.6*math.sin(phase*1.7))*0.49+grave)*math.exp(-t*7)+bruit*dents*0.52
            if nature=="morsure":
                impact += 0.61*bruit*math.exp(-abs(t-0.17)*26)
        echantillon = round(20000*max(-1,min(1,impact))*min(1,t*800,(duree-t)*40))
        pcm.extend([echantillon]*canaux)
    return pg.mixer.Sound(buffer=pcm.tobytes())


@lru_cache(maxsize=2)
def vignette(taille):
    image = pg.Surface((120,72),pg.SRCALPHA)
    for y in range(72):
        for x in range(120):
            bord = min(1,((x-59.5)/60)**2+((y-35.5)/36)**2)
            image.set_at((x,y),(144,29,39,round(184*bord**1.65)))
    return pg.transform.smoothscale(image,taille)


def dessiner_impact(surface,age,direction):
    if age<0 or age>=26:
        return
    force = (1-age/26)**2
    secousse = min(surface.get_size())*0.014*force*math.cos(age*1.05)
    surface.scroll(round(secousse*direction[0]),round(secousse*direction[1]))
    voile = vignette(surface.get_size())
    voile.set_alpha(round(255*force))
    surface.blit(voile,(0,0))
