"""Le jardin de l'hôpital, dessiné à la même échelle que son intérieur."""
import math
import random

import pygame as pg

from game.visuals.decor import DecorAvecToits, T, centrer, nuance


SPRITES = ("arbre", "fruitier", "buisson")
PALETTES = {
    "Remise": ((114,95,80),(83,67,62),(79,72,73),(154,127,97)),
    "Serre": ((105,119,103),(57,89,86),(84,120,114),(151,175,153)),
    "Infirmerie": ((118,128,122),(77,92,97),(89,96,109),(163,177,165)),
    "Atelier": ((110,110,111),(76,78,91),(106,86,78),(172,139,102)),
    "Pavillon": ((133,105,82),(81,81,82),(79,91,111),(176,149,114)),
}
MEUBLES = {"Remise":("casiers","chariot"), "Infirmerie":("lit","chariot"),
           "Atelier":("vanne","casiers"), "Pavillon":("fauteuil","radio")}
ECHELLE_GRAIN_PELOUSE = 2
BRINS_PAR_CASE = 5


def image_relais(actif):
    img = pg.Surface((35,39),pg.SRCALPHA)
    pg.draw.ellipse(img,(27,33,34,170),(3,27,29,10))
    img.fill((35,42,43),(6,9,24,24))
    img.fill((69,75,68),(7,6,22,23))
    img.fill((125,128,107),(8,6,19,3))
    img.fill((47,53,55),(9,11,17,12))
    img.fill((28,31,34),(11,13,13,7))
    teinte = (152,222,167) if actif else (245,185,99)
    img.fill(teinte,(13,15,9,2))
    img.fill((187,193,163),(16,14,3,1))
    for x in (8,15,22):
        pg.draw.line(img,(130,119,81),(x,28),(x+2,25),2)
    pg.draw.line(img,(17,24,26),(25,20),(32,17),3)
    pg.draw.line(img,(149,151,132),(25,19),(32,16),2)
    img.fill((167,124,86),(31,14,3,5))
    return img


def portail(ouvert):
    img = pg.Surface((38,34),pg.SRCALPHA)
    for x in (2,30):
        pg.draw.rect(img,(55,54,59),(x,8,6,19))
        pg.draw.rect(img,(143,136,119),(x,8,4,16))
        pg.draw.rect(img,(183,165,125),(x-1,6,7,3))
        pg.draw.rect(img,(214,195,139),(x+1,4,3,2))
    for i in range(2):
        cote = 1 if i == 0 else -1
        x = 7 if i == 0 else 30
        dx,dy = (2*cote,13) if ouvert else (11*cote,0)
        for off in (0,7):
            pg.draw.line(img,(37,39,45),(x,14+off),(x+dx,14+dy+off),3)
            pg.draw.line(img,(141,126,96),(x,13+off),(x+dx,13+dy+off))
        for j in range(1,5):
            xx, yy = x+round(dx*j/4), 12+round(dy*j/4)
            pg.draw.line(img,(60,63,62),(xx,yy-3),(xx,yy+11),2)
            pg.draw.line(img,(167,147,102),(xx,yy-4),(xx,yy-1))
    return img


