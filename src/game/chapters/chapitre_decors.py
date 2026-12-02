"""Le parc de l'établissement et ses deux étages encore en activité."""
from functools import lru_cache
import math
import random

import pygame as pg

from game.ui import ecrans
from game.chapters.chapitre_complexe import ESCALIER, SOUS_SOL
from game.visuals.decor import FondEnBlocs, T, centrer, nuance, poser_meuble
from game.visuals.decor_foret import sapin
from game.systems.langues import langue_actuelle
from game.visuals.reperes_foret import policier


def rect(zone):
    return pg.Rect(*(i*T for i in zone))


def plaque(surface, zone, texte, couleur=(150,178,170)):
    pg.draw.rect(surface,(34,52,58),zone,border_radius=3)
    pg.draw.rect(surface,couleur,zone,1,border_radius=3)
    ecrans.poser_texte(surface,zone.inflate(-8,-4),texte,min(24,zone.height),couleur)


@lru_cache(maxsize=12)
def acteur(role, variante, pas):
    if role=="garde":
        return policier()
    image = pg.Surface((40,40),pg.SRCALPHA)
    peau = ((178,137,111),(132,96,81),(200,158,132))[variante%3]
    tissu = ((168,180,167),(137,161,165),(167,153,154))[variante%3]
    for x,d in ((12,pas),(23,-pas)):
        pg.draw.rect(image,(62,65,68),(x,24+d,5,10),border_radius=2)
    pg.draw.polygon(image,(53,63,64),[(6,17),(14,12),(25,12),(34,18),(30,28),(22,32),(13,30),(6,25)])
    pg.draw.polygon(image,tissu,[(7,17),(15,13),(25,14),(33,18),(29,26),(25,30),(14,28),(8,25)])
    pg.draw.line(image,nuance(tissu,-30),(10,22),(26,26),2)
    pg.draw.rect(image,peau,(5,17,5,6),border_radius=2)
    pg.draw.rect(image,peau,(30,17,5,7),border_radius=2)
    pg.draw.ellipse(image,(72,57,51),(12,5,17,17))
    pg.draw.ellipse(image,peau,(13,6,15,14))
    pg.draw.arc(image,(91,76,64),(12,5,16,16),math.pi*.88,math.pi*1.94,4)
    pg.draw.line(image,(189,196,185),(29,20),(31,20),2)
    return image


@lru_cache(maxsize=350)
def personnage(role,variante,pas,taille,angle):
    return pg.transform.rotate(pg.transform.scale(acteur(role,variante,pas),(taille,taille)),-angle-90)


def libelle(fr,en,ru):
    return {"fr":fr,"en":en,"ru":ru}[langue_actuelle()]


