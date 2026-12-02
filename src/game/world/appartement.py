"""L'appartement de l'épilogue, ouvert sur la ville au couchant."""
import math
import random

import pygame as pg

from game.ui import ecrans
from game.visuals.decor import FondEnBlocs, T, centrer, nuance, poser_meuble


DELAI_REPLIQUE_JOURNAL = 7150
DUREE_JOURNAL = DELAI_REPLIQUE_JOURNAL+9850
TITRE_JOURNAL = "Une jeune fille retrouvée morte dans l’ancien hôpital"
ARTICLE = (
    "La police a retrouvé le corps d’une jeune fille dans une chambre de l’ancien hôpital, fermé depuis cinq ans.",
    "Son identité n’a pas encore été rendue publique. Une enquête est en cours.",
)
REFLEXION = "Cet hôpital, cette fille… mais quel est le lien avec moi…"

PIECES = {
    "chambre": ((2,2,10,7),(139,97,80),False),
    "entree": ((2,10,10,2),(130,90,75),False),
    "vestibule": ((8,12,4,6),(116,81,73),False),
    "bain": ((2,13,5,5),(136,125,127),True),
    "salon": ((13,2,15,11),(147,98,72),False),
    "cuisine": ((13,13,15,5),(147,111,92),True),
}
PASSAGES = ((6,9),(7,9),(4,12),(12,10),(12,11),(12,15),(12,16))
MOBILIER = {
    "lit":(2,3,3,3), "penderie":(10,2,2,2), "commode":(2,7,2,1),
    "bibliotheque":(26,10,2,2), "canape":(17,4,4,2), "fauteuil":(24,7,2,2),
    "table_basse":(19,7,3,2), "television":(25,3,3,1), "plante":(14,3,1,1),
    "plante_fenetre":(27,2,1,1), "table":(16,14,3,2), "comptoir":(20,16,8,2),
    "baignoire":(2,14,2,3), "lavabo":(5,13,1,1), "toilettes":(5,16,1,1),
    "meuble_entree":(9,15,2,1),
}


def rect_pixels(case):
    return pg.Rect(*(v*T for v in case))


