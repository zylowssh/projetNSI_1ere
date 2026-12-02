"""Le couloir jouable et la scène finale derrière la porte B-04."""
import math
import random
from functools import lru_cache

import pygame as pg

from game.ui import ecrans
from game.visuals.decor import FondEnBlocs, T, centrer, nuance


DUREE_LUMIERE = 580
ENTREE_HABITANT = 1100
MARCHE_HABITANT = 1530
APPARITION_TITRE = 3800
DUREE_TITRE = 3000

LARGEUR, HAUTEUR = 35, 65
AXE = 17
ENTREE = 21
FOND = (7, 8, 12)
SALLE = pg.Rect(9, 7, 17, 14)
COULOIR = pg.Rect(15, ENTREE + 1, 5, 41)
SORTIE_HABITANT = 6


def axe_ecran(position, camera, taille):
    return tuple(round((v+.5)*taille-c) for v,c in zip(position,camera))


def zone_ecran(zone, camera, taille):
    return pg.Rect(round(zone.x*taille-camera[0]),round(zone.y*taille-camera[1]),
                   zone.w*taille,zone.h*taille)


def dalle(surface, x, y, teinte, hasard):
    px,py = x*T,y*T
    teinte = nuance(teinte,hasard.randint(-3,3))
    surface.fill(teinte,(px,py,T,T))
    surface.fill(nuance(teinte,-7),(px,py+T-1,T,1))
    surface.fill(nuance(teinte,-6),(px+T-1,py,1,T))
    for _ in range(4):
        surface.fill(nuance(teinte,hasard.randint(-6,6)),
                     (px+hasard.randrange(26),py+hasard.randrange(30),hasard.randint(2,6),1))