class DecorComplexe(FondEnBlocs):
    def __init__(self,plan,atlas):
        super().__init__(plan.grille)
        self.plan = plan
        if plan.lieu=="parc":
            self.parc()
        else:
            self.interieur(atlas)

    def parc(self):
        s = self.base
        r = random.Random(1903)
        s.fill((49,69,66))
        for _ in range(26000):
            x,y = r.randrange(s.get_width()),r.randrange(s.get_height())
            pg.draw.line(s,nuance((49,69,66),r.randint(-12,10)),(x,y),(x+r.randrange(2,7),y-1),2)
        for x,y,w,h in ((30,29,7,17),(13,32,17,2),(31,17,6,16),(15,24,39,2),(53,8,2,18)):
            zone=rect((x,y,w,h))
            s.fill((89,88,84),zone)
            for py in range(zone.y,zone.bottom,16):
                pg.draw.line(s,(81,82,79),(zone.x,py),(zone.right-1,py))
                for px in range(zone.x+(py%32),zone.right,37):
                    pg.draw.line(s,(79,82,82),(px,py),(px,py+14))
        for n in range(46):
            x,y = r.randrange(7,61)*T,r.randrange(18,33)*T
            for _ in range(9):
                xx,yy=x+r.randint(-17,17),y+r.randint(-12,12)
                pg.draw.line(s,(81,92,70),(xx,yy),(xx+2,yy-3),2)
        arbres = [sapin(i) for i in range(3)]
        for genre,zone in self.plan.elements:
            b=rect(zone)
            if genre=="arbre":
                centrer(s,arbres[r.randrange(3)],b.center)
            elif genre=="hopital":
                self.hopital(b)
            elif genre=="voiture":
                self.voiture(b)
            elif genre in ("fer","portail"):
                horizontal=b.width>b.height
                longueur=b.width if horizontal else b.height
                for d in range(2,longueur,10):
                    pos = (b.x+d,b.y+3) if horizontal else (b.x+4,b.y+d)
                    end = (pos[0],pos[1]+24) if horizontal else (pos[0]+22,pos[1])
                    pg.draw.line(s,(29,38,43),pos,end,4)
                    pg.draw.line(s,(126,139,145),pos,end,1)
                    pg.draw.circle(s,(139,147,141),pos,2)
                for k in (9,22):
                    a=(b.x,b.y+k) if horizontal else (b.x+k,b.y)
                    z=(b.right,b.y+k) if horizontal else (b.x+k,b.bottom)
                    pg.draw.line(s,(78,93,98),a,z,3)
                if genre=="portail":
                    for x in (b.x,b.centerx,b.right-8):
                        pg.draw.rect(s,(93,96,97),(x,b.y-6,9,38),border_radius=2)
                    plaque(s,pg.Rect(b.centerx-29,b.y+5,58,18),libelle("GARDE","GUARD","ПОСТ"))
            elif genre=="mur":
                pg.draw.rect(s,(91,94,92),b)
                for y in range(b.y,b.bottom,10):
                    pg.draw.line(s,(58,66,69),(b.x,y),(b.right,y))
                    for x in range(b.x+(y//10%2)*12,b.right,24):
                        pg.draw.line(s,(64,74,75),(x,y),(x,y+9))
                pg.draw.line(s,(146,143,127),b.topleft,b.topright,3)
            elif genre=="haie":
                pg.draw.rect(s,(34,49,47),b.move(4,5),border_radius=11)
                pg.draw.rect(s,(58,82,63),b,border_radius=10)
                for _ in range(int(b.w*b.h/42)):
                    x,y=r.randrange(b.x+3,b.right-3),r.randrange(b.y+3,b.bottom-3)
                    pg.draw.line(s,(78,99,76),(x,y),(x+3,y-1),2)
            elif genre=="banc":
                self.banc(b)
        for i in range(38):
            x,y=r.randint(13*T,15*T-1),r.randint(33*T-10,34*T+15)
            pg.draw.polygon(s,(105,106,100),((x,y),(x+5,y-3),(x+9,y+2),(x+5,y+5)))

    def voiture(self,b):
        s=self.base
        # La berline est garée face à la grille, les phares restent allumés sur le gravier.
        lueur=pg.Surface((b.w+3*T,4*T),pg.SRCALPHA)
        for i in range(24,0,-1):
            alpha=35+round((24-i)*1.5)
            for dx in (16, b.w-16):
                x=3*T//2+dx
                pg.draw.polygon(lueur,(244,225,171,alpha),((x-3,4*T),(x+3,4*T),
                                  (x+5+i,4*T-4*i),(x-5-i,4*T-4*i)))
        s.blit(lueur,(b.x-3*T//2,b.top-4*T+7))
        carrosserie=b.inflate(-6,-5)
        pg.draw.rect(s,(29,35,43),carrosserie.move(3,5),border_radius=14)
        for x in (b.x+1,b.right-8):
            for y in (b.y+22,b.bottom-34):
                pg.draw.rect(s,(27,34,41),(x,y,7,18),border_radius=2)
        pg.draw.rect(s,(112,125,133),carrosserie,border_radius=13)
        pg.draw.rect(s,(164,174,174),carrosserie,2,border_radius=13)
        cabine=carrosserie.inflate(-9,-47)
        pg.draw.rect(s,(47,70,83),cabine,border_radius=8)
        pg.draw.line(s,(144,172,174),(cabine.left+3,cabine.top+15),(cabine.right-7,cabine.top+4),2)
        pg.draw.rect(s,(134,146,153),cabine.inflate(-6,-29),border_radius=5)
        for x in (carrosserie.left+5,carrosserie.right-15):
            pg.draw.rect(s,(246,228,167),(x,carrosserie.top+3,10,5),border_radius=2)
            pg.draw.rect(s,(193,91,80),(x,carrosserie.bottom-9,10,4),border_radius=1)
        pg.draw.rect(s,(194,189,159),(carrosserie.centerx-10,carrosserie.bottom-5,20,3))

    def hopital(self,b):
        s=self.base
        pg.draw.rect(s,(31,40,47),b.move(7,9))
        pg.draw.rect(s,(90,94,99),b)
        toit=b.inflate(-8,-8)
        toit.h-=138
        pg.draw.rect(s,(62,74,82),toit)
        pg.draw.rect(s,(138,142,135),toit,5)
        for x in range(toit.x+18,toit.right-12,32):
            pg.draw.line(s,(76,89,95),(x,toit.y+6),(x,toit.bottom-5),2)
        for x in range(toit.x+52,toit.right-130,188):
            baie=pg.Rect(x,toit.y+43,84,47)
            pg.draw.rect(s,(26,49,61),baie.move(2,4))
            pg.draw.rect(s,(136,167,166),baie,4)
            for dx in (18,40,62):
                pg.draw.line(s,(110,140,146),(x+dx,baie.top),(x+dx,baie.bottom),2)
        for x in (toit.x+44,toit.x+315,toit.right-233):
            gaine=pg.Rect(x,toit.bottom-92,114,49)
            dessus=poser_meuble(s,gaine,(107,119,123))
            for dx in (22,68):
                p=(dessus.x+dx,dessus.centery)
                pg.draw.circle(s,(62,76,82),p,17)
                for a in range(0,360,45):
                    u=math.radians(a)
                    pg.draw.line(s,(135,145,143),p,(p[0]+math.cos(u)*13,p[1]+math.sin(u)*13),2)
                pg.draw.circle(s,(155,155,145),p,15,1)
            pg.draw.lines(s,(57,69,76),False,[(gaine.right,gaine.centery),(gaine.right+27,gaine.centery),
                                                (gaine.right+27,toit.bottom-13)],6)
        for x in range(b.left+9,b.right-8,207):
            pg.draw.rect(s,(53,63,70),(x+3,toit.bottom+3,7,130))
            pg.draw.rect(s,(114,120,117),(x,toit.bottom+4,5,129))
        for y in range(toit.bottom+6,b.bottom,11):
            pg.draw.line(s,(77,83,89),(b.x,y),(b.right-1,y))
        for i,x in enumerate(range(b.x+19,b.right-30,43)):
            for j,y in enumerate((b.bottom-120,b.bottom-70)):
                baie=pg.Rect(x,y,28,30)
                pg.draw.rect(s,(46,50,59),baie.inflate(5,5))
                pg.draw.rect(s,((194,178,132),(109,145,151),(65,86,99))[(i*3+j+i//2)%3],baie)
                pg.draw.line(s,(73,80,83),baie.midtop,baie.midbottom,3)
                pg.draw.line(s,(84,92,92),baie.midleft,baie.midright,2)
        portail = pg.Rect(33*T,b.bottom-52,3*T,52)
        pg.draw.rect(s,(42,55,64),portail)
        pg.draw.rect(s,(134,168,167),portail.inflate(-8,-6),3)
        pg.draw.line(s,(119,140,143),portail.midtop,portail.midbottom,4)
        for x in (portail.left-24,portail.right+13):
            pg.draw.rect(s,(58,66,74),(x+4,portail.y+4,9,47))
            pg.draw.rect(s,(152,154,143),(x,portail.y,8,47))
            pg.draw.circle(s,(228,209,152),(x+3,portail.y+6),3)
        plaque(s,pg.Rect(portail.centerx-113,portail.y-30,226,28),
               libelle("CENTRE HOSPITALIER","DISTRICT HOSPITAL","КЛИНИЧЕСКАЯ БОЛЬНИЦА"))
        croix=pg.Rect(portail.centerx-15,portail.y-96,30,30)
        pg.draw.rect(s,(220,208,184),croix.inflate(15,15),border_radius=4)
        pg.draw.rect(s,(136,70,69),croix.inflate(-16,0))
        pg.draw.rect(s,(136,70,69),croix.inflate(0,-16))
        porte=pg.Rect(b.right-16,7*T,16,3*T)
        pg.draw.rect(s,(111,131,129),porte)
        pg.draw.rect(s,(52,65,70),porte.inflate(-4,-6),3)
        s.fill((239,209,139),(b.right-7,porte.centery,4,7))
        for i in range(3):
            s.fill((105-i*10,112-i*8,111-i*8),(b.right+i*4,porte.y+3,4,porte.h-6))

    def banc(self,b):
        s=self.base
        for x in (b.x+5,b.right-9):
            s.fill((42,47,51),(x,b.y+3,6,b.h-3))
        for y in (b.y+3,b.y+11,b.y+19):
            pg.draw.rect(s,(141,114,92),(b.x,y,b.w,6),border_radius=2)
            pg.draw.line(s,(170,140,111),(b.x+3,y),(b.right-4,y))

    def interieur(self,atlas):
        s=self.base
        haut=self.plan.lieu=="etage"
        r=random.Random(301+haut)
        s.fill((27,32,41))
        mobilier={(px,py) for _,(x,y,w,h) in self.plan.elements
                  for py in range(y,y+h) for px in range(x,x+w)}
        for y,ligne in enumerate(self.plan.grille):
            for x,ch in enumerate(ligne):
                if not (1<=x<=48 and 1<=y<=30):
                    continue
                b=rect((x,y,1,1))
                couleur = ((138,149,141) if haut else (124,142,142)) if 12<=y<=18 else (
                    (120,135,129),(145,139,130),(117,134,144),(141,135,139))[(x//13+int(haut))%4]
                s.fill(nuance(couleur,r.randint(-4,4)),b)
                pg.draw.line(s,nuance(couleur,-17),b.topleft,b.topright)
                pg.draw.line(s,nuance(couleur,-14),b.topleft,b.bottomleft)
                for _ in range(5):
                    px,py=b.x+r.randrange(2,T-4),b.y+r.randrange(2,T-2)
                    s.fill(nuance(couleur,r.choice((-9,-5,6))),(px,py,r.randrange(1,4),1))
                if 12<=y<=18 and y in (12,18):
                    s.fill((93,117,112),(b.x,b.y+4,b.w,5))
                if ch=="#" and (x,y) not in mobilier:
                    s.fill((66,79,87),b)
                    s.fill((113,128,124),(b.x,b.y+3,b.w,5))
                    s.fill((86,110,110),(b.x,b.y+15,b.w,11))
                    pg.draw.line(s,(46,61,68),b.bottomleft,b.bottomright,3)
                    if x%4==0:
                        pg.draw.line(s,(72,85,91),b.midtop,b.midbottom)
        for genre,zone in self.plan.elements:
            b=rect(zone)
            if genre=="banc":
                self.banc(b)
            elif genre=="sieges":
                for x in range(b.x,b.right,T):
                    siège=pg.Rect(x+2,b.y+3,T-4,T-7)
                    pg.draw.rect(s,(46,59,65),siège.move(1,3),border_radius=5)
                    pg.draw.rect(s,(98,132,132),siège,border_radius=5)
                    pg.draw.rect(s,(139,160,151),siège.inflate(-4,-6),1,border_radius=3)
                    pg.draw.line(s,(74,96,98),siège.midleft,siège.midright,2)
            elif genre=="rideau":
                pg.draw.rect(s,(65,82,83),b.inflate(-2,-6).move(2,3))
                pg.draw.rect(s,(133,163,151),b.inflate(-2,-6))
                for x in range(b.x+3,b.right-3,6):
                    pg.draw.line(s,(96,126,119),(x,b.y+4),(x+1,b.bottom-4),2)
                pg.draw.line(s,(199,197,173),b.topleft,b.topright,3)
            elif genre=="archives":
                dessus=poser_meuble(s,b,(111,127,124))
                for py in range(dessus.y+3,dessus.bottom-5,12):
                    pg.draw.rect(s,(73,90,93),(dessus.x+1,py,dessus.w-2,10),1)
                    s.fill((199,196,171),(dessus.centerx-4,py+3,8,3))
            elif genre=="plante":
                pg.draw.circle(s,(136,112,96),b.center,10)
                for i in range(12):
                    a=i*2.39
                    p=(b.centerx+math.cos(a)*13,b.centery+math.sin(a)*13)
                    pg.draw.line(s,nuance((83,112,91),i%4*6),b.center,p,5)
            elif genre in ("casiers","armoire","chariot","lit"):
                nom="casiers" if genre=="armoire" else genre
                image=atlas.images[nom]
                if b.w>1.8*b.h and genre=="casiers":
                    for x in range(b.x,b.right,T):
                        s.blit(pg.transform.smoothscale(image,(T,b.h)),(x,b.y))
                else:
                    s.blit(pg.transform.smoothscale(image,b.size),b)
            else:
                dessus=poser_meuble(s,b,(127,106,91) if genre=="bureau" else (109,129,119))
                pg.draw.rect(s,(206,206,182),(dessus.x+4,dessus.y+3,12,16))
                for i in range(4):
                    s.fill((116,130,120),(dessus.x+6,dessus.y+5+3*i,8,1))
                pg.draw.rect(s,(49,59,64),(dessus.right-21,dessus.y+4,18,14),border_radius=2)
                s.fill((96,135,131),(dessus.right-19,dessus.y+6,14,7))
        # Plans d'évacuation et tableaux de service accrochés entre les ouvrants.
        for x,y in ((7,11),(20,19),(31,11),(38,19)):
            b=rect((x,y,1,1)).inflate(-8,-5)
            pg.draw.rect(s,(155,160,148),b)
            pg.draw.rect(s,(66,82,85),b,2)
            s.fill((81,127,119),(b.x+3,b.y+3,b.w-6,4))
            for i in range(3):
                s.fill((104,111,100),(b.x+4,b.y+10+i*4,b.w-9-i*2,1))
        for x in (8,20,32,43):
            b=rect((x,1,3,1)).inflate(-7,-8)
            pg.draw.rect(s,(65,91,105),b)
            pg.draw.rect(s,(147,159,153),b,2)
            for px in range(b.x+7,b.right-2,19):
                pg.draw.line(s,(85,113,124),(px,b.y+3),(px,b.bottom-3),2)
        sx,sy=ESCALIER
        escalier=rect((sx-1,sy-2,3,5))
        for i in range(12):
            y=escalier.top+i*13
            s.fill(nuance((102,112,117),(i if haut else 12-i)*2),(escalier.x,y,escalier.w,13))
            pg.draw.line(s,(179,183,170),(escalier.x,y),(escalier.right,y),2)
        for x in (escalier.x+2,escalier.right-4):
            s.fill((67,72,76),(x,escalier.y-2,4,escalier.h))
        plaque(s,pg.Rect(escalier.x-4,escalier.top-23,escalier.w+8,22),"01 → 00" if haut else "00 → 01")
        for x,y,nom in ((4,10,libelle("PHARMACIE","PHARMACY","АПТЕКА") if haut else "B"),
                        (16,10,libelle("SOINS","WARD","ПАЛАТЫ") if haut else libelle("ACCUEIL","RECEPTION","ПРИЁМНАЯ")),
                        (29,20,libelle("REPOS","LOUNGE","ОРДИНАТОРСКАЯ"))):
            plaque(s,pg.Rect(x*T,y*T+8,76,17),nom)
        if not haut:
            x,y=SOUS_SOL
            porte=rect((x-2,y-1,1,3))
            pg.draw.rect(s,(45,53,61),porte)
            pg.draw.rect(s,(109,122,126),porte.inflate(-4,-5),2)
            pg.draw.circle(s,(215,180,113),(porte.right-7,porte.centery),4)
            plaque(s,pg.Rect(porte.right+2,porte.y,74,17),libelle("SOUS-SOL","BASEMENT","ПОДВАЛ"))