class Appartement:
    acteur = "joueur_appartement"
    invitation = "Lire le journal"
    duree_document = DUREE_JOURNAL

    def __init__(self):
        self.origine = (22,14)
        ox,oy = self.origine
        self.grille = [["#"]*76 for _ in range(44)]
        for zone,_,_ in PIECES.values():
            x,y,w,h = zone
            for ligne in self.grille[oy+y:oy+y+h]:
                ligne[ox+x:ox+x+w] = [" "]*w
        for x,y in PASSAGES:
            self.grille[oy+y][ox+x] = " "
        for x,y,w,h in MOBILIER.values():
            for ligne in self.grille[oy+y:oy+y+h]:
                ligne[ox+x:ox+x+w] = ["#"]*w
        self.depart = (ox+7,oy+5)
        self.document = (ox+20.15,oy+7.65)
        table = pg.Rect(*MOBILIER["table_basse"])
        self.approches = tuple((ox+x,oy+y)
                               for y in range(table.top-1,table.bottom+1)
                               for x in range(table.left-1,table.right+1)
                               if self.grille[oy+y][ox+x]==" " and not table.collidepoint(x,y))
        self.decor = FondEnBlocs(self.grille)
        self.dessiner_ville()
        self.dessiner_interieur()

        self.icone = pg.Surface((30,24),pg.SRCALPHA)
        pg.draw.polygon(self.icone,(64,43,55),((1,6),(25,1),(29,19),(7,24)))
        pg.draw.polygon(self.icone,(223,205,174),((2,4),(24,0),(28,18),(6,22)))
        pg.draw.line(self.icone,(79,62,63),(6,7),(22,4),2)
        pg.draw.rect(self.icone,(151,123,106),(8,10,7,7))
        for i in range(3):
            pg.draw.line(self.icone,(125,103,91),(17,10+i*3),(24,9+i*3))

    def proche(self,position):
        return any(math.dist(position,p)<=0.80 for p in self.approches)

    def dessiner_ville(self):
        base = self.decor.base
        w,h = base.get_size()
        ox,oy = self.origine
        hasard = random.Random(1058)
        horizon = oy*T
        for y in range(h):
            chaud = math.exp(-((y-(horizon-55))/(T*3.7))**2)
            rouge = math.exp(-((y-(horizon-20))/(T*6.6))**2)
            base.fill((round(56+155*chaud+39*rouge),round(38+91*chaud+12*rouge),
                       round(66+22*chaud+10*rouge)),(0,y,w,1))
        soleil = ((ox+7)*T,round((oy-2.0)*T))
        halo = pg.Surface((252,252),pg.SRCALPHA)
        for rayon in range(124,44,-3):
            pg.draw.circle(halo,(255,169,81,round(8+85*(1-(rayon-44)/80)**2)),(126,126),rayon)
        centrer(base,halo,soleil)
        pg.draw.circle(base,(255,205,128),soleil,43)
        pg.draw.circle(base,(255,227,159),(soleil[0]-2,soleil[1]-6),33)
        for y in (-20,-8,10,17):
            pg.draw.line(base,(214,113,91),(soleil[0]-55,y+soleil[1]),(soleil[0]+62,y+soleil[1]),2)

        for plan,(fond,fenetres) in enumerate((((119,64,86),(236,140,95)),
                                              ((95,54,76),(224,132,88)),
                                              ((66,44,65),(234,155,93)))):
            ligne = horizon+(plan-1)*18
            x = hasard.randint(-45,-8)
            while x < w:
                largeur = hasard.randint(23,62)
                hauteur = hasard.randint(20,47+12*plan)
                y = ligne-hauteur
                base.fill(fond,(x,y,largeur+4,hauteur))
                if hasard.random()<.4:
                    base.fill(fond,(x+largeur//3,y-5,largeur//3,6))
                    if hasard.random()<.5:
                        pg.draw.line(base,fond,(x+largeur//2,y-5),(x+largeur//2,y-15))
                for py in range(y+9,ligne-5,8):
                    for px in range(x+6,x+largeur-4,9):
                        if hasard.random()<.38:
                            base.fill(nuance(fenetres,hasard.randint(-22,14)),(px,py,3,3))
                x += largeur+hasard.randint(4,12)

        sol = pg.Rect(0,horizon+18,w,h-horizon-18)
        base.fill((73,50,66),sol)
        for x in (6,18,52,64):
            rue = pg.Rect(x*T,horizon+18,3*T,h-horizon-18)
            pg.draw.rect(base,(91,64,72),rue)
            pg.draw.line(base,(122,82,85),rue.topleft,rue.bottomleft,2)
            for y in range(rue.y+6,h,24):
                base.fill((151,103,93),(rue.centerx-1,y,2,9))
        for y in (oy+19,oy+31):
            rect = pg.Rect(0,y*T,w,3*T)
            base.fill((89,62,73),rect)
            base.fill((143,86,84),(rect.x,rect.y,w,3))
            for x in range(-8,w,28):
                base.fill((146,104,94),(x,rect.centery,13,2))
        immeubles = ((1,oy+3,5,9),(10,oy+1,7,7),(10,oy+10,6,8),
                     (53,oy+2,7,7),(53,oy+11,9,6),(67,oy+4,6,14),
                     (20,oy+24,9,6),(33,oy+25,9,5),(46,oy+24,6,6))
        for immeuble in immeubles:
            toiture = rect_pixels(immeuble)
            pg.draw.rect(base,(51,34,52),toiture.move(4,6))
            c = hasard.choice(((121,73,78),(104,70,80),(110,76,82)))
            pg.draw.rect(base,c,toiture)
            pg.draw.rect(base,nuance(c,-18),toiture.inflate(-10,-10),3)
            pg.draw.line(base,nuance(c,33),toiture.topleft,toiture.topright,3)
            for py in range(toiture.top+21,toiture.bottom-15,17):
                pg.draw.line(base,nuance(c,-8),(toiture.left+6,py),(toiture.right-6,py))
            for _ in range(3):
                a,b = hasard.randrange(toiture.left+18,toiture.right-22),hasard.randrange(toiture.top+16,toiture.bottom-13)
                pg.draw.rect(base,(84,61,73),(a,b,17,12))
                pg.draw.rect(base,(158,108,99),(a+2,b,13,3))
        for x,y in ((8,oy+8),(19,oy+12),(52,oy+6),(56,oy+20),(31,oy+20),(43,oy+21)):
            largeur,hauteur = (17,34) if x in (8,19,52) else (34,17)
            teinte = hasard.choice(((192,122,97),(108,110,132),(144,91,107)))
            pg.draw.rect(base,(53,38,54),(x*T+3,y*T+5,largeur,hauteur),border_radius=4)
            pg.draw.rect(base,teinte,(x*T,y*T,largeur,hauteur),border_radius=4)
            pg.draw.rect(base,(63,53,69),(x*T+4,y*T+4,largeur-8,hauteur-8),border_radius=3)
            base.fill((222,167,115),(x*T+3,y*T+2,4,2))

    def dessiner_interieur(self):
        ox,oy = self.origine
        sol = self.decor.base.subsurface(rect_pixels((ox,oy,30,20)))
        hasard = random.Random(93)
        cadre = rect_pixels((1,1,28,18))
        pg.draw.rect(sol,(52,33,45),cadre.move(5,8))
        pg.draw.rect(sol,(80,54,65),cadre)
        for y in range(cadre.top+3,cadre.bottom,8):
            pg.draw.line(sol,(91,62,69),(cadre.left+1,y),(cadre.right-2,y))
        pg.draw.rect(sol,(174,103,76),cadre,3)
        for zone,teinte,carrelage in PIECES.values():
            self.dessiner_sol(sol,rect_pixels(zone),teinte,carrelage,hasard)
        for x,y in PASSAGES:
            porte = rect_pixels((x,y,1,1))
            pg.draw.rect(sol,(132,93,76),porte)
            pg.draw.line(sol,(179,129,96),porte.midleft,porte.midright,2)
        for x,l in ((3,6),(16,10)):
            vitre = rect_pixels((x,1,l,1)).inflate(-7,-10)
            pg.draw.rect(sol,(86,50,64),vitre.move(1,4),border_radius=2)
            pg.draw.rect(sol,(249,160,92),vitre,border_radius=2)
            pg.draw.line(sol,(255,212,135),(vitre.left+2,vitre.top+3),(vitre.right-3,vitre.top+3),2)
            for px in range(vitre.left+7,vitre.right-3,32):
                pg.draw.line(sol,(137,83,70),(px,vitre.top),(px,vitre.bottom),2)
        entree = rect_pixels((9,18,3,1)).inflate(-7,-10)
        pg.draw.rect(sol,(119,74,64),entree,border_radius=2)
        pg.draw.rect(sol,(185,124,94),entree,2,border_radius=2)
        pg.draw.circle(sol,(229,178,106),(entree.right-10,entree.centery),3)
        for zone,teinte in (((16,5,8,5),(134,74,86)),((5,3,4,4),(133,78,93)),
                            ((8,16,3,2),(109,68,82))):
            tapis = rect_pixels(zone).inflate(-8,-9)
            pg.draw.rect(sol,nuance(teinte,-27),tapis.move(1,3),border_radius=5)
            pg.draw.rect(sol,teinte,tapis,border_radius=5)
            pg.draw.rect(sol,nuance(teinte,28),tapis.inflate(-12,-12),2,border_radius=3)
            for x in range(tapis.left+6,tapis.right-4,8):
                pg.draw.line(sol,nuance(teinte,14),(x,tapis.bottom-7),(x,tapis.bottom-3))
        self.dessiner_meubles(sol,hasard)
        self.soleil_interieur(sol)

    def dessiner_sol(self,surface,rect,teinte,carrelage,r):
        surface.fill(teinte,rect)
        pas_x,pas_y = (16,16) if carrelage else (58,9)
        ancien_clip = surface.get_clip()
        surface.set_clip(rect)
        for rang,y in enumerate(range(rect.top,rect.bottom,pas_y)):
            for x in range(rect.left-(rang%2)*(pas_x//2),rect.right,pas_x):
                couleur = nuance(teinte,r.randint(-10,12))
                surface.fill(couleur,(x,y,pas_x-1,pas_y-1))
                surface.fill(nuance(couleur,9),(x,y,max(1,pas_x-3),1))
                gx,gy = x+r.randint(2,pas_x-4),y+r.randint(2,pas_y-3)
                surface.fill(nuance(couleur,-10),(gx,gy,2 if carrelage else 8,1))
        surface.set_clip(ancien_clip)

    def dessiner_meubles(self,sol,r):
        zones = {nom:rect_pixels(zone).inflate(-5,-5) for nom,zone in MOBILIER.items()}
        lit = poser_meuble(sol,zones["lit"],(117,76,78),5)
        pg.draw.rect(sol,(209,171,144),(lit.x+3,lit.y+4,lit.w-6,24),border_radius=3)
        for x in (lit.left+7,lit.centerx+4):
            pg.draw.rect(sol,(231,198,166),(x,lit.y+7,lit.w//2-12,16),border_radius=4)
        couverture = pg.Rect(lit.x+2,lit.y+30,lit.w-4,lit.h-33)
        pg.draw.rect(sol,(144,86,109),couverture,border_radius=4)
        for y in range(couverture.top+8,couverture.bottom-2,10):
            pg.draw.line(sol,(172,106,120),(couverture.left+3,y),(couverture.right-4,y))
        for nom in ("penderie","commode","bibliotheque","meuble_entree"):
            meuble = poser_meuble(sol,zones[nom],(133,89,71))
            if nom=="bibliotheque":
                for y in range(meuble.top+3,meuble.bottom-8,14):
                    sol.fill((72,48,56),(meuble.left+3,y,meuble.w-6,12))
                    for x in range(meuble.left+7,meuble.right-7,5):
                        h = r.randint(4,9)
                        sol.fill(r.choice(((176,133,93),(139,94,116),(190,133,111))),(x,y+10-h,3,h))
            elif nom=="penderie":
                for x in (meuble.left+4,meuble.centerx+1):
                    pg.draw.rect(sol,(169,118,86),(x,meuble.y+4,meuble.w//2-5,meuble.h-8),2)
                    pg.draw.circle(sol,(217,162,102),(x+meuble.w//2-10,meuble.centery),2)
            else:
                pg.draw.rect(sol,(182,123,92),meuble.inflate(-6,-7),1,border_radius=2)
                pg.draw.line(sol,(225,172,104),(meuble.centerx-5,meuble.centery),(meuble.centerx+4,meuble.centery),2)

        for nom in ("canape","fauteuil"):
            assise = poser_meuble(sol,zones[nom],(116,104,119),8)
            pg.draw.rect(sol,(92,76,103),(assise.x,assise.y,assise.w,assise.h//3),border_radius=4)
            coussins = 3 if nom=="canape" else 1
            largeur = (assise.w-12)//coussins
            for i in range(coussins):
                rect = pg.Rect(assise.x+6+i*largeur,assise.y+assise.h//3,largeur-2,assise.h//2)
                pg.draw.rect(sol,(140,120,135),rect,border_radius=4)
                pg.draw.rect(sol,(164,137,144),rect.inflate(-5,-5),1,border_radius=3)
            pg.draw.rect(sol,(180,119,102),(assise.left+7,assise.y+8,13,17),border_radius=3)

        for nom in ("table_basse","table"):
            table = poser_meuble(sol,zones[nom],(167,111,79),7)
            for y in range(table.top+6,table.bottom-3,7):
                pg.draw.line(sol,(148,94,73),(table.left+3,y),(table.right-4,y))
            if nom=="table":
                for x in (table.left+16,table.right-17):
                    pg.draw.circle(sol,(204,188,162),(x,table.centery),8)
                    pg.draw.circle(sol,(162,128,115),(x,table.centery),5,1)
            else:
                pg.draw.circle(sol,(103,71,71),(table.right-13,table.y+13),6)
                pg.draw.circle(sol,(214,177,120),(table.right-15,table.y+12),5)
        tele = poser_meuble(sol,zones["television"],(112,78,72))
        pg.draw.rect(sol,(48,43,60),tele.inflate(-14,-7),border_radius=2)
        pg.draw.line(sol,(178,117,112),(tele.left+13,tele.top+6),(tele.right-14,tele.top+6),2)

        cuisine = poser_meuble(sol,zones["comptoir"],(177,143,122))
        for x in range(cuisine.left+3,cuisine.right-4,30):
            pg.draw.rect(sol,(108,81,82),(x,cuisine.bottom-12,28,9),border_radius=1)
            sol.fill((204,168,135),(x+7,cuisine.bottom-10,12,2))
        evier = pg.Rect(cuisine.x+35,cuisine.y+7,51,32)
        pg.draw.rect(sol,(100,110,118),evier,border_radius=5)
        pg.draw.rect(sol,(163,158,148),evier.inflate(-7,-8),2,border_radius=4)
        pg.draw.arc(sol,(227,198,166),(evier.centerx-4,evier.y-4,10,15),0,math.pi,3)
        plaque = pg.Rect(cuisine.right-78,cuisine.y+6,46,32)
        pg.draw.rect(sol,(64,56,66),plaque,border_radius=3)
        for dx,dy in ((-11,-7),(-11,7),(11,-7),(11,7)):
            pg.draw.circle(sol,(142,116,112),(plaque.centerx+dx,plaque.centery+dy),5,1)
        cuisine_rangement = pg.Rect(cuisine.left+6,cuisine.y+6,19,33)
        pg.draw.rect(sol,(222,190,164),cuisine_rangement,border_radius=2)
        pg.draw.line(sol,(119,92,88),cuisine_rangement.midleft,cuisine_rangement.midright,2)
        for nom in ("baignoire","lavabo","toilettes"):
            meuble = poser_meuble(sol,zones[nom],(190,170,165),6)
            pg.draw.rect(sol,(125,134,145),meuble.inflate(-8,-11),border_radius=5)
            pg.draw.rect(sol,(181,179,177),meuble.inflate(-12,-16),1,border_radius=4)
            pg.draw.circle(sol,(89,83,91),(meuble.centerx,meuble.top+6),2)
        for nom in ("plante","plante_fenetre"):
            cx,cy = zones[nom].center
            pg.draw.circle(sol,(98,59,62),(cx,cy+3),11)
            pg.draw.circle(sol,(177,113,77),(cx,cy),9)
            for i in range(12):
                a = i*math.tau/12
                pg.draw.ellipse(sol,r.choice(((102,116,78),(123,131,86),(146,143,91))),
                                (cx+8*math.cos(a)-4,cy+8*math.sin(a)-7,8,10))

    def soleil_interieur(self,sol):
        lumiere = pg.Surface(sol.get_size())
        for x,longueur,nom,profondeur in ((3,6,"chambre",7),(16,10,"salon",11)):
            zone = rect_pixels(PIECES[nom][0])
            lumiere.set_clip(zone)
            for i,teinte in enumerate(((25,8,3),(39,15,3),(58,24,6),(73,35,11))):
                a,b = (x+.17+i*.40)*T,(x+longueur-.12-i*.37)*T
                bas = (2+profondeur-i*.85)*T
                pg.draw.polygon(lumiere,teinte,((a,T*1.6),(b,T*1.6),(b+2.3*T,bas),(a+3.2*T,bas)))
            for i in range(1,longueur,2):
                px = (x+i)*T
                pg.draw.line(lumiere,(32,11,3),(px,T*1.6),(px+2.7*T,(2+profondeur)*T),4)
        sol.blit(lumiere,(0,0),special_flags=pg.BLEND_RGB_ADD)

    def afficher_document(self,surface,fond,age):
        fond.dessiner(surface)
        ui = ecrans.Cadre(surface,790,650)
        papier = ui.rect(25,9,740,493)
        pg.draw.rect(surface,(31,22,32),papier.move(5,8),border_radius=3)
        pg.draw.rect(surface,(229,211,177),papier,border_radius=3)
        pg.draw.rect(surface,(170,147,117),papier.inflate(-8,-8),1,border_radius=3)
        encre = (65,45,47)
        ui.texte("Le Courrier de la ville",395,35,48,encre,"midtop",serif=True,limite=680,hauteur=56)
        surface.fill((108,71,60),ui.rect(54,105,682,2))
        ui.texte("Faits divers",54,121,22,(142,84,68),serif=True,limite=682,hauteur=23)
        ui.paragraphes((TITRE_JOURNAL,),54,151,682,88,35,encre)
        surface.fill((157,111,92),ui.rect(54,244,682,1))
        photo = ui.rect(54,261,240,179)
        self.photo_hopital(surface,photo)
        ui.paragraphes(ARTICLE,321,257,410,204,24,encre)
        surface.fill((190,163,134),ui.rect(54,474,682,1))
        if age>=DELAI_REPLIQUE_JOURNAL:
            a = min(255,round((age-DELAI_REPLIQUE_JOURNAL)*255/1450))
            ui.paragraphes((REFLEXION,),45,533,700,81,26,(253,222,183),centre=True,opacite=a)

    @staticmethod
    def photo_hopital(surface,photo):
        pg.draw.rect(surface,(139,114,100),photo)
        ciel = photo.inflate(-6,-6)
        pg.draw.rect(surface,(166,145,130),ciel)
        batiment = pg.Rect(ciel.x+ciel.w//9,ciel.y+ciel.h//4,ciel.w*7//9,ciel.h*5//8)
        pg.draw.rect(surface,(90,82,78),batiment.move(1,3))
        pg.draw.rect(surface,(121,106,100),batiment)
        traverse = pg.Rect(batiment.left-3,batiment.top-3,batiment.w+6,max(2,batiment.h//11))
        pg.draw.rect(surface,(79,73,72),traverse)
        unite = max(3,batiment.w//9)
        for i in range(1,8,2):
            for j in (1,3):
                pg.draw.rect(surface,(75,70,72),(batiment.x+i*unite,batiment.y+j*batiment.h//6,unite,batiment.h//6))
        pg.draw.rect(surface,(68,59,63),(batiment.centerx-unite//2,batiment.bottom-batiment.h//4,unite,batiment.h//4))
        pg.draw.line(surface,(80,72,73),ciel.bottomleft,ciel.bottomright,2)
