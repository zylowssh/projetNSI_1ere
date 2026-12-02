"""Faisceau à bords diffus, ombres des murs et veilleuses du décor."""
import math
from functools import lru_cache

import pygame as pg

from game.visuals.decor import distance_mur


PIX = 22
DEMI_ANGLE = 34
DEMI_ANGLE_RAD = math.radians(DEMI_ANGLE)
PENTE_FAISCEAU = math.tan(DEMI_ANGLE_RAD)
DIRECTIONS = [(math.cos(math.radians(a)), math.sin(math.radians(a)), a) for a in range(360)]


def portees(jardin=False,couvert=False,foret=False):
    if couvert:
        return 1.45, 3.8
    if foret:
        return 3.25, 8.7
    return (5.8,10.5) if jardin else (2.85,10.5)


def lueur(rayon, couleur, directionnelle=False):
    r = math.ceil(rayon*PIX)
    img = pg.Surface((2*r+1,2*r+1))
    palette = [img.map_rgb(tuple(round(c*k/255) for c in couleur)) for k in range(256)]
    pixels = pg.PixelArray(img)
    inverse_r2 = (rayon*PIX)**-2
    for y in range(-r,r+1):
        debut = max(1,math.ceil(abs(y)/PENTE_FAISCEAU)) if directionnelle else -r
        for x in range(debut,r+1):
            d2 = (x*x+y*y)*inverse_r2
            if d2 >= 1:
                continue
            k = (1-d2)**1.65
            if directionnelle:
                azimut = abs(math.atan2(y,x))
                plume = min(1,max(0,(DEMI_ANGLE_RAD-azimut)/math.radians(13)))
                k *= plume*plume*(3-2*plume)*(0.81+0.19*math.exp(-34*azimut*azimut))
            pixels[r+x,r+y] = palette[round(255*k)]
    pixels.close()
    if directionnelle:
        hauteur = math.ceil(r*math.sin(DEMI_ANGLE_RAD))
        return img.subsurface((r,r-hauteur,r+1,2*hauteur+1)).copy()
    return img


def masque_vue(surface, grille, origine, rayon, angle=None, proche=0.0):
    cx,cy = surface.get_rect().center
    points = []
    directions = DIRECTIONS if angle is not None else DIRECTIONS[::3]
    for dx,dy,a in directions:
        limite = rayon
        if angle is not None and abs((a-angle+180)%360-180) > DEMI_ANGLE+1:
            limite = proche
        # La lumière s'arrête sur la face du mur. Une mince zone de pénombre
        # évite un trait abrupt à la jonction des parois et du sol.
        d = min(limite,distance_mur(grille,origine,dx,dy,limite)+0.20)*PIX
        points.append((round(cx+dx*d),round(cy+dy*d)))
    surface.fill((0,0,0))
    pg.draw.polygon(surface,(255,255,255),points)


