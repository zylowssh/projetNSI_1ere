"""Prolonge le lettrage HelpMe pour les accents et l’alphabet cyrillique."""
import random
import unicodedata
from functools import lru_cache

import pygame as pg


HOMOGRAPHES = dict(zip("АВЕКМНОРСТХ","ABEKMHOPCTX"))
# Chaque trait est défini sur une grille de dix unités, du haut vers le bas.
TRACES = {
    "Б": (((9,0),(1,0),(1,10),(7,9.7),(9,8),(8,5.5),(1,5)),),
    "Г": (((1,10),(1,0),(9,0)),),
    "Д": (((2,10),(4,7),(4.8,0),(8,0),(8,10)),((0,12),(0,10),(10,10),(10,12))),
    "Ж": (((5,0),(5,10)),((0,0),(5,5),(0,10)),((10,0),(5,5),(10,10))),
    "З": (((1,1),(4,0),(8,1),(9,3),(6,5),(4,5)),((6,5),(9,6.5),(9,9),(6,10),(1,9))),
    "И": (((0,0),(1,10),(9,0),(9,10)),),
    "Л": (((0,10),(3,8),(4.6,0),(9,0),(9,10)),),
    "П": (((0.7,10),(0.7,0),(9.5,0),(9.5,10)),),
    "У": (((0,0),(5.5,6)),((9.5,0),(5.5,7),(3,10),(1,10))),
    "Ф": (((5,0),(5,10)),((5,1.6),(1,3),(0.5,6),(2.4,8),(7.8,8),(9.5,6),(9,3),(5,1.6))),
    "Ц": (((0.5,0),(0.5,10),(8.5,10),(8.5,0)),((8.5,10),(10,10),(10,12))),
    "Ч": (((0.3,0),(0.8,3.5),(2,5),(8.8,5)),((8.8,0),(9,10))),
    "Ш": (((0.3,0),(0.5,10),(9.5,10),(9.5,0)),((5,0),(5,10))),
    "Щ": (((0.3,0),(0.5,10),(9,10),(9,0)),((4.8,0),(4.8,10)),((9,10),(10,10),(10,12))),
    "Ъ": (((0,0),(3,0),(3,10),(7,10),(9.5,8.7),(9,6),(7,5),(3,5)),),
    "Ы": (((0,0),(0.5,10),(4.5,10),(6.4,8.5),(6,6),(3.6,5),(0.4,5)),((9.5,0),(9.5,10))),
    "Ь": (((1,0),(1.2,10),(6.5,10),(9,8.5),(8.6,6),(6.3,5),(1.3,5)),),
    "Э": (((1,1),(4,0),(7,1),(9,3.5),(9,7),(7,9.6),(4,10),(1,8.9)),((4,5),(9,5))),
    "Ю": (((0.4,0),(0.4,10)),((0.4,5),(3.5,5)),
          ((3.5,5),(4.5,1.4),(6.7,0),(9.3,1.2),(10,5),(9.4,8.5),(6.9,10),(4.1,8.8),(3.5,5))),
    "Я": (((9,10),(9,0),(4,0),(1.3,1.5),(1,4),(3.5,5.5),(9,5.5)),((5.5,5.5),(0.5,10))),
}
PONCTUATION = {"’":"'", "–":"-", "—":"-", "…":"...", "«":'"', "»":'"'}


def griffer(surface, points, hasard, taille):
    largeur = max(2,round(taille*.088))
    pg.draw.lines(surface,(249,249,249,237),False,points,largeur)
    for i in range(1,len(points)):
        x1,y1 = points[i-1]
        x2,y2 = points[i]
        dx,dy = x2-x1,y2-y1
        ecart = max(1,taille*.09)
        for _ in range(5):
            b = hasard.choice((-1,1))*hasard.uniform(.33*ecart,1.06*ecart)
            a = hasard.uniform(-.22,.48)
            c = hasard.uniform(.58,1.23)
            pg.draw.line(surface,(255,255,255,hasard.randint(145,249)),
                         (x1+dx*a+b,y1+dy*a-b*.34),(x1+dx*c+b*.48,y1+dy*c+b*.27),
                         hasard.choice((1,1,2)))
        pg.draw.line(surface,(255,255,255,255),(x1,y1),(x2,y2))


