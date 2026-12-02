"""La maison de retraite et le dernier dessin de l’épilogue."""
import math
import random
from functools import lru_cache

import pygame as pg

from game.visuals.decor import FondEnBlocs, T, centrer, nuance, poser_meuble
from game.systems.langues import t


DUREE_DESSIN = 5000
DUREE_FONDU = 950
FOND_CHAMBRES = ((128,113,100),(126,123,110),(128,112,114),
                 (129,122,103),(110,123,115),(135,118,103))
COUVERTURES = ((102,130,126),(146,115,103),(121,111,134),
               (123,132,100),(99,122,133),(122,144,133))


def pixels(rect):
    return pg.Rect(*(n*T for n in rect))


def sol_use(surface,zone,teinte,hasard,planches=False):
    for y in range(zone.top,zone.bottom):
        for x in range(zone.left,zone.right):
            rect = pixels((x,y,1,1))
            couleur = nuance(teinte,hasard.randint(-5,5))
            surface.fill(couleur,rect)
            pas = 8 if planches else T
            for j in range(0,T,pas):
                surface.fill(nuance(couleur,-22),(rect.x,rect.y+j,T,1))
                surface.fill(nuance(couleur,9),(rect.x,rect.y+j+1,T,1))
                px = rect.x+((x*11+j*5+y*17)%22+4 if planches else 0)
                surface.fill(nuance(couleur,-14),(px,rect.y+j,1,pas))
            for _ in range(7):
                px,py = rect.x+hasard.randrange(T-3),rect.y+hasard.randrange(T-1)
                surface.fill(nuance(couleur,hasard.choice((-12,-7,6,11))),(px,py,3,1))


def mur(surface,zone):
    rect = pixels(zone)
    pg.draw.rect(surface,(55,54,55),rect)
    if rect.w >= rect.h:
        surface.fill((168,149,124),(rect.x,rect.y,rect.w,7))
        surface.fill((110,102,93),(rect.x,rect.y+7,rect.w,17))
        surface.fill((71,68,67),(rect.x,rect.y+24,rect.w,4))
        surface.fill((174,144,102),(rect.x,rect.bottom-4,rect.w,2))
        for x in range(rect.x+T,rect.right,T):
            surface.fill((94,88,83),(x,rect.y+8,1,15))
    else:
        surface.fill((104,95,89),(rect.x+4,rect.y,rect.w-8,rect.h))
        surface.fill((162,152,131),(rect.x+2,rect.y,3,rect.h))
        surface.fill((160,137,109),(rect.right-5,rect.y,2,rect.h))
        for y in range(rect.y+T,rect.bottom,T):
            surface.fill((83,78,76),(rect.x+5,y,rect.w-8,1))