def portes():
    largeur,hauteur = 3*T,T
    fermee = pg.Surface((largeur,hauteur),pg.SRCALPHA)
    ouverte = fermee.copy()
    for image in (fermee,ouverte):
        pg.draw.rect(image,(27,28,33),image.get_rect())
        pg.draw.rect(image,(45,44,48),(2,2,largeur-4,hauteur-5),2)
        pg.draw.line(image,(66,61,54),(6,hauteur-4),(largeur-7,hauteur-4))
        pg.draw.rect(image,(9,10,14),(7,4,largeur-14,hauteur-8))
    for x in (8,largeur//2+1):
        pg.draw.rect(fermee,(48,44,43),(x,5,largeur//2-9,hauteur-10))
        pg.draw.rect(fermee,(57,52,49),(x+3,8,largeur//2-15,hauteur-17),1)
        pg.draw.line(fermee,(34,33,35),(x+4,hauteur-8),(x+largeur//2-13,hauteur-8))
    for x in (largeur//2-7,largeur//2+4):
        pg.draw.rect(fermee,(123,100,68),(x,16,3,3))
    for x in (7,largeur-12):
        pg.draw.rect(ouverte,(68,61,54),(x,4,5,hauteur-8))
        pg.draw.line(ouverte,(102,80,63),(x,5),(x,hauteur-6))
    return fermee,ouverte


def fille_assise():
    image = pg.Surface((45,52),pg.SRCALPHA)
    pg.draw.ellipse(image,(31,24,24,135),(4,9,37,39))
    for x in (8,32):
        pg.draw.rect(image,(54,39,30),(x,15,5,27))
        pg.draw.line(image,(115,83,57),(x,16),(x,39),1)
    pg.draw.rect(image,(104,73,48),(7,12,31,27),border_radius=3)
    pg.draw.rect(image,(139,105,68),(9,12,27,5),border_radius=2)
    pg.draw.polygon(image,(100,49,53),((12,23),(15,19),(29,19),(33,23),(30,35),(15,35)))
    pg.draw.line(image,(151,77,74),(14,23),(16,32),5)
    pg.draw.line(image,(144,68,67),(30,23),(28,32),5)
    for x in (16,24):
        pg.draw.rect(image,(63,64,70),(x,32,5,8),border_radius=1)
        pg.draw.rect(image,(35,32,37),(x-1,39,7,4),border_radius=2)
        pg.draw.rect(image,(179,128,108),(x,30,5,4),border_radius=1)
    pg.draw.ellipse(image,(48,31,30),(12,14,21,16))
    pg.draw.ellipse(image,(194,143,116),(15,18,15,12))
    pg.draw.ellipse(image,(83,53,39),(13,12,19,14))
    pg.draw.arc(image,(126,86,55),(16,14,13,9),.25,2.95,2)
    pg.draw.line(image,(104,65,41),(15,20),(13,27),3)
    pg.draw.line(image,(94,57,39),(29,19),(31,27),3)
    # Ruban dans la tresse et lapin serré contre les genoux.
    pg.draw.polygon(image,(194,128,117),((29,22),(34,21),(32,25),(35,28),(29,26)))
    pg.draw.ellipse(image,(212,189,147),(18,28,8,7))
    for x in (19,23):
        pg.draw.line(image,(231,209,164),(x,30),(x-1,26),2)
    image.set_at((23,31),(65,50,53))
    return image


def nappe_lumiere(dimensions,couleur):
    source = pg.Surface((81,81))
    for y in range(81):
        for x in range(81):
            force = max(0,1-((x-40)/40)**2-((y-40)/40)**2)**1.85
            source.set_at((x,y),tuple(round(c*force) for c in couleur))
    return pg.transform.smoothscale(source,dimensions)


def paravent(surface,x,y):
    # Trois panneaux plissés articulés, vus en plongée.
    for index,(dx,dy) in enumerate(((0,0),(4,29),(0,58))):
        a = (x+dx,y+dy)
        b = (x+(4 if index!=1 else 0),y+dy+29)
        pg.draw.line(surface,(24,37,43),(a[0]+7,a[1]+4),(b[0]+7,b[1]+4),11)
        pg.draw.line(surface,(87,106,108),a,b,3)
        pg.draw.line(surface,(70,93,91),(a[0]-4,a[1]+3),(b[0]-4,b[1]-2),10)
        for i in range(3,27,4):
            ax = a[0]+round((b[0]-a[0])*i/29)
            pg.draw.line(surface,(108,126,113),(ax-8,a[1]+i),(ax,a[1]+i+1))
    for py in (y,y+87):
        pg.draw.line(surface,(119,129,117),(x-11,py),(x+8,py),2)
        for px in (x-10,x+8):
            pg.draw.circle(surface,(38,45,48),(px,py+1),2)


class FinB04:
    depart = (AXE,60)
    centre_salle = (AXE,13.5)
    seuil = (AXE,ENTREE+1)

    def __init__(self,atlas=None):
        self.grille = [["#"]*LARGEUR for _ in range(HAUTEUR)]
        for zone in (COULOIR,SALLE):
            for y in range(zone.top,zone.bottom):
                self.grille[y][zone.left:zone.right] = ["."]*zone.w
        self.porte_ouverte = False
        self.decor = FondEnBlocs(self.grille)
        self.fille = fille_assise()
        self.portes = portes()
        self.fabriquer_decor(atlas)

    def pres_de_la_porte(self, position):
        return not self.porte_ouverte and math.dist(position,self.seuil)<=1.8

    def ouvrir(self, position):
        if self.pres_de_la_porte(position):
            self.porte_ouverte = True
            self.grille[ENTREE][AXE-1:AXE+2] = ["."]*3

    def dans_la_salle(self, position):
        return position[1] <= SALLE.bottom-1.25

    def fabriquer_decor(self,atlas):
        surface = self.decor.base
        surface.fill(FOND)
        hasard = random.Random(404)
        for y in range(COULOIR.top,COULOIR.bottom):
            lumiere = max(0,10-2*min(abs(y-v) for v in (23,32,45,57)))
            for x in range(COULOIR.left,COULOIR.right):
                dalle(surface,x,y,nuance((16,19,24),lumiere-abs(AXE-x)*2),hasard)
        for x in (COULOIR.left-1,COULOIR.right):
            surface.fill((18,21,26),(x*T,COULOIR.top*T,T,COULOIR.h*T))
            px = COULOIR.left*T-2 if x<AXE else COULOIR.right*T
            pg.draw.line(surface,(33,35,40),(px,COULOIR.top*T),(px,COULOIR.bottom*T),2)
            for y in (23,32,45,57):
                py = y*T+T//2
                pg.draw.line(surface,(49,50,52),(px,py-5),(px,py+5),3)
                pg.draw.line(surface,(77,76,65),(px,py-3),(px,py+3))
                for i in range(4):
                    surface.fill((25+i,29+i,35+i),(x*T+6,py-13+i*3,18,1))
            for dx in (7,13):
                tube = x*T+dx
                pg.draw.line(surface,(39,41,43),(tube,COULOIR.top*T),(tube,COULOIR.bottom*T),3)
                for y in range(COULOIR.top+2,COULOIR.bottom,4):
                    pg.draw.rect(surface,(62,60,55),(tube-2,y*T,5,3))
        veilleuse = nappe_lumiere((140,180),(14,24,27))
        for y in (23,32,45,57):
            px,py = (COULOIR.left if y%2 else COULOIR.right)*T,y*T+T//2
            zone = pg.Rect(COULOIR.left*T,COULOIR.top*T,COULOIR.w*T,COULOIR.h*T)
            surface.set_clip(zone)
            surface.blit(veilleuse,veilleuse.get_rect(center=(px,py)),special_flags=pg.BLEND_RGB_ADD)
            for i in range(3):
                pg.draw.line(surface,(29,36,39),(px-20,py+i*7),(px+24,py+i*7+6),2)
            surface.set_clip(None)
        for y in range(SALLE.top,SALLE.bottom):
            for x in range(SALLE.left,SALLE.right):
                dalle(surface,x,y,(46,55,59) if (x+y)%2 else (48,56,60),hasard)
        for x in (SALLE.left-1,SALLE.right):
            surface.fill((31,28,28),(x*T,(SALLE.top-1)*T,T,(SALLE.h+2)*T))
            for y in (SALLE.top+2,SALLE.bottom-3):
                grille = pg.Rect(x*T+6,y*T,20,34)
                pg.draw.rect(surface,(56,47,42),grille,border_radius=2)
                for i in range(5,30,5):
                    pg.draw.line(surface,(24,22,24),(grille.left+3,grille.y+i),(grille.right-4,grille.y+i),2)
        for y in (SALLE.top-1,SALLE.bottom):
            surface.fill((44,37,34),(SALLE.left*T,y*T,SALLE.w*T,T))
            pg.draw.line(surface,(65,52,43),(SALLE.left*T,y*T+T-3),(SALLE.right*T,y*T+T-3),2)
        for x in (SALLE.left+1,SALLE.right-2):
            for y in (SALLE.top+1,SALLE.bottom-2):
                px,py = x*T,y*T
                pg.draw.line(surface,(81,64,46),(px,py),(px+13,py+6),2)
                pg.draw.line(surface,(66,55,45),(px+13,py+6),(px+18,py+5))
        sol = zone_ecran(SALLE,(0,0),T)
        surface.set_clip(sol)
        cx,cy = axe_ecran(self.centre_salle,(0,0),T)
        rectangle = sol.inflate(-25,-26)
        pg.draw.rect(surface,(71,76,71),rectangle,2)
        pg.draw.rect(surface,(36,45,50),rectangle.inflate(-6,-6),1)
        if atlas is not None:
            for nom,x,y,longueur,angle in (("lit",22.9,10.6,83,90),("chariot",21.9,13.2,45,0),
                                          ("casiers",11.2,7.7,66,0),("chariot",11.4,15.2,46,90)):
                meuble = atlas.sprite(nom,longueur,angle).copy()
                meuble.fill((151,168,173),special_flags=pg.BLEND_RGB_MULT)
                centrer(surface,meuble,axe_ecran((x,y),(0,0),T))
        paravent(surface,22*T,9*T)
        # Le scialytique est suspendu à un bras articulé fixé au mur.
        bras = [(sol.left+1,cy-66),(cx-139,cy-104),(cx-77,cy-67)]
        pg.draw.lines(surface,(35,42,45),False,[(x+7,y+6) for x,y in bras],8)
        pg.draw.lines(surface,(126,143,135),False,bras,5)
        for point in bras:
            pg.draw.circle(surface,(70,83,83),point,6)
            pg.draw.circle(surface,(155,165,144),point,3)
        lx,ly = bras[-1]
        pg.draw.ellipse(surface,(65,82,82),(lx-20,ly-14,41,30))
        pg.draw.ellipse(surface,(155,169,149),(lx-17,ly-12,35,24),2)
        for a,b in ((-9,-3),(1,-7),(10,-1),(4,6),(-6,5)):
            pg.draw.ellipse(surface,(219,206,158),(lx+a-3,ly+b-2,7,5))
        halo = nappe_lumiere((350,281),(106,88,48))
        surface.blit(halo,halo.get_rect(center=(cx-5,cy-5)),special_flags=pg.BLEND_RGB_ADD)
        # La direction de l'ombre situe la chaise sous la lampe.
        pg.draw.polygon(surface,(79,78,66),((cx-12,cy-4),(cx+13,cy-3),
                                            (cx+32,cy+29),(cx+22,cy+34),(cx+3,cy+24)))
        for i in range(4):
            x,y = cx-27+i*8,cy+35+int(5*math.sin(i))
            pg.draw.line(surface,(130,121,92),(x,y),(x+3,y-2))
        surface.set_clip(None)

    def contrejour(self,surface,camera,taille,age):
        if age<ENTREE_HABITANT:
            return
        x,y = axe_ecran((AXE,SALLE.top-.48),camera,taille)
        ouverture = min(1,(age-ENTREE_HABITANT)/500)
        # Lumière froide venue du couloir opposé, ouverte par Brendan.
        image = rai_de_porte(taille)
        image.set_alpha(round(210*ouverture))
        surface.blit(image,(x-image.get_width()//2,y))
        posture = self.posture_habitant(age,self.seuil)
        px,py = axe_ecran(posture[0],camera,taille)
        ombre = ombre_etiree(taille)
        ombre.set_alpha(round(160*ouverture))
        surface.blit(ombre,(px-ombre.get_width()//2,py))

    def dessiner(self, surface, camera, taille, age):
        self.decor.dessiner(surface,camera,taille)
        interieur = zone_ecran(SALLE,camera,taille).clip(surface.get_rect())
        if age is None:
            surface.fill((0,0,0),interieur)
        else:
            self.contrejour(surface,camera,taille,age)
            image = agrandir(self.fille,taille)
            centrer(surface,image,axe_ecran(self.centre_salle,camera,taille))
            cx,cy = axe_ecran(self.centre_salle,camera,taille)
            for i in range(16):
                phase = (age*.00017+i*.618)%1
                x = cx+round(taille*(2.45*math.sin(i*15.3)+.21*math.cos(phase*math.tau+i)))
                y = cy+round(taille*(-2.3+4.3*phase))
                v = round(26*math.sin(phase*math.pi))
                pg.draw.circle(surface,(127+v,119+v,92+v),(x,y),max(1,taille//46))
            self.dessiner_porte(surface,camera,taille,SORTIE_HABITANT,age>=ENTREE_HABITANT)
            if interieur.w and interieur.h and age<DUREE_LUMIERE:
                ecrans.assombrir(surface.subsurface(interieur),255*(1-age/DUREE_LUMIERE))
        self.dessiner_porte(surface,camera,taille,ENTREE,self.porte_ouverte)

    def dessiner_porte(self, surface, camera, taille, y, ouverte):
        image = agrandir(self.portes[ouverte],taille)
        centrer(surface,image,axe_ecran((AXE,y),camera,taille))

    def posture_habitant(self, age, joueur):
        if age is None or age<ENTREE_HABITANT:
            return None
        marche = min(1,(age-ENTREE_HABITANT)/MARCHE_HABITANT)
        pos = AXE,SORTIE_HABITANT+0.4+3.1*marche
        angle = math.degrees(math.atan2(joueur[1]-pos[1],joueur[0]-pos[0]))
        return pos,angle,3.1*marche if marche<1 else 0


@lru_cache(maxsize=12)
def rai_de_porte(taille):
    source = pg.Surface((81,81),pg.SRCALPHA)
    for y in range(81):
        profondeur = y/80
        largeur = 9+30*profondeur
        for x in range(81):
            bord = min(1,max(0,(largeur-abs(x-40))/3))
            source.set_at((x,y),(144,189,197,round(138*(1-profondeur)**1.7*bord)))
    return pg.transform.smoothscale(source,(8*taille,6*taille))


@lru_cache(maxsize=12)
def ombre_etiree(taille):
    ombre = pg.Surface((taille,2*taille),pg.SRCALPHA)
    pg.draw.ellipse(ombre,(23,32,38,148),(taille*.18,0,taille*.64,taille*1.7))
    pg.draw.ellipse(ombre,(23,32,38,132),(taille*.33,taille*1.45,taille*.35,taille*.46))
    return ombre


@lru_cache(maxsize=12)
def agrandir(image, taille):
    return pg.transform.scale(image,tuple(round(n*taille/T) for n in image.get_size()))


@lru_cache(maxsize=12)
def titre_suite(libelle, taille, limite):
    font = ecrans.police("assets/fonts/HelpMe.ttf",taille)
    if font.size(libelle)[0]>limite:
        font = ecrans.police("assets/fonts/HelpMe.ttf",max(12,taille*limite//font.size(libelle)[0]))
    return font.render(libelle,True,(237,224,201))