class PoliceGriffee:
    def __init__(self,taille):
        self.taille = taille
        self.base = pg.font.Font("assets/fonts/HelpMe.ttf",taille)
        self.secours = pg.font.SysFont("segoeui",taille)
        self.hauteur = self.base.get_height()
        self.encre = self.base.render("H",True,"white").get_bounding_rect()
        self.marge = max(4,round(taille*.19))

    @lru_cache(maxsize=768)
    def glyphe(self,lettre):
        famille = unicodedata.normalize("NFD",lettre)
        signe = famille[0]
        accents = famille[1:]
        latin = HOMOGRAPHES.get(signe,PONCTUATION.get(signe,signe))
        echelle = 2
        if signe in TRACES:
            large = signe in "ЖШЩЮЫ"
            largeur = max(4,round(self.taille*(.88 if large else .66)))
            hauteur = self.encre.h*.78
            haut = self.marge+self.encre.y+self.encre.h*.09
            image = pg.Surface((largeur*echelle,(self.hauteur+self.marge)*echelle),pg.SRCALPHA)
            hasard = random.Random(ord(signe))
            for trait in TRACES[signe]:
                points = [((2+x*(largeur-4)/10)*echelle,(haut+y*hauteur/10)*echelle) for x,y in trait]
                griffer(image,points,hasard,hauteur*echelle)
            image = pg.transform.smoothscale(image,(largeur,self.hauteur+self.marge))
        else:
            fonte = self.base if latin.isascii() else self.secours
            car = fonte.render(latin,True,"white")
            image = pg.Surface((max(1,car.get_width()),max(self.hauteur,car.get_height())+self.marge),pg.SRCALPHA)
            image.blit(car,(0,self.marge))

        if accents:
            x = image.get_width()//2
            y = max(2,self.marge-2)
            amplitude = max(2,round(self.taille*.09))
            trait = max(1,round(self.taille*.036))
            blanc = (255,255,255)
            for accent in accents:
                if accent=="\u0308":
                    for dx in (-amplitude,amplitude):
                        pg.draw.circle(image,blanc,(x+dx,y),trait)
                elif accent=="\u0327":
                    bas = image.get_height()-2
                    pg.draw.lines(image,blanc,False,((x+1,bas-amplitude),(x+3,bas-1),(x-1,bas)),trait)
                elif accent in ("\u0302","\u0306"):
                    delta = -amplitude if accent=="\u0302" else amplitude//2
                    pg.draw.lines(image,blanc,False,((x-amplitude,y),(x,y+delta),(x+amplitude,y-1)),trait)
                else:
                    dx = -amplitude if accent=="\u0300" else amplitude
                    pg.draw.line(image,blanc,(x-dx//2,y+1),(x+dx,y-amplitude),trait)
        return image

    @lru_cache(maxsize=220)
    def masque(self,texte):
        texte = texte.upper()
        if texte.isascii():
            return self.base.render(texte,True,"white")
        glyphes = [self.glyphe(c) for c in texte]
        image = pg.Surface((sum(g.get_width() for g in glyphes),max(g.get_height() for g in glyphes)),pg.SRCALPHA)
        x = 0
        for glyphe in glyphes:
            image.blit(glyphe,(x,0))
            x += glyphe.get_width()
        return image

    def size(self,texte):
        return self.masque(texte).get_size()

    def render(self,texte,antialias,couleur):
        image = self.masque(texte).copy()
        image.fill(pg.Color(couleur),special_flags=pg.BLEND_RGBA_MULT)
        return image
