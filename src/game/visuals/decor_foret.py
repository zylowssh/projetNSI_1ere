"""Le sous-bois, la Maison des Saules et le barrage de police."""
import math
import random

import pygame as pg

from game.visuals.decor import T, centrer, nuance, poser_meuble, distance_mur
from game.visuals.decor_jardin import DecorBatiments, PALETTES, SPRITES
from game.world.foret import CARDINALES, decaler
from game.visuals.reperes_foret import policier, repere, toile_toit, voiture_police


def sapin(variante):
    img = pg.Surface((72,72),pg.SRCALPHA)
    r = random.Random(814+variante)
    centre = (35,34)
    palette = ((29,42,47),(37,65,66),(49,83,77),(70,104,90))
    for rognage,c in zip((1,0.78,0.58,0.36),palette):
        points = []
        for i in range(32):
            a = math.tau*i/32+variante*0.14
            d = (r.randint(24,33) if i%2==0 else r.randint(17,25))*rognage
            points.append((round(centre[0]+d*math.cos(a)),round(centre[1]+d*math.sin(a))))
        pg.draw.polygon(img,c,points)
        for i in range(0,32,4):
            x,y = points[i]
            pg.draw.line(img,nuance(c,13),((x+centre[0])//2,(y+centre[1])//2),(x,y))
    pg.draw.line(img,(121,114,83),(35,32),(35,37),2)
    return img


def silhouettes_habitant():
    frames = []
    for pas in (0,2,-2):
        image = pg.Surface((40,40),pg.SRCALPHA)
        for x,delta in ((12,pas),(22,-pas)):
            pg.draw.rect(image,(48,39,42),(x,22+delta,7,13),border_radius=2)
            image.fill((87,70,65),(x+1,31+delta,5,2))
        pg.draw.polygon(image,(46,32,35),((5,17),(11,12),(27,12),(34,16),(32,26),
                                          (26,32),(13,31),(8,25)))
        pg.draw.polygon(image,(116,66,52),((8,17),(13,13),(26,13),(32,17),(29,24),
                                           (24,29),(13,29),(11,24)))
        pg.draw.line(image,(185,128,87),(19,16),(19,29),2)
        pg.draw.ellipse(image,(160,116,88),(13,8,13,12))
        pg.draw.rect(image,(88,81,69),(10,11,19,4),border_radius=1)
        pg.draw.ellipse(image,(107,109,92),(13,6,13,8))
        pg.draw.rect(image,(63,52,48),(29,9,6,11),border_radius=1)
        image.fill((235,193,122),(30,10,4,4))
        frames.append(image)
    return frames


class DecorForet(DecorBatiments):
    def __init__(self,foret,atlas,sentiers_complets=False):
        super().__init__(foret.grille)
        self.optique = foret.grille
        self.objets = [(x,y,c) for (x,y),c in foret.objets.items()]
        self.feuillages = {}
        self.gyrophares = []
        self.policiers = foret.policiers
        self.axe_patrouille = math.degrees(math.atan2(foret.direction_police[1],foret.direction_police[0]))
        self.angles_police = [self.axe_patrouille]*len(self.policiers)
        self.dernier_regard = None
        atlas.personnages["policier"] = [policier()]
        if "arbre" not in atlas.images:
            atlas.charger_planche("assets/images/textures/jardin.png",SPRITES,3,2)
        if "sapin0" not in atlas.images:
            atlas.images.update({f"sapin{i}":sapin(i) for i in range(3)})
            atlas.personnages["habitant"] = silhouettes_habitant()
        r = random.Random(foret.graine)
        self.sol(r)
        self.mares(foret,r)
        self.traces(foret,sentiers_complets,r)
        self.chaussee(foret,r)
        for (x,y),large in sorted(foret.arbres.items(),key=lambda entree:entree[0][1]):
            cx,cy = x*T+T//2,y*T+T//2
            pg.draw.ellipse(self.base,(44,57,52),(cx-11,cy-5,33,24))
            self.base.fill((130,106,79),(cx-2,cy+3,4,13))
            nom = r.choice(("arbre","fruitier")) if large else f"sapin{r.randrange(3)}"
            sprite = atlas.sprite(nom,r.choice((41,47,54,62)),r.choice((0,90,180,270)))
            centrer(self.base,sprite,(cx,cy-5))
        for x,y in sorted(foret.buissons):
            self.feuillages[x,y] = rotation = r.choice((0,90,180,270))
            centrer(self.base,atlas.sprite("buisson",35,rotation),((x+0.5)*T,(y+0.5)*T))

        self.reperes(foret)
        for abri in foret.abris:
            self.abri(abri,atlas,r)
        self.maison(foret.maison,atlas,r)
        self.limites(foret)

    def sol(self,r):
        w,h = self.base.get_size()
        grain = pg.Surface((self.largeur*2,self.hauteur*2))
        for y in range(grain.get_height()):
            for x in range(grain.get_width()):
                ecart = round(7*math.cos(x/11+y/15)+6*math.sin(y/7-x/10)+r.randrange(-4,5))
                grain.set_at((x,y),nuance((81,97,81),ecart))
        pg.transform.smoothscale(grain,(w,h),self.base)
        for _ in range(self.largeur*self.hauteur*7):
            x,y = r.randrange(w),r.randrange(h)
            couleur = nuance(self.base.get_at((x,y))[:3],r.choice((-14,-9,8,16)))
            pg.draw.line(self.base,couleur,(x,y),(x+r.choice((-2,1,3)),y-r.randint(1,4)))

    def mares(self,foret,r):
        for x,y in sorted(foret.eau):
            rect = pg.Rect(x*T,y*T,T,T)
            c = nuance((47,78,83),r.randrange(-5,6))
            self.base.fill(c,rect)
            for _ in range(8):
                px,py = rect.x+r.randrange(0,T-6),rect.y+r.randrange(T)
                pg.draw.line(self.base,nuance(c,r.randint(-13,16)),(px,py),(px+r.randint(2,6),py))
            for dx,dy in CARDINALES:
                if (x+dx,y+dy) not in foret.eau:
                    bx,by = rect.centerx+dx*(T//2-3),rect.centery+dy*(T//2-3)
                    for _ in range(5):
                        t = r.randrange(-14,14)
                        pg.draw.ellipse(self.base,nuance((83,105,76),r.randint(-10,14)),
                                        (bx-dy*t-3,by+dx*t-2,r.randint(4,10),4))

    def traces(self,foret,completes,r):
        empreintes = {}
        for i,chemin in enumerate((*foret.chemins,foret.acces)):
            for pas,pos in enumerate(chemin):
                if completes or pas%17<3 or len(chemin)-pas<=3:
                    empreintes[pos] = max(empreintes.get(pos,0),92 if completes else 65 if i<2 else 48)
        for (x,y),densite in empreintes.items():
            cx,cy = (x+0.5)*T,(y+0.5)*T
            for _ in range(densite):
                angle = r.random()*math.tau
                distance = r.random()**0.7*T*.8
                px,py = round(cx+math.cos(angle)*distance),round(cy+math.sin(angle)*distance)
                couleur = nuance((132,113,87),r.randint(-18,24))
                pg.draw.line(self.base,couleur,(px,py),(px+r.randint(1,4),py))

    def chaussee(self,foret,r):
        d = foret.direction_police
        for i,pos in enumerate(foret.route[:10]):
            for c in range(-4,5):
                x,y = decaler(pos,d,0,c)
                case = pg.Rect(x*T,y*T,T,T)
                couleur = nuance((101,101,96),r.randint(-4,4))
                if i<8 and abs(c)<4:
                    self.base.fill(couleur,case)
                for _ in range(40 if i<8 else 23):
                    px,py = case.x+r.randrange(T),case.y+r.randrange(T)
                    self.base.fill(nuance(couleur,r.randint(-14,15)),(px,py,3,2))
                if c==0 and i%3!=2 and i<8:
                    trait = pg.Rect(0,0, (T if d[0] else 3), (T if d[1] else 3))
                    trait.center = case.center
                    self.base.fill((153,141,108),trait)

    def reperes(self,foret):
        for nom,(x,y) in foret.reperes.items():
            centrer(self.base,repere(nom),((x+.5)*T,(y+.5)*T-(14 if nom=="ruine" else 4)))
            if nom in ("borne","ruine"):
                self.lampes.append((x+.5,y+(1.45 if nom=="ruine" else .5),0))

    def abri(self,batiment,atlas,r):
        self.construction(batiment,atlas,r)
        sol,mur,toit,accent = PALETTES[batiment.nom]
        toile_toit(self.toits[batiment],toit,batiment.nom=="Serre")
        x,y = batiment.marquages("G")[0]
        tapis = pg.Rect(x*T+1,y*T+1,T-2,T-2)
        self.base.fill(nuance(sol,-11),tapis)
        pg.draw.rect(self.base,nuance(accent,-16),tapis.inflate(-5,-6),1)
        for dy in (7,13,20):
            pg.draw.line(self.base,nuance(sol,8),(tapis.x+5,tapis.y+dy),(tapis.right-6,tapis.y+dy))

        for x,y in batiment.marquages("D"):
            cx,cy = (x+.5)*T,(y+.5)*T
            lx,ly = batiment.gauche,batiment.haut
            w,h = batiment.dimensions
            dx = -1 if x==lx else int(x==lx+w-1)
            dy = -1 if y==ly else int(y==ly+h-1)
            marche = pg.Rect(0,0,36 if dy else 17,17 if dy else 36)
            marche.center = (cx+23*dx,cy+23*dy)
            pg.draw.rect(self.base,nuance(mur,-24),marche.move(2,3),border_radius=2)
            pg.draw.rect(self.base,nuance(accent,-13),marche,border_radius=2)
            for d in (-4,1,6):
                a,b = (marche.left+3,marche.centery+d),(marche.right-4,marche.centery+d)
                if dx:
                    a,b = (marche.centerx+d,marche.top+3),(marche.centerx+d,marche.bottom-4)
                pg.draw.line(self.base,nuance(mur,-11),a,b)
            for u in (-12,12):
                px,py = cx+u*dy,cy+u*dx
                pg.draw.rect(self.base,nuance(mur,-22),(px-3,py-3,6,6),border_radius=1)
                pg.draw.line(self.base,nuance(accent,22),(px-2,py-2),(px+2,py-2))

    def meuble(self,nom,rect,accent,atlas,r):
        if nom=="Serre":
            super().meuble(nom,rect,accent,atlas,r)
            return
        zone = rect.inflate(-5,-4)
        if nom=="Infirmerie":
            lit = poser_meuble(self.base,zone,(120,128,124),4)
            pg.draw.rect(self.base,(184,185,163),lit.inflate(-3,-3),border_radius=2)
            pg.draw.rect(self.base,(214,205,167),(lit.x+1,lit.y+2,lit.w-3,6),border_radius=2)
            pg.draw.rect(self.base,(105,130,122),(lit.x+1,lit.y+10,lit.w-2,lit.h-10),border_radius=2)
            return
        bois = (130,97,75) if nom in ("Remise","Pavillon") else (101,111,111)
        dessus = poser_meuble(self.base,zone,bois)
        if nom=="Remise":
            for y in range(dessus.top+4,dessus.bottom-2,5):
                pg.draw.line(self.base,nuance(bois,-23),(dessus.x,y),(dessus.right-1,y))
            pg.draw.line(self.base,nuance(bois,17),dessus.bottomleft,dessus.topright,3)
        elif nom=="Atelier":
            pg.draw.rect(self.base,(65,79,91),(dessus.x+1,dessus.y+4,8,8),border_radius=2)
            pg.draw.line(self.base,(185,181,151),(dessus.x+10,dessus.y+5),(dessus.right-1,dessus.bottom-4),2)
            pg.draw.line(self.base,(153,111,82),(dessus.x+4,dessus.bottom-4),(dessus.x+9,dessus.bottom-5),2)
        else:
            pg.draw.rect(self.base,(117,113,101),dessus.inflate(-6,-5),border_radius=2)
            pg.draw.line(self.base,(163,144,116),(dessus.centerx,dessus.top+4),(dessus.centerx,dessus.bottom-4))

    def maison(self,batiment,atlas,r):
        for x,y,signe in batiment.cases():
            rect = pg.Rect(x*T,y*T,T,T)
            aile = x-batiment.gauche
            piece = y-batiment.haut
            if aile<10:
                parquet = (128,103,82) if piece<14 else (116,95,75)
            elif aile>22:
                parquet = (122,108,92) if piece<8 else (110,87,76)
            else:
                parquet = (135,111,91)
            sol = nuance(parquet,r.randint(-7,7))
            self.base.fill(sol,rect)
            for j in (0,8,16,24):
                self.base.fill(nuance(sol,-24),(rect.x,rect.y+j,T,1))
                self.base.fill(nuance(sol,13),(rect.x+1,rect.y+j+1,T-1,1))
            if signe=="#":
                self.base.fill((55,62,68),rect)
                pg.draw.rect(self.base,(106,106,99),rect.inflate(-2,-3),2)
                if y in (batiment.haut,batiment.haut+batiment.dimensions[1]-1) and x%3==1:
                    self.base.fill((39,63,77),(rect.x+7,rect.y+8,18,15))
                    pg.draw.rect(self.base,(95,132,154),(rect.x+7,rect.y+8,18,15),2)
                    pg.draw.line(self.base,(56,85,108),(rect.x+16,rect.y+9),(rect.x+16,rect.y+21),2)
            elif signe=="o":
                mobilier = ("lit" if piece<7 else "casiers" if piece<14 else "fauteuil") if aile<10 else (
                    "fauteuil" if aile<=22 else "lit" if piece<8 else "casiers")
                ombre = rect.inflate(-5,-6)
                pg.draw.rect(self.base,(72,57,54),ombre.move(2,3),border_radius=4)
                centrer(self.base,atlas.sprite(mobilier,27),rect.center)
            elif signe=="W":
                pg.draw.rect(self.base,(73,53,48),rect.inflate(-1,-5),border_radius=2)
                pg.draw.rect(self.base,(138,101,77),rect.inflate(-5,-9),2,border_radius=1)
                pg.draw.line(self.base,(90,61,50),rect.midtop,rect.midbottom,2)
                self.base.fill((224,176,115),(rect.x+11,rect.y+16,3,2))
                self.base.fill((224,176,115),(rect.x+18,rect.y+16,3,2))
            elif signe=="L":
                pg.draw.circle(self.base,(117,88,70),rect.center,7)
                pg.draw.circle(self.base,(209,165,109),rect.center,4)
                self.lampes.append((x+0.5,y+0.5,0))
            elif signe in "NH":
                pg.draw.rect(self.base,(89,72,64),rect.inflate(-3,-8),border_radius=2)
                pg.draw.rect(self.base,(157,123,90),rect.inflate(-5,-10),1,border_radius=2)
            elif signe=="D":
                seuil = (rect.x+3,rect.y+T//2-3,T-6,7)
                if x in (batiment.gauche,batiment.gauche+batiment.dimensions[0]-1):
                    seuil = (rect.x+T//2-3,rect.y+3,7,T-6)
                self.base.fill((87,108,119),seuil)
                self.lampes.append((x+0.5,y+0.5,0))

        x,y = batiment.entree
        self.lampes.extend(((x+0.55,y+1.55,0),(x-0.44,y+1.30,0)))
        for nx,ny in batiment.marquages("N"):
            self.lampes.append((nx+1.1,ny+0.8,0))
        w,h = (v*T for v in batiment.dimensions)
        toit = pg.Surface((w,h)).convert()
        toit.fill((31,42,53))
        for y in range(5,h-5,10):
            couleur = (70,93,110) if y<h//2 else (55,73,93)
            toit.fill(nuance(couleur,r.randint(-6,5)),(5,y,w-10,9))
            for x in range(7+(y%4)*4,w-8,21):
                toit.fill(nuance(couleur,-15),(x,y,1,9))
                toit.fill(nuance(couleur,10),(x+1,y+1,9,1))
        toit.fill((104,124,129),(5,h//2,w-10,4))
        pg.draw.rect(toit,(121,99,84),(w*0.72,h*0.29,46,32))
        pg.draw.rect(toit,(53,51,54),(w*0.72+4,h*0.29+3,36,7))
        pg.draw.rect(toit,(83,109,127),toit.get_rect().inflate(-6,-6),2)
        toile_toit(toit,(68,91,113))
        self.toits[batiment] = toit

    def limites(self,foret):
        bords = [(x,y,False) for y in (0,foret.hauteur-1) for x in range(foret.largeur)]
        bords += [(x,y,True) for x in (0,foret.largeur-1) for y in range(foret.hauteur)]
        for x,y,vertical in bords:
            if (x,y) in foret.passages:
                continue
            poteau = pg.Rect(0,0,10 if vertical else T,T if vertical else 10)
            poteau.center = ((x+0.5)*T,(y+0.5)*T)
            pg.draw.rect(self.base,(48,61,60),poteau)
            pg.draw.rect(self.base,(103,107,92),poteau,2)
        for bord,direction in ((foret.retour,foret.direction_retour),(foret.sortie,foret.direction_police)):
            for c in (-2,2):
                x,y = decaler(bord,direction,1,c)
                self.lampes.append((x+0.5,y+0.5,1))

        voiture = voiture_police()
        if foret.direction_police[1]:
            voiture = pg.transform.rotate(voiture,90)
        for i,((x,y),c) in enumerate(zip(foret.voitures,(-2,2))):
            centrer(self.base,pg.transform.rotate(voiture,180) if i else voiture,((x+0.5)*T,(y+0.5)*T))
            self.gyrophares.append(((x,y),decaler((x,y),foret.direction_police,2)))
            for profondeur in (2,7,9):
                tx,ty = decaler(foret.sortie,foret.direction_police,profondeur,c+c//2)
                bx,by = (tx+.5)*T,(ty+.5)*T
                pg.draw.rect(self.base,(58,57,53),(bx-8,by+4,16,5),border_radius=2)
                pg.draw.polygon(self.base,(191,109,68),((bx-6,by+4),(bx-2,by-9),(bx+2,by-9),(bx+7,by+4)))
                pg.draw.line(self.base,(227,191,135),(bx-4,by),(bx+5,by),2)

    def regards_police(self,joueur,instant):
        pas = 1 if self.dernier_regard is None else min(12,max(0,instant-self.dernier_regard))
        self.dernier_regard = instant
        poses = []
        veille = (-32,18,0,42,-8)
        for i,(x,y) in enumerate(self.policiers):
            dx,dy = joueur[0]-x,joueur[1]-y
            distance = math.hypot(dx,dy)
            if distance>23:
                continue
            vers_joueur = (0.001<distance<8 and
                           distance_mur(self.optique,(x+.5,y+.5),dx/distance,dy/distance,distance)>=distance)
            cible = (math.degrees(math.atan2(dy,dx)) if vers_joueur else
                     self.axe_patrouille+veille[(instant//(173+i*31)+i*2)%len(veille)])
            ecart = (cible-self.angles_police[i]+180)%360-180
            limite = pas*(3.3 if vers_joueur else 1.05)
            self.angles_police[i] = (self.angles_police[i]+max(-limite,min(limite,ecart)))%360
            poses.append(((x,y),self.angles_police[i]))
        return poses

    def dessiner_gyrophares(self,surface,projeter,taille,instant,visible):
        for i,(pos,approche) in enumerate(self.gyrophares):
            x,y = projeter(*pos)
            if not surface.get_rect().collidepoint(x,y) or not visible(approche):
                continue
            actif = (instant//29+i)%2
            c = (245,159,124) if actif else (169,222,247)
            pg.draw.circle(surface,c,(x,y),max(3,taille//10))