def vitrage(surface,zone,exterieur,vertical=False):
    w,h = zone.size
    img = pg.Surface((h,w) if vertical else (w,h))
    rect = img.get_rect()
    img.fill((60,62,63))
    pg.draw.rect(img,(175,169,147),rect.inflate(-2,-2),border_radius=2)
    verre = rect.inflate(-8,-7)
    img.fill((80,119,126) if exterieur else (97,115,108),verre)
    pg.draw.rect(img,(130,158,157) if exterieur else (147,160,141),
                 (verre.x,verre.y+1,verre.w,verre.h//2))
    for x in range(verre.x+8,verre.right-5,25):
        largeur = min(15,verre.right-x-3)
        pg.draw.polygon(img,(166,183,172),((x,verre.bottom-3),(x+3,verre.bottom-3),
                        (x+largeur,verre.y+2),(x+largeur-4,verre.y+2)))
    for x in range(verre.x+verre.w//3,verre.right-4,verre.w//3):
        img.fill((118,113,103),(x,verre.y-1,3,verre.h+2))
    pg.draw.line(img,(211,192,153),(3,rect.bottom-3),(rect.right-4,rect.bottom-3),2)
    surface.blit(pg.transform.rotate(img,90) if vertical else img,zone)


@lru_cache(maxsize=8)
def halo(taille,teinte):
    petite = pg.Surface((97,77),pg.SRCALPHA)
    for i in range(24,0,-1):
        a = i/24
        w,h = 96*a,76*a
        pg.draw.ellipse(petite,(*teinte,round(4+60*(1-a)**1.5)),(48-w/2,38-h/2,w,h))
    return pg.transform.smoothscale(petite,taille)


class Epilogue:
    acteur = "joueur_age"
    invitation = "Regarder le dessin"
    duree_document = DUREE_DESSIN

    def __init__(self,atlas):
        self.origine = (11,11)
        ox,oy = self.origine
        cloisons = (1,10,19,28,37,46,58)
        self.chambres = tuple(pg.Rect(a+1,2,b-a-1,10) for a,b in zip(cloisons,cloisons[1:]))
        self.couloir = pg.Rect(2,13,56,5)
        self.depart = (ox+4,oy+15)
        self.chambre = (ox+52,oy+12)
        self.document = (ox+55,oy+6)
        self.devant_dessin = (ox+55,oy+7)
        self.grille = [["#"]*84 for _ in range(44)]
        entree = pg.Rect(self.chambre[0]-ox-1,12,3,1)
        self.lits = tuple(pg.Rect(piece.right-3 if i in (1,3) else piece.x+1,3,2,4)
                          for i,piece in enumerate(self.chambres))
        self.bancs = tuple(pg.Rect(x,17,3,1) for x in (10,23,36,48))
        self.pots = (4,18,30,42,57)
        self.tables = tuple(pg.Rect(piece.x+1 if i in (1,3) else piece.right-3,6,2,1)
                            for i,piece in enumerate(self.chambres))
        for zone in (self.couloir,entree,self.chambres[-1]):
            for y in range(zone.top,zone.bottom):
                self.grille[oy+y][ox+zone.left:ox+zone.right] = [" "]*zone.w
        for zone in (*self.bancs,*(pg.Rect(x,17,1,1) for x in self.pots),
                     self.lits[-1],self.tables[-1],pg.Rect(56,3,2,1),pg.Rect(55,10,2,1)):
            for y in range(zone.top,zone.bottom):
                self.grille[oy+y][ox+zone.left:ox+zone.right] = ["#"]*zone.w
        self.decor = FondEnBlocs(self.grille)
        self.dessiner_jardin(atlas)
        self.dessiner_aile(entree)
        self.icone = atlas.images["note"]

    def decalage_camera(self,position):
        return -min(4.6,max(0,position[1]-self.origine[1]-9)*.82)

    def dessiner_jardin(self,atlas):
        base = self.decor.base
        w,h = self.decor.largeur,self.decor.hauteur
        ox,oy = self.origine
        hasard = random.Random(317)
        grain = pg.Surface((w*3,h*3))
        for y in range(grain.get_height()):
            for x in range(grain.get_width()):
                ecart = round(7*math.sin(x/15+y/10)+9*math.cos(y/12-x/18)+hasard.randrange(-4,5))
                grain.set_at((x,y),nuance((69,87,76),ecart))
        pg.transform.smoothscale(grain,base.get_size(),base)
        for _ in range(w*h*9):
            x,y = hasard.randrange(base.get_width()),hasard.randrange(base.get_height())
            teinte = nuance(base.get_at((x,y))[:3],hasard.choice((-11,-7,8,14)))
            pg.draw.line(base,teinte,(x,y),(x+hasard.choice((-2,1,3)),y-2))

        allee = [oy+22+1.1*math.sin((x-12)/8) for x in range(w)]
        points = [(round((x+.5)*T),round(y*T)) for x,y in enumerate(allee)]
        pg.draw.lines(base,(62,72,65),False,points,55)
        pg.draw.lines(base,(104,102,81),False,points,44)
        for x,y in points:
            for _ in range(120):
                dx,dy = hasard.randint(-16,16),hasard.randint(-20,20)
                base.fill(nuance((110,109,83),hasard.randint(-19,15)),(x+dx,y+dy,2,1))

        aile = pg.Rect(ox-1,oy-1,62,21)
        for y in range(h):
            for x in range(w):
                if aile.collidepoint(x,y) or abs(y-allee[x])<1.65:
                    continue
                chance = hasard.random()
                cx,cy = x*T+hasard.randint(12,20),y*T+hasard.randint(11,21)
                if chance<.088+.035*math.sin(x/4+y/3):
                    pg.draw.ellipse(base,(45,59,55),(cx-20,cy-4,44,28))
                    nom = hasard.choice(("arbre","fruitier","sapin0","sapin1"))
                    centrer(base,atlas.sprite(nom,hasard.randint(47,82),hasard.choice((0,90,180))),(cx,cy-6))
                elif chance<.18:
                    centrer(base,atlas.sprite("buisson",hasard.randint(19,36)),(cx,cy))
        for y in (oy-0.6,oy+19.6):
            for x in range(ox+3,ox+57,2):
                cx,cy = (x+.5)*T,y*T
                pg.draw.ellipse(base,(55,66,53),(cx-20,cy-9,41,20))
                centrer(base,atlas.sprite("buisson",36),(cx,cy))
                for _ in range(5):
                    dx,dy = hasard.randint(-12,12),hasard.randint(-8,8)
                    base.fill(hasard.choice(((143,120,133),(156,145,103))),(cx+dx,cy+dy,2,2))

    def dessiner_aile(self,entree):
        ox,oy = self.origine
        sol = self.decor.base.subsurface((ox*T,oy*T,60*T,20*T))
        hasard = random.Random(94)
        for largeur in (20,14,8):
            rect = pixels((1,1,58,18)).move(7,9).inflate(largeur,largeur)
            pg.draw.rect(sol,nuance((53,61,54),-largeur//8),rect,border_radius=3)
        sol_use(sol,self.couloir,(139,128,111),hasard)
        bande = pixels((2,15,56,1)).inflate(0,-13)
        sol.fill((112,88,85),bande)
        pg.draw.rect(sol,(159,127,103),bande.inflate(0,-5),1)

        for i,piece in enumerate(self.chambres):
            sol_use(sol,piece,FOND_CHAMBRES[i],hasard,planches=True)
            self.dessiner_chambre(sol,piece,i,hasard)
            centrer(sol,halo((240,176),(231,194,133)),pixels(piece).center)
            if i<5:
                piece_px = pixels(piece)
                ombre = pg.Surface(piece_px.size,pg.SRCALPHA)
                ombre.fill((42,36,49,32))
                sol.blit(ombre,piece_px)

        for x in (1,10,19,28,37,46,58):
            mur(sol,(x,2,1,10 if x not in (1,58) else 16))
        for y in (1,12,18):
            mur(sol,(1,y,58,1))
        for i,piece in enumerate(self.chambres):
            cx = piece.centerx*T+T//2
            vitrage(sol,pg.Rect(cx-2*T,1*T+5,4*T,22),True)
            if i != 5:
                vitrage(sol,pg.Rect(cx-2*T-8,12*T+6,2*T+5,19),False)
                porte = pg.Rect(cx-3,12*T+3,T+12,25)
                pg.draw.rect(sol,(66,53,53),porte,border_radius=2)
                pg.draw.rect(sol,(128,116,102),porte.inflate(-4,-4),border_radius=2)
                vitrage(sol,porte.inflate(-12,-10).move(-2,0),False)
                pg.draw.circle(sol,(220,176,113),(porte.right-5,porte.centery+3),2)
                repere = porte.centerx
            else:
                cadre = pixels(entree)
                pg.draw.rect(sol,(92,79,67),cadre)
                sol.fill((130,114,97),cadre.inflate(-8,0))
                sol.fill((175,146,104),(cadre.x+4,cadre.centery-1,cadre.w-8,3))
                for x in (cadre.x,cadre.right-5):
                    sol.fill((57,52,54),(x,cadre.y,5,cadre.h))
                vitrage(sol,pg.Rect((58*T+5),4*T,22,4*T),True,vertical=True)
                repere = cadre.centerx
            fond = (82,68,64) if i<5 else (124,100,75)
            plaque = pg.Rect(repere-12,12*T-7,25,12)
            pg.draw.rect(sol,fond,plaque,border_radius=2)
            txt = pg.font.Font(None,14).render(f"{i+1:02}",True,(245,221,171))
            centrer(sol,txt,plaque.center)
            bouton = pg.Rect(repere+29,12*T+17,8,8)
            pg.draw.rect(sol,(64,62,61),bouton,border_radius=2)
            pg.draw.circle(sol,(158,109,90) if i<5 else (170,189,134),bouton.center,2)
            centrer(sol,halo((228,134),(236,195,129)),(cx,14.45*T))

        for zone in self.bancs:
            assise = poser_meuble(sol,pixels(zone).inflate(-6,-6),(101,124,116),5)
            for x in range(assise.left+14,assise.right-4,23):
                pg.draw.line(sol,(171,155,127),(x,assise.top+1),(x,assise.bottom-1),2)
        for x in self.pots:
            cx,cy = round((x+.5)*T),17*T+15
            pg.draw.circle(sol,(82,62,55),(cx+2,cy+2),11)
            pg.draw.circle(sol,(139,103,81),(cx,cy),9)
            for i in range(9):
                a = i*math.tau/9
                pg.draw.ellipse(sol,hasard.choice(((91,112,85),(123,141,99),(151,153,106))),
                                (cx+8*math.cos(a)-4,cy+8*math.sin(a)-5,8,10))

    def dessiner_chambre(self,sol,piece,i,hasard):
        tapis = pixels((piece.centerx-1,8,3,3)).inflate(-9,-9)
        teinte = nuance(COUVERTURES[i],-16)
        pg.draw.rect(sol,teinte,tapis,border_radius=3)
        pg.draw.rect(sol,nuance(teinte,27),tapis.inflate(-7,-7),1,border_radius=3)
        pg.draw.rect(sol,nuance(teinte,-12),tapis.inflate(-13,-13),1,border_radius=2)
        lit = poser_meuble(sol,pixels(self.lits[i]).inflate(-5,-4),(139,123,107),5)
        pg.draw.rect(sol,(217,204,172),(lit.x+2,lit.y+5,lit.w-4,lit.h-9),border_radius=4)
        oreiller = pg.Rect(lit.x+5,lit.y+8,lit.w-10,21)
        pg.draw.rect(sol,(238,224,196),oreiller,border_radius=6)
        pg.draw.line(sol,(183,172,151),oreiller.bottomleft,oreiller.bottomright)
        couverture = pg.Rect(lit.x+1,lit.y+41,lit.w-2,lit.h-43)
        pg.draw.rect(sol,COUVERTURES[i],couverture,border_radius=4)
        for y in range(couverture.y+5,couverture.bottom-4,6):
            pg.draw.line(sol,nuance(COUVERTURES[i],12),(couverture.x+3,y),(couverture.right-4,y))
        table = poser_meuble(sol,pixels(self.tables[i]).inflate(-3,-3),(151,110,81))
        pg.draw.rect(sol,(183,145,103),table.inflate(-5,-5),1)
        cx,cy = table.right-12,table.centery
        pg.draw.circle(sol,(86,68,61),(cx+2,cy+2),8)
        pg.draw.circle(sol,(187,164,115),(cx,cy),7)
        pg.draw.circle(sol,(229,197,141),(cx-1,cy-1),5)
        if i != 5:
            livre = pg.Rect(table.x+5,table.y+4,14,17)
            pg.draw.rect(sol,hasard.choice(((132,78,67),(84,98,116),(117,123,91))),livre,border_radius=2)
            pg.draw.line(sol,(215,188,142),livre.bottomleft,livre.bottomright,2)
        armoire_x = piece.x if i in (1,3) else piece.right-2
        armoire = poser_meuble(sol,pixels((armoire_x,3,2,1)).inflate(-4,-4),(123,101,87))
        for x in (armoire.x+6,armoire.centerx+4):
            pg.draw.line(sol,(196,153,111),(x,armoire.centery),(x+6,armoire.centery),2)
        siege_x = piece.x+1 if i in (2,3) else piece.right-3
        siege = poser_meuble(sol,pixels((siege_x,10,2,1)).inflate(-9,-5),COUVERTURES[(i+2)%6],7)
        pg.draw.rect(sol,nuance(COUVERTURES[(i+2)%6],18),siege.inflate(-6,-6),border_radius=4)
        if i==5:
            avis = pg.Rect(table.x-2,table.y-37,30,28)
            pg.draw.rect(sol,(103,81,73),avis.move(1,2))
            pg.draw.rect(sol,(197,177,149),avis)
            pg.draw.circle(sol,(105,95,96),(avis.centerx,avis.y+13),4)
            pg.draw.arc(sol,(105,95,96),(avis.x+7,avis.y+12,16,11),0,math.pi,3)
            f = pg.font.Font(None,9)
            pancarte = f.render(t("AVIS DE RECHERCHE"),True,(99,64,58))
            if pancarte.get_width()>avis.w-2:
                pancarte = pg.transform.scale(pancarte,(avis.w-2,pancarte.get_height()))
            centrer(sol,pancarte,(avis.centerx,avis.y+4))
            centrer(sol,f.render(t("19 oct."),True,(99,64,58)),(avis.centerx,avis.bottom-4))
        for x in (piece.x+2,piece.right-3):
            rideau = pg.Rect(x*T,2*T,18,19)
            pg.draw.rect(sol,(127,99,92),rideau,border_radius=2)
            for u in (3,9,15):
                sol.fill((155,123,111),(rideau.x+u,rideau.y+2,2,rideau.h-4))

    def proche(self,position):
        return math.dist(position,self.devant_dessin)<=0.95

    def afficher_document(self,surface,fond,age):
        fond.dessiner(surface)
        w,h = surface.get_size()
        taille = min(w*0.86/760,h*0.88/535)
        feuille = page_dessin((round(760*taille),round(535*taille)),t("POUR PAPA"),t("18 oct."))
        centrer(surface,feuille,(w//2,h//2))


@lru_cache(maxsize=6)
def page_dessin(taille,dedicace,date):
    papier = pg.Surface((760,535),pg.SRCALPHA)
    hasard = random.Random(434)
    pg.draw.polygon(papier,(223,207,172),((10,3),(740,9),(753,491),(730,526),(18,533),(5,40)))
    for _ in range(7500):
        x,y = hasard.randrange(22,727),hasard.randrange(15,511)
        papier.fill(nuance((223,207,172),hasard.randrange(-13,16)),(x,y,hasard.randint(1,4),1))
    pg.draw.lines(papier,(179,158,124),False,((10,3),(15,463),(18,533),(730,526)),2)
    pg.draw.polygon(papier,(182,162,129),((730,526),(725,493),(753,491)))
    pg.draw.line(papier,(210,191,154),(18,241),(729,238),2)

    def crayon(points,couleur):
        for _ in range(7):
            trace = [(x+hasard.randint(-3,3),y+hasard.randint(-3,3)) for x,y in points]
            pg.draw.lines(papier,nuance(couleur,hasard.randint(-15,32)),False,trace,hasard.randint(1,3))

    brun,bleu,rouge,vert,jaune = (104,72,61),(53,94,146),(166,80,70),(94,125,74),(193,147,61)
    crayon(((52,414),(139,409),(198,421),(278,414),(410,422),(506,410),(690,416)),vert)
    crayon(((75,396),(78,252),(285,256),(279,396),(75,396)),brun)
    crayon(((65,260),(167,174),(306,259),(65,260)),rouge)
    crayon(((130,396),(127,319),(177,315),(180,398)),bleu)
    crayon(((202,285),(248,288),(247,325),(200,324),(202,285),(246,324),(247,288),(201,324)),bleu)
    crayon(((104,286),(89,285),(88,319),(108,315),(104,286)),bleu)
    crayon(((602,116),(628,109),(652,132),(651,151),(623,169),(597,156),(592,134),(602,116)),jaune)
    for i in range(9):
        a = i*math.tau/9
        crayon([(623+math.cos(a)*r,140+math.sin(a)*r) for r in (37,hasard.randrange(48,62))],jaune)

    def bonhomme(x,y,d,c):
        def trait(points,couleur=c):
            crayon([(x+u*d,y+v*d) for u,v in points],couleur)
        trait(((0,-50),(13,-45),(17,-32),(8,-19),(-7,-18),(-16,-30),(-12,-45),(0,-50)),brun)
        trait(((-5,-37),(-5,-35),(3,-35),(5,-36)),brun)
        trait(((-7,-28),(0,-24),(7,-29)),rouge)
        trait(((0,-18),(-2,28),(-16,50),(-23,51)))
        trait(((-2,28),(15,49),(22,51)))
        trait(((-23,5),(1,0),(25,11)))

    bonhomme(441,321,1.83,bleu)
    bonhomme(527,360,1.06,rouge)
    crayon(((489,342),(501,357)),rouge)
    crayon(((365,190),(356,176),(366,164),(381,166),(387,179),(398,168),(414,171),
            (416,186),(394,203),(387,215),(365,190)),rouge)

    lettres = pg.font.Font(None,45)
    x = 116
    for i,lettre in enumerate(dedicace):
        glyphe = pg.transform.rotate(lettres.render(lettre,True,bleu),hasard.randint(-22,20))
        papier.blit(glyphe,(x,71+hasard.randint(-6,6)+(i%3)*3))
        x += glyphe.get_width()-hasard.randint(2,7)
    inscription = pg.font.Font(None,25).render(date,True,(125,83,69))
    papier.blit(pg.transform.rotate(inscription,-9),(589,470))
    return pg.transform.smoothscale(papier,taille)