class DecorBatiments(DecorAvecToits):
    def __init__(self,grille):
        super().__init__(grille)
        self.lampes = []
        self.lampes_relais = {}

    def construction(self,batiment,atlas,r,relais=(),modes=()):
        sol,mur,toit,accent = PALETTES[batiment.nom]
        geometrie = {(x,y):signe for x,y,signe in batiment.cases()}
        for x,y,signe in batiment.cases():
            rect = pg.Rect(x*T,y*T,T,T)
            c = nuance(sol,r.randint(-5,6))
            self.base.fill(c,rect)
            if batiment.nom in ("Remise","Pavillon"):
                for decalage in (0,8,16,24):
                    pg.draw.line(self.base,nuance(c,-19),(rect.x,rect.y+decalage),(rect.right,rect.y+decalage))
                    pg.draw.line(self.base,nuance(c,5),(rect.x,rect.y+decalage+1),(rect.right,rect.y+decalage+1))
                    if r.random()<0.4:
                        px = rect.x+r.randrange(2,T-2)
                        self.base.fill(nuance(c,-25),(px,rect.y+decalage,1,7))
            else:
                self.base.fill(nuance(c,-19),(rect.x,rect.y,T,1))
                self.base.fill(nuance(c,-15),(rect.x,rect.y,1,T))
                self.base.fill(nuance(c,7),(rect.x+2,rect.y+2,T-3,2))
                if r.random()<0.24:
                    pg.draw.lines(self.base,nuance(c,-22),False,
                                  [(rect.x+4,rect.y+15),(rect.x+17,rect.y+14),(rect.x+21,rect.y+25)])
            if signe=="#":
                self.base.fill(nuance(mur,-23),rect)
                self.base.fill(mur,rect.inflate(-2,-4).move(0,-1))
                self.base.fill(nuance(accent,-12),(rect.x+1,rect.y+1,T-2,3))
                self.base.fill(nuance(mur,-36),(rect.x,rect.bottom-5,T,5))
                for j in (8,17,25):
                    pg.draw.line(self.base,nuance(mur,-13),(rect.x+2,rect.y+j),(rect.right-3,rect.y+j))
                    px = rect.x+8+(j*3+x*9)%12
                    pg.draw.line(self.base,nuance(mur,-18),(px,rect.y+j),(px,rect.y+j+7))
            elif signe=="o":
                self.meuble(batiment.nom,rect,accent,atlas,r)
            elif signe=="L":
                pg.draw.rect(self.base,nuance(sol,-14),rect.inflate(-10,-12),1,border_radius=3)
            elif signe==".":
                if r.random()<0.05:
                    centrer(self.base,atlas.sprite("grille",14),rect.center)
                for dx,dy in ((0,-1),(1,0),(0,1),(-1,0)):
                    if geometrie.get((x+dx,y+dy)) not in ("#","o"):
                        continue
                    for i,teinte in enumerate((151,190,224)):
                        px = rect.left+i if dx<0 else rect.right-i-1 if dx>0 else rect.left
                        py = rect.top+i if dy<0 else rect.bottom-i-1 if dy>0 else rect.top
                        zone = (px,py,T if not dx else 1,T if not dy else 1)
                        self.base.fill((teinte,teinte,teinte),zone,special_flags=pg.BLEND_RGB_MULT)

        portes = batiment.marquages("D")
        for x,y in portes:
            cx,cy = (x+0.5)*T,(y+0.5)*T
            verticale = y in (batiment.haut,batiment.haut+batiment.dimensions[1]-1)
            seuil = pg.Rect(cx-14,cy-6,28,12) if verticale else pg.Rect(cx-6,cy-14,12,28)
            pg.draw.rect(self.base,nuance(mur,-12),seuil)
            pg.draw.rect(self.base,accent,seuil,2)
            if (x,y)==batiment.entree:
                sens = 1 if batiment.au_nord else -1
                self.lampes.append((x+0.5,y+0.5+sens*0.8,0))
        generateur = batiment.marquages("G")[0]
        cx,cy = ((v+0.5)*T for v in generateur)
        if generateur in relais:
            pg.draw.rect(self.base,(65,63,55),(cx-15,cy-12,30,24),border_radius=2)
            pg.draw.rect(self.base,(170,145,91),(cx-14,cy-11,28,22),1,border_radius=2)
            self.lampes_relais[generateur] = [(x+0.5,y+0.5,3) for x,y in (generateur,*portes[:1],portes[-1])]
            if modes.get(generateur)=="calibrer":
                pg.draw.line(self.base,(169,185,170),(cx,cy-12),(cx,cy-25),2)
                pg.draw.circle(self.base,(177,196,182),(cx,cy-27),4,1)
                pg.draw.arc(self.base,(177,196,182),(cx-9,cy-36,18,18),math.pi*.15,math.pi*.85,1)
        else:
            pg.draw.rect(self.base,(85,75,61),(cx-13,cy-10,26,20),border_radius=2)
            pg.draw.rect(self.base,(144,122,85),(cx-13,cy-10,26,20),2,border_radius=2)
            pg.draw.line(self.base,(173,151,102),(cx-9,cy+5),(cx+9,cy-5),2)

        self.toits[batiment] = self.couverture(batiment,toit,accent,r)

    def meuble(self,nom,rect,accent,atlas,r):
        contour = rect.inflate(-6,-5).move(1,1)
        pg.draw.rect(self.base,(42,46,46),contour.move(1,2),border_radius=2)
        pg.draw.rect(self.base,nuance(accent,-28),contour,border_radius=2)
        if nom=="Serre":
            self.base.fill((76,70,57),contour.inflate(-5,-4))
            for _ in range(12):
                x = r.randint(contour.x+3,contour.right-4)
                y = r.randint(contour.y+3,contour.bottom-4)
                self.base.fill(r.choice(((91,123,83),(126,149,99),(121,105,63))),(x,y,3,3))
        else:
            self.base.fill(nuance(accent,18),(contour.x+2,contour.y+2,contour.w-4,2))
            image = atlas.sprite(r.choice(MEUBLES[nom]),25,90 if nom=="Infirmerie" else 0)
            centrer(self.base,image,rect.center)

    def couverture(self,batiment,teinte,accent,r):
        w,h = (v*T for v in batiment.dimensions)
        image = pg.Surface((w,h)).convert()
        image.fill(nuance(teinte,-33))
        cadre = image.get_rect().inflate(-8,-8)
        pg.draw.rect(image,teinte,cadre)
        if batiment.nom=="Serre":
            for y in range(10,h-8,T):
                for x in range(9,w-8,T):
                    vitre = pg.Rect(x,y,min(T-2,w-x-8),min(T-2,h-y-8))
                    image.fill(nuance(teinte,r.randint(-12,18)),vitre)
                    pg.draw.line(image,nuance(accent,12),vitre.topleft,vitre.topright,2)
                    pg.draw.line(image,nuance(accent,-12),vitre.topleft,vitre.bottomleft,2)
                    pg.draw.line(image,nuance(teinte,27),(vitre.x+4,vitre.bottom-3),(vitre.right-4,vitre.y+4))
        else:
            pas = 7 if batiment.nom=="Atelier" else 12
            for y in range(7,h-6,pas):
                image.fill(nuance(teinte,9 if y<h//2 else -9),(5,y,w-10,min(pas,h-y-5)))
                pg.draw.line(image,nuance(teinte,-18),(6,y),(w-7,y))
                for x in range(9+(y%3)*5,w-9,24):
                    color = nuance(teinte,r.randint(-13,11))
                    image.fill(color,(x,y+2,min(12,w-x-8),min(3,h-y-6)))
                    if batiment.nom=="Pavillon":
                        pg.draw.line(image,nuance(teinte,-19),(x,y),(x,y+8))
            pg.draw.line(image,nuance(accent,9),(8,h//2),(w-9,h//2),3)
            pg.draw.line(image,nuance(teinte,-21),(8,h//2+3),(w-9,h//2+3),2)
        pg.draw.rect(image,nuance(accent,2),cadre,2)
        pg.draw.line(image,nuance(teinte,-25),(4,h-5),(w-5,h-5),4)
        return image


class DecorJardin(DecorBatiments):
    def __init__(self, jardin, atlas):
        super().__init__(jardin.grille)
        self.optique = jardin.grille
        self.objets = [(x,y,c) for (x,y),c in jardin.objets.items()]
        self.objets.extend((x,y,"T") for x,y in sorted(jardin.pieges))
        self.objets.append((*jardin.sortie,"S"))
        self.objets.append((*jardin.retour,"<"))
        self.feuillages = {}
        if "portail_ouvert" not in atlas.images:
            if "arbre" not in atlas.images:
                atlas.charger_planche("assets/images/textures/jardin.png",SPRITES,3,2)
            atlas.images["portail_ouvert"] = portail(True)
            atlas.images["portail_ferme"] = portail(False)
            atlas.images["relais_eteint"] = image_relais(False)
            atlas.images["relais_actif"] = image_relais(True)
        r = random.Random(jardin.graine)
        self.pelouse(r)
        self.allee(jardin.sentier,r)
        for batiment in jardin.batiments:
            self.allee(jardin.acces[batiment],r,secondaire=True)
            self.construction(batiment,atlas,r,jardin.relais,jardin.relais_modes)
        for x,y in sorted(jardin.trous):
            taille = r.randint(26,32)
            centrer(self.base,atlas.sprite("trou",taille,r.choice((0,10,-10,180))),(x*T+16,y*T+16))
            for _ in range(6):
                xx,yy = x*T+r.randint(4,27),y*T+r.randint(8,24)
                pg.draw.line(self.base,r.choice(((89,99,66),(117,114,76),(72,88,67))),
                             (xx,yy),(xx+2,yy-1))
        for x,y in sorted(jardin.buissons):
            variante = r.choice((0,15,170,190))
            self.feuillages[x,y] = variante
            centre = (x*T+16,y*T+16)
            pg.draw.ellipse(self.base,(51,68,64),(centre[0]-15,centre[1]-7,33,19))
            centrer(self.base,atlas.sprite("buisson",36,variante),centre)
        for (x,y),variante in sorted(jardin.arbres.items(),key=lambda item:item[0][1]):
            cx,cy = x*T+16,y*T+16
            taille = r.randint(49,77) if variante==0 else r.randint(49,66)
            pg.draw.ellipse(self.base,(64,76,66),(cx-taille//3+6,cy-taille//8,taille*4//5,taille//2))
            pg.draw.ellipse(self.base,(56,68,61),(cx-13,cy-6,34,24))
            pg.draw.line(self.base,(63,57,51),(cx,cy-6),(cx+2,cy+13),7)
            pg.draw.line(self.base,(149,128,95),(cx,cy+6),(cx+1,cy+13),2)
            centrer(self.base,atlas.sprite(("arbre","fruitier")[variante],taille,
                                           r.choice((0,10,-15,170))), (cx,cy-7))
        self.cloture(jardin)
        for x,y in jardin.caches:
            centre = (x*T+T//2,y*T+T//2)
            pg.draw.ellipse(self.base,(70,74,60),(centre[0]-12,centre[1]+4,24,10))
            pg.draw.rect(self.base,(101,85,66),(centre[0]-10,centre[1]+3,20,9))
            pg.draw.line(self.base,(155,130,94),(centre[0]-9,centre[1]+4),(centre[0]+9,centre[1]+4),2)

    def pelouse(self,r):
        w,h = self.base.get_size()
        # The lawn is purely decorative. A lower-resolution grain layer and a
        # bounded number of blades preserve its texture without delaying every
        # garden transition on hundreds of thousands of random draw calls.
        grain = pg.Surface((self.largeur*ECHELLE_GRAIN_PELOUSE,
                            self.hauteur*ECHELLE_GRAIN_PELOUSE))
        a = r.random()*6
        for y in range(grain.get_height()):
            for x in range(grain.get_width()):
                e = round(4*math.sin(x/6+y/13+a) + 6*math.cos(y/5-x/16) + r.randrange(-5,6))
                grain.set_at((x,y),nuance((94,110,86),e))
        pg.transform.smoothscale(grain,(w,h),self.base)
        for _ in range(self.largeur*self.hauteur*BRINS_PAR_CASE):
            x,y = r.randrange(w),r.randrange(h)
            c = nuance(self.base.get_at((x,y))[:3],r.choice((-15,-10,8,13)))
            pg.draw.line(self.base,c,(x,y),(x+r.choice((-2,1,2)),y-r.randrange(1,4)))
        # Des îlots de fleurs et de feuilles se lisent à travers le clair de lune.
        for _ in range(self.largeur*2):
            xx,yy = r.randrange(w),r.randrange(h)
            palette = r.choice((((152,151,151),(182,169,154)),((139,125,83),(164,141,94)),
                                ((123,144,122),(151,157,136))))
            for _ in range(r.randint(5,16)):
                x,y = round(r.gauss(xx,14)), round(r.gauss(yy,7))
                pg.draw.line(self.base,(74,93,76),(x,y+3),(x+1,y))
                self.base.fill(r.choice(palette),(x,y,2,2))

    def allee(self,sentier,r,secondaire=False):
        points = [(x*T+T//2,y*T+T//2) for x,y in sentier]
        largeur = T*(0.62 if secondaire else 0.92)
        palette = ((115,118,98),(139,131,106),(125,124,105))
        if secondaire:
            palette = ((126,108,86),(151,131,99),(133,119,96))
        for i,(cx,cy) in enumerate(points):
            for _ in range(105 if secondaire else 147):
                a = r.random()*math.tau
                d = math.sqrt(r.random())*largeur
                x,y = round(cx+math.cos(a)*d),round(cy+math.sin(a)*d)
                pg.draw.line(self.base,r.choice(palette),(x,y),(x+r.randint(1,4),y))
            if i%3 != 0:
                for _ in range(2):
                    x,y = cx+r.randint(-9,6),cy+r.randint(-10,6)
                    w,h = r.randint(6,14),r.randint(4,8)
                    pg.draw.polygon(self.base,(84,87,79),[(x,y+2),(x+w-2,y),(x+w,y+h),(x+1,y+h+1)])
                    pg.draw.line(self.base,(165,155,126),(x+1,y+1),(x+w-3,y),2)

    def cloture(self,jardin):
        sx,sy = jardin.sortie
        for x in range(self.largeur):
            for y in (0,self.hauteur-1):
                self.travee(x*T,y*T,False,x%4 == 0)
        for y in range(1,self.hauteur-1):
            for x in (0,self.largeur-1):
                if (x,y) not in ((sx,sy),jardin.retour):
                    self.travee(x*T,y*T,True,y%4 == 0 or (x==sx and abs(y-sy)==1))
        entree_x = 0
        entree_y = jardin.depart[1]
        for off in (-1,1):
            xx,yy = entree_x*T+T//2,(entree_y+off)*T+T//2
            self.base.fill((71,74,73),(xx-7,yy-8,15,16))
            self.base.fill((149,139,112),(xx-7,yy-9,15,8))
            self.base.fill((209,183,120),(xx-4,yy-8,8,4))
            self.lampes.append((xx/T,yy/T,0))
        x,y = sx*T+T//2, sy*T+T//2
        pg.draw.rect(self.base,(127,123,105),(x-13,y-14,26,28))
        for i in range(-12,13,6):
            pg.draw.line(self.base,(83,86,80),(x+i,y-13),(x+i,y+13))
        for off in (-1,1):
            xx,yy = x, y+off*18
            self.base.fill((60,65,66),(xx-5,yy-5,10,10))
            self.base.fill((153,143,119),(xx-4,yy-5,8,6))
            self.base.fill((214,185,121),(xx-2,yy-4,4,3))
            self.lampes.append((xx/T,yy/T,0))

    def travee(self,x,y,verticale,pilier):
        def pt(a,b):
            return (x+b,y+a) if verticale else (x+a,y+b)
        for b in (12,19):
            pg.draw.line(self.base,(47,53,55),pt(0,b+2),pt(T,b+2),4)
            pg.draw.line(self.base,(133,128,108),pt(0,b),pt(T,b),2)
        for a in range(3,T,6):
            pg.draw.line(self.base,(54,57,61),pt(a,6),pt(a,24),3)
            pg.draw.line(self.base,(178,160,119),pt(a,5),pt(a,9),2)
            pg.draw.line(self.base,(112,107,94),pt(a,11),pt(a,19))
        if pilier:
            cx,cy = pt(T//2,T//2)
            self.base.fill((67,72,72),(cx-4,cy-6,9,13))
            self.base.fill((135,132,117),(cx-5,cy-7,10,8))
            self.base.fill((185,170,133),(cx-4,cy-7,8,2))