class Eclairage:
    def __init__(self):
        self.faisceaux = (lueur(portees()[1],(171,153,123),True),
                          lueur(portees(couvert=True)[1],(150,151,134),True),
                          lueur(portees(foret=True)[1],(163,155,127),True))
        self.proches = (lueur(portees()[0],(126,122,111)),
                        lueur(portees(jardin=True)[0],(107,116,115)),
                        lueur(portees(couvert=True)[0],(158,166,151)),
                        lueur(portees(foret=True)[0],(113,122,110)))
        diametre = 2*math.ceil(portees()[1]*PIX)+1
        self.patch = pg.Surface((diametre,diametre))
        self.masque = pg.Surface(self.patch.get_size())
        # Filtrer uniquement la limite des ombres, au lieu de réduire la
        # définition du faisceau entier. La pénombre reste alignée au monde.
        self.penombre = pg.Surface(tuple(round(n*0.30) for n in self.patch.get_size()))
        self.halos = [lueur(3.2,c) for c in ((115,74,40),(73,104,89),(120,77,43),(164,144,96))]
        self.masque_lampe = pg.Surface(self.halos[0].get_size())
        self.veilleuses = []
        self.grand = self.petit = None
        self.ambiances = []
        for couleur in ((102,101,120),(144,155,165),(39,49,58),(99,123,133)):
            image = pg.Surface((81,49))
            for y in range(49):
                for x in range(81):
                    d = min(1,((x-40)/40)**2*0.60+((y-24)/24)**2*0.40)
                    image.set_at((x,y),tuple(round(c*(1-0.30*d)) for c in couleur))
            self.ambiances.append(image)

    @lru_cache(maxsize=24)
    def orienter(self,angle,profil):
        source = self.faisceaux[profil]
        dx,dy,_ = DIRECTIONS[angle]
        portee = (source.get_width()-1)*0.5
        return pg.transform.rotozoom(source,-angle,1.0),(round(dx*portee),round(dy*portee))

    def installer(self, grille, lampes):
        self.veilleuses.clear()
        self.ajouter_lampes(grille,lampes)

    def ajouter_lampes(self, grille, lampes):
        for x,y,secteur in lampes:
            image = self.halos[secteur].copy()
            masque_vue(self.masque_lampe,grille,(x,y),3.2)
            image.blit(self.masque_lampe,(0,0),special_flags=pg.BLEND_RGB_MULT)
            self.veilleuses.append((x,y,image))

    def appliquer(self,surface,grille,joueur,camera,taille,angle,jardin=False,cache=False,foret=False,policiers=()):
        w,h = surface.get_size()
        miniature = (max(2,round(w*PIX/taille)),max(2,round(h*PIX/taille)))
        if self.grand is None or self.grand.get_size() != (w,h) or self.petit.get_size() != miniature:
            self.grand = pg.Surface((w,h)).convert()
            self.petit = pg.Surface(miniature).convert()
            self.fonds = [pg.transform.smoothscale(ambiance,miniature) for ambiance in self.ambiances]
        secteur = 2 if cache else 3 if foret else int(jardin)
        self.petit.blit(self.fonds[secteur],(0,0))

        def projeter(x,y):
            return (round((x*taille-camera[0])*miniature[0]/w),
                    round((y*taille-camera[1])*miniature[1]/h))

        if not cache:
            cadre = self.petit.get_rect()
            for x,y,image in self.veilleuses:
                rect = image.get_rect(center=projeter(x,y))
                if cadre.colliderect(rect):
                    self.petit.blit(image,rect,special_flags=pg.BLEND_RGB_ADD)
        if not cache:
            for (x,y),direction in policiers:
                # La source suit la main droite du policier, au bout de son bras.
                a = math.radians(direction)
                source = (x+.5+.48*math.cos(a)-.27*math.sin(a),
                          y+.5+.48*math.sin(a)+.27*math.cos(a))
                destination = projeter(*source)
                if self.petit.get_rect().colliderect(self.patch.get_rect(center=destination)):
                    self.ajouter_faisceau(grille,source,direction,destination,False,False,True,3)
        origine = joueur[0]+.5,joueur[1]+.5
        self.ajouter_faisceau(grille,origine,angle,projeter(*origine),jardin,cache,foret,secteur)
        pg.transform.smoothscale(self.petit,(w,h),self.grand)
        surface.blit(self.grand,(0,0),special_flags=pg.BLEND_RGB_MULT)

    def ajouter_faisceau(self,grille,origine,angle,destination,jardin,cache,foret,secteur):
        centre = self.patch.get_rect().center
        self.patch.fill((0,0,0))
        angle = round(angle)%360
        faisceau,(dx,dy) = self.orienter(angle,1 if cache else 2 if foret else 0)
        self.patch.blit(faisceau,faisceau.get_rect(center=(centre[0]+dx,centre[1]+dy)))
        proche = self.proches[secteur]
        self.patch.blit(proche,proche.get_rect(center=centre),special_flags=pg.BLEND_RGB_MAX)
        rayon_proche,rayon = portees(jardin,cache,foret)
        masque_vue(self.masque,grille,origine,rayon,angle,rayon_proche)
        pg.transform.smoothscale(self.masque,self.penombre.get_size(),self.penombre)
        pg.transform.smoothscale(self.penombre,self.masque.get_size(),self.masque)
        self.patch.blit(self.masque,(0,0),special_flags=pg.BLEND_RGB_MULT)
        self.petit.blit(self.patch,self.patch.get_rect(center=destination),special_flags=pg.BLEND_RGB_ADD)
