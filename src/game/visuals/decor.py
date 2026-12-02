"""Décor en pixel art. La géométrie et les collisions restent dans la grille de jeu."""
import math
import random
import zlib
from collections import OrderedDict
from functools import lru_cache

import pygame as pg

from game.ui.ecrans import texte as texte_surface
from game.visuals.objets_visuels import sprites_objets


T = 32                       # pixels d'art par case
BLOC = 8                     # cases par morceau de décor mis en cache
NOMS = (None, None, None, "grille", "lit", "fauteuil", "chariot", "casiers",
        "vanne", "lampe", "radio", "racines")
SECTEUR_UNIFORME = 3
SOLS = ((132, 124, 132), (123, 140, 132), (143, 128, 111), (184, 184, 184))
MURS = ((67, 55, 74), (53, 65, 69), (77, 59, 63), (66, 66, 66))
EMAIL = ((114, 94, 106), (84, 113, 109), (125, 97, 82), (105, 105, 105))


def nuance(c, ecart):
    return tuple(max(0, min(255, v + ecart)) for v in c)


def centrer(surface, image, centre):
    surface.blit(image, image.get_rect(center=(round(centre[0]), round(centre[1]))))


def poser_meuble(surface,zone,teinte,arrondi=3):
    pg.draw.rect(surface,(59,40,50),zone.move(3,4),border_radius=arrondi)
    pg.draw.rect(surface,nuance(teinte,-19),zone,border_radius=arrondi)
    dessus = zone.inflate(-6,-6).move(0,-1)
    pg.draw.rect(surface,teinte,dessus,border_radius=max(1,arrondi-1))
    pg.draw.line(surface,nuance(teinte,20),(dessus.left+2,dessus.top+1),(dessus.right-3,dessus.top+1))
    return dessus


def tuile_sol(secteur, variante):
    r = random.Random(901 * secteur + variante)
    base = nuance(SOLS[secteur], r.randint(-5, 5))
    img = pg.Surface((T, T))
    img.fill(base)
    # Joints fins de terrazzo, de céramique ou de grandes dalles de service.
    if secteur in (1,SECTEUR_UNIFORME):
        for x, y in ((0, 0), (16, 0), (0, 16), (16, 16)):
            c = nuance(base, r.randint(-5, 5))
            img.fill(c, (x, y, 16, 16))
            pg.draw.line(img, nuance(c, -24), (x, y), (x + 15, y))
            pg.draw.line(img, nuance(c, -19), (x, y), (x, y + 15))
            pg.draw.line(img, nuance(c, 9), (x + 1, y + 1), (x + 14, y + 1))
    else:
        pg.draw.line(img, nuance(base, -23), (0, 0), (31, 0))
        pg.draw.line(img, nuance(base, -17), (0, 0), (0, 31))
        pg.draw.line(img, nuance(base, 8), (2, 1), (29, 1))
    for _ in range(63):
        x, y = r.randrange(T), r.randrange(T)
        img.fill(nuance(base, r.choice((-11, -7, -4, 4, 8, 12))), (x, y, r.choice((1,1,2,3)), 1))
    if variante % 4 == 1:
        x, y = r.randint(5, 22), r.randint(2, 14)
        points = [(x,y), (x+2,y+2), (x+2,y+5), (x+5,y+7), (x+4,y+11)]
        pg.draw.lines(img, nuance(base, 12), False, [(a+1,b) for a,b in points])
        pg.draw.lines(img, nuance(base, -29), False, points)
        pg.draw.lines(img, nuance(base, -19), False, [(x+2,y+5), (x-1,y+7), (x-4,y+7)])
    return img


def tuile_mur(secteur, variante):
    r = random.Random(500 + 337 * secteur + variante)
    c = nuance(MURS[secteur], r.randint(-3,3))
    img = pg.Surface((T,T))
    img.fill(c)
    for _ in range(45):
        x, y = r.randrange(T), r.randrange(T)
        img.fill(nuance(c, r.choice((-8,-5,3,7))), (x,y,r.randint(1,4),r.choice((1,1,2))))
    if variante % 3 == 0:
        # Enduit écaillé, quelques briques anciennes visibles sous la peinture.
        x, y = r.randint(0,11), r.randint(4,15)
        for rang in range(3):
            for col in range(r.randint(1,3)):
                rx, ry = x + col*8 - (rang % 2)*3, y + rang*4
                pg.draw.rect(img, nuance(c,-16), (rx,ry,8,4))
                pg.draw.rect(img, nuance(c,8+rang*2), (rx+1,ry,7,3))
                pg.draw.line(img, nuance(c,18), (rx+1,ry), (rx+4,ry))
    elif variante % 3 == 1:
        x, y = r.randint(3,14), r.randint(1,9)
        pg.draw.lines(img, nuance(c,-17), False, [(x,y),(x+3,y+3),(x+2,y+5),(x+7,y+9),(x+7,y+14)])
    return img


def traces_originales():
    traces = []
    for nom in ("sol", "sol2"):
        src = pg.transform.scale(pg.image.load(f"assets/images/textures/{nom}.png"), (128,128))
        for famille in ("taches","usure"):
            calque = pg.Surface(src.get_size(),pg.SRCALPHA)
            for y in range(128):
                for x in range(128):
                    r,g,b,_ = src.get_at((x,y))
                    if famille=="taches" and r>1.65*g and r>1.45*b:
                        calque.set_at((x,y),(min(110,r+14),39,50,175))
                    elif famille=="usure" and nom=="sol2" and r<200 and 8<r-b<90:
                        calque.set_at((x,y),(81,73,71,116))
                    elif famille=="usure" and nom=="sol" and r<64 and abs(r-g)<30:
                        calque.set_at((x,y),(52,47,55,120))
            for rect in pg.mask.from_surface(calque,60).get_bounding_rects():
                if rect.w*rect.h < 18:
                    continue
                image = calque.subsurface(rect)
                taille = min(23,max(rect.size))
                rapport = taille/max(rect.size)
                dimensions = (max(1,round(rect.w*rapport)),max(1,round(rect.h*rapport)))
                traces.append(pg.transform.scale(image,dimensions))
    return traces


def image_porte(ouverte):
    img = pg.Surface((T,T), pg.SRCALPHA)
    pg.draw.rect(img, (27,29,39), (1,1,30,30))
    pg.draw.rect(img, (111,128,121), (2,2,28,27), 2)
    pg.draw.rect(img, (46,45,56), (5,4,22,22))
    if ouverte:
        pg.draw.rect(img, (22,48,44), (6,6,20,20))
        for k in range(3):
            pg.draw.line(img,(45+k*10,82+k*8,71+k*7),(7,18+k*3),(24,18+k*3))
    else:
        for x in range(7,26,4):
            pg.draw.rect(img, (87,94,94), (x,5,2,20))
            pg.draw.line(img,(135,134,116),(x,6),(x,24))
        pg.draw.rect(img, (134,106,77), (5,14,22,3))
        pg.draw.rect(img, (46,40,47), (14,12,5,7))
        pg.draw.rect(img, (227,185,112), (15,14,3,3))
    pg.draw.rect(img,(41,48,52),(2,0,28,5))
    pg.draw.rect(img,(149,255,177) if ouverte else (235,169,96),(10,1,12,2))
    for x in (4,26):
        pg.draw.rect(img,(175,160,127),(x,3,2,2))
    return img


class Atlas:
    def __init__(self):
        self.images = {}
        self.charger_planche("assets/images/textures/objets_hopital.png", NOMS, 4, 3)
        self.images.update(sprites_objets())
        self.images["porte_fermee"] = image_porte(False)
        self.images["porte_ouverte"] = image_porte(True)
        self.sols = [[tuile_sol(s,v) for v in range(12)] for s in range(len(SOLS))]
        self.murs = [[tuile_mur(s,v) for v in range(12)] for s in range(len(MURS))]
        self.traces = traces_originales()
        self.personnages = self.creer_personnages()

    def charger_planche(self, chemin, noms, colonnes, lignes):
        planche = pg.image.load(chemin).convert_alpha()
        w,h = planche.get_size()
        for index, nom in enumerate(noms):
            if nom is None:
                continue
            col, row = index % colonnes, index // colonnes
            x0,y0 = col*w//colonnes, row*h//lignes
            cellule = planche.subsurface((x0,y0,(col+1)*w//colonnes-x0,(row+1)*h//lignes-y0))
            limites = cellule.get_bounding_rect(min_alpha=65)
            image = cellule.subsurface(limites)
            rapport = 72 / max(limites.size)
            self.images[nom] = pg.transform.smoothscale(image, (max(1,round(limites.w*rapport)),max(1,round(limites.h*rapport))))

    @lru_cache(maxsize=220)
    def sprite(self, nom, taille, rotation=0):
        image = self.images[nom]
        if rotation:
            image = pg.transform.rotate(image, rotation)
        facteur = taille / max(image.get_size())
        dimensions = (max(1,round(image.get_width()*facteur)), max(1,round(image.get_height()*facteur)))
        return pg.transform.smoothscale(image, dimensions) if taille < 72 else pg.transform.scale(image, dimensions)

    def creer_personnages(self):
        tete = pg.transform.scale(pg.image.load("assets/images/textures/personnage.png").convert_alpha(), (23,23))
        tete_agee = tete.copy()
        gris = {(149,125,63):(186,185,177), (113,92,47):(128,136,137), (71,55,29):(66,67,77)}
        for y in range(tete.get_height()):
            for x in range(tete.get_width()):
                couleur = tuple(tete.get_at((x,y))[:3])
                if couleur in gris:
                    tete_agee.set_at((x,y),gris[couleur])
        zombies = [pg.transform.scale(pg.image.load(f"assets/images/textures/{nom}.png").convert_alpha(), (31,31))
                   for nom in ("zombie","zombie2","zombie4")]
        frames = {"joueur":[], "joueur_age":[], "joueur_appartement":[], "ennemi":[], "traqueur":[]}
        for i, pas in enumerate((0,2,-2)):
            img = pg.Surface((40,40),pg.SRCALPHA)
            ombre, couture = (39,33,40),(106,127,120)
            for x,decal in ((13,pas),(23,-pas)):
                pg.draw.rect(img,ombre,(x,25+decal,6,10),border_radius=2)
                pg.draw.rect(img,(105,77,57),(x+1,29+decal,4,4))
            pg.draw.polygon(img,ombre,[(6,16),(13,12),(25,12),(33,17),(31,26),(25,31),(14,31),(7,26)])
            pg.draw.polygon(img,(62,81,84),[(7,17),(15,13),(25,14),(32,18),(29,25),(24,29),(15,29),(8,25)])
            pg.draw.lines(img,couture,False,[(8,20),(9,17),(14,15)])
            pg.draw.line(img,(152,116,76),(13,25),(24,29),2)
            domestique = img.copy()
            domestique.blit(tete,(8,6+i%2))
            frames["joueur_appartement"].append(domestique)
            pg.draw.rect(img,(156,114,75),(28,13,5,8),border_radius=2)
            pg.draw.rect(img,ombre,(28,7,5,9))
            pg.draw.rect(img,(169,156,127),(29,8,3,4))
            pg.draw.rect(img,(255,223,160),(28,7,5,2))
            age = img.copy()
            age.blit(tete_agee,(8,6+i%2))
            frames["joueur_age"].append(age)
            img.blit(tete,(8,6+i%2))
            frames["joueur"].append(img)
            z = pg.Surface((40,40),pg.SRCALPHA)
            for x,d in ((12,-pas),(22,pas)):
                pg.draw.rect(z,(42,40,50),(x,24+d,6,11),border_radius=2)
                pg.draw.line(z,(107,91,92),(x+1,32+d),(x+4,32+d))
            z.blit(zombies[i],(4,3))
            frames["ennemi"].append(z)
            traqueur = pg.Surface((40,40),pg.SRCALPHA)
            for ax,decal in ((8,pas),(27,-pas)):
                pg.draw.line(traqueur,(33,38,45),(ax+2,22),(ax,28+decal),5)
                pg.draw.line(traqueur,(91,104,103),(ax,24),(ax-1,27+decal),2)
            pg.draw.polygon(traqueur,(29,33,42),[(6,18),(13,13),(28,13),(34,21),(28,30),(13,32),(7,24)])
            pg.draw.polygon(traqueur,(56,66,71),[(8,19),(15,15),(30,17),(29,25),(12,28)])
            pg.draw.polygon(traqueur,(122,128,116),[(11,13),(14,6),(22,4),(29,10),(28,16),(20,22),(14,18)])
            pg.draw.polygon(traqueur,(171,176,151),[(14,11),(16,7),(23,7),(28,11),(25,15),(16,15)])
            pg.draw.line(traqueur,(33,39,45),(14,13),(26,13),4)
            pg.draw.line(traqueur,(211,149,109),(15,12),(18,12))
            pg.draw.line(traqueur,(211,149,109),(22,12),(25,12))
            pg.draw.line(traqueur,(92,100,95),(10,20),(15,24),2)
            frames["traqueur"].append(traqueur)
        return frames

    @lru_cache(maxsize=180)
    def acteur(self, nom, frame, taille, angle):
        image = pg.transform.scale(self.personnages[nom][frame], (taille,taille))
        return pg.transform.rotate(image, -angle-90)


def distance_mur(grille, position, dx, dy, portee):
    """Distance exacte jusqu'au premier mur sur un rayon exprimé en cases."""
    x,y = position
    cx,cy = math.floor(x),math.floor(y)
    sx,sy = 1 if dx >= 0 else -1, 1 if dy >= 0 else -1
    ix = 1 / abs(dx) if abs(dx)>1e-10 else math.inf
    iy = 1 / abs(dy) if abs(dy)>1e-10 else math.inf
    tx = ((cx+1-x) if sx>0 else (x-cx))*ix if math.isfinite(ix) else math.inf
    ty = ((cy+1-y) if sy>0 else (y-cy))*iy if math.isfinite(iy) else math.inf
    w,h = len(grille[0]),len(grille)
    while min(tx,ty) < portee:
        if tx < ty:
            d,tx,cx = tx,tx+ix,cx+sx
        else:
            d,ty,cy = ty,ty+iy,cy+sy
        if not (0 <= cx < w and 0 <= cy < h) or grille[cy][cx] == "#":
            return d
    return portee


class FondEnBlocs:
    def __init__(self, grille):
        self.largeur,self.hauteur = len(grille[0]),len(grille)
        self.base = pg.Surface((self.largeur*T,self.hauteur*T)).convert()
        self.cache = OrderedDict()
        self.taille = 0

    def dessiner(self, surface, camera, taille):
        if taille != self.taille:
            self.taille = taille
            self.cache.clear()
        surface.fill((19,17,26))
        cx,cy = (round(v) for v in camera)
        pas = BLOC*taille
        w,h = surface.get_size()
        capacite = max(24, min(64, 40_000_000 // (4*pas*pas)))
        for by in range(max(0,cy//pas),min((cy+h-1)//pas+1,math.ceil(self.hauteur/BLOC))):
            for bx in range(max(0,cx//pas),min((cx+w-1)//pas+1,math.ceil(self.largeur/BLOC))):
                cle = bx,by
                if cle in self.cache:
                    img = self.cache[cle]
                    self.cache.move_to_end(cle)
                else:
                    rect = pg.Rect(bx*BLOC*T,by*BLOC*T,BLOC*T,BLOC*T).clip(self.base.get_rect())
                    img = pg.transform.scale(self.base.subsurface(rect),(rect.w//T*taille,rect.h//T*taille))
                    self.cache[cle] = img
                    if len(self.cache) > capacite:
                        self.cache.popitem(last=False)
                surface.blit(img,(bx*pas-cx,by*pas-cy))


class DecorAvecToits(FondEnBlocs):
    def __init__(self,grille):
        super().__init__(grille)
        self.toits = {}
        self.toits_ecran = {}
        self.taille_toits = 0

    def dessiner_toits(self,surface,camera,taille,joueur):
        if self.taille_toits != taille:
            self.taille_toits = taille
            self.toits_ecran.clear()
        caches = []
        for batiment,img in self.toits.items():
            if batiment.contient(joueur) or any(math.dist(p,joueur)<2.8 for p in batiment.marquages("D")):
                continue
            caches.append(batiment)
            x = round(batiment.gauche*taille-camera[0])
            y = round(batiment.haut*taille-camera[1])
            w,h = (v*taille for v in batiment.dimensions)
            if not surface.get_rect().colliderect((x,y,w,h)):
                continue
            if batiment not in self.toits_ecran:
                self.toits_ecran[batiment] = pg.transform.scale(img,(w,h))
            surface.blit(self.toits_ecran[batiment],(x,y))
        return caches


class Decor(FondEnBlocs):
    def __init__(self,grille,atlas,portes=(),palette_uniforme=False):
        super().__init__(grille)
        self.portes = portes
        self.lampes = []
        self.plaques = []
        self.optique = [ligne.copy() for ligne in grille]
        self.objets = [(x,y,c) for y,row in enumerate(grille) for x,c in enumerate(row) if c in "SCPVRM"]
        murs = bytes(c == "#" for row in grille for c in row)
        r = random.Random(zlib.crc32(murs))
        palette = r.sample(range(3),3)
        coupe_x = r.randint(self.largeur*3//8,self.largeur*5//8)
        coupe_y = r.randint(self.hauteur//3,self.hauteur*2//3)
        verticale = r.choice((True,False))
        def aile(x,y):
            if palette_uniforme:
                return SECTEUR_UNIFORME
            principale,secondaire = (x<coupe_x,y<coupe_y) if verticale else (y<coupe_y,x<coupe_x)
            return palette[0 if principale else 1 if secondaire else 2]
        faces = []
        for y, row in enumerate(grille):
            for x, c in enumerate(row):
                s = aile(x,y)
                rect = pg.Rect(x*T,y*T,T,T)
                est_mur = c == "#"
                image = r.choice(atlas.murs[s] if est_mur else atlas.sols[s])
                self.base.blit(image,rect)
                adj = tuple(0 <= nx < self.largeur and 0 <= ny < self.hauteur and grille[ny][nx] != "#"
                            for nx,ny in ((x,y-1),(x+1,y),(x,y+1),(x-1,y)))
                if est_mur:
                    self.parement(rect, s, adj, r)
                    if (x,y) not in self.portes and adj[2] and 0 < x < self.largeur-1 and 0 < y < self.hauteur-1:
                        faces.append((x,y,s))
                else:
                    if r.random() < 0.080:
                        trace = r.choice(atlas.traces)
                        decal = (r.randint(1,T-trace.get_width()),r.randint(1,T-trace.get_height()))
                        self.base.blit(trace,(rect.x+decal[0],rect.y+decal[1]))
                    if adj[3] and aile(x-1,y) != s:
                        self.base.fill((75,70,70),(rect.x,rect.y,4,T))
                        self.base.fill((159,143,113),(rect.x+1,rect.y,1,T))
                        self.base.fill((203,178,132),(rect.x+1,rect.y+7,2,2))
                    if adj[0] and aile(x,y-1) != s:
                        self.base.fill((75,70,70),(rect.x,rect.y,T,4))
                        self.base.fill((159,143,113),(rect.x,rect.y+1,T,1))
                        self.base.fill((203,178,132),(rect.x+7,rect.y+1,2,2))
                    if c == " " and r.random() < 0.017:
                        centrer(self.base,atlas.sprite("grille",r.choice((15,18,22))),rect.center)
                    if c == " " and r.random() < 0.018:
                        a,b = rect.x+r.randint(7,21), rect.y+r.randint(8,21)
                        pg.draw.polygon(self.base,(162,153,131),[(a,b),(a+7,b-2),(a+9,b+3),(a+2,b+6)])
                        pg.draw.line(self.base,(106,102,93),(a+2,b+1),(a+5,b))
                    self.ombre_mur(rect, adj)
        self.canalisations(grille, r)
        self.amenager(grille, faces, atlas, r)

    def dessiner(self,surface,camera,taille):
        super().dessiner(surface,camera,taille)
        visible = surface.get_rect().inflate(taille,taille)
        for x,y,nom in self.plaques:
            centre = ((x+0.5)*taille-camera[0],(y+14.5/T)*taille-camera[1])
            if visible.collidepoint(centre):
                centrer(surface,texte_surface(nom,max(8,round(taille*12/T)),(221,209,181)),centre)

    def canalisations(self, grille, r):
        # Tronçons continus en cuivre sur les murs épais, joints et descentes compris.
        troncons = []
        for y in range(1,self.hauteur-1):
            debut = None
            for x in range(self.largeur+1):
                mur = x<self.largeur and grille[y][x]=="#" and grille[y-1][x]=="#"
                if mur and debut is None:
                    debut = x
                elif not mur and debut is not None:
                    voisin = any(abs(y-ly)<3 and debut<fin+1 and x>origine-1 for origine,fin,ly in troncons)
                    if x-debut >= 3 and not voisin and r.random()<0.34:
                        a = debut*T+r.randint(6,15)
                        b = min(x*T-5,a+r.randint(2,5)*T+r.randint(0,14))
                        troncons.append((a//T,b//T,y))
                        h = y*T+r.randint(6,16)
                        for offset,c in ((3,(40,36,45)),(0,(67,53,55)),(1,(151,114,90)),(2,(104,82,73))):
                            pg.draw.line(self.base,c,(a,h+offset),(b,h+offset))
                        for px in range(a+7,b-4,24):
                            self.base.fill((62,60,67),(px,h-1,4,6))
                            self.base.fill((150,144,133),(px+1,h-1,2,2))
                        pg.draw.line(self.base,(113,89,77),(b,h),(b,h+9),3)
                    debut = None

    def parement(self, rect, s, adj, r):
        x,y = rect.topleft
        metal = EMAIL[s]
        fonce = (38,38,38) if s==SECTEUR_UNIFORME else (39,36,47)
        if adj[0]:
            self.base.fill(fonce,(x,y,T,3))
            self.base.fill(nuance(metal,30),(x,y+2,T,2))
            self.base.fill(metal,(x,y+4,T,2))
        for present, xx in ((adj[1],x+T-5),(adj[3],x)):
            if present:
                self.base.fill(fonce,(xx,y,5,T))
                self.base.fill(metal,(xx+1,y,2,T))
                self.base.fill(nuance(metal,26),(xx+1,y+2,1,6))
        if adj[2]:
            self.base.fill(fonce,(x,y+T-13,T,13))
            self.base.fill(nuance(metal,36),(x,y+T-13,T,2))
            self.base.fill(nuance(metal,-18),(x,y+T-10,T,9))
            for col in (0,16):
                q = nuance(metal,r.randint(-6,7))
                self.base.fill(q,(x+col+1,y+T-10,15,5))
                self.base.fill(nuance(q,16),(x+col+2,y+T-10,11,1))
                self.base.fill(nuance(q,-20),(x+col+5,y+T-5,1,r.randint(1,4)))
            self.base.fill(nuance(metal,-39),(x,y+T-3,T,2))
            if r.random()<0.18:
                self.base.fill((132,111,85),(x+12,y+T-14,4,3))

    def ombre_mur(self, rect, adj):
        x,y = rect.topleft
        for index,ouvert in enumerate(adj):
            if ouvert:
                continue
            for n,teinte in enumerate((150,190,218,237)):
                bord = ((x,y+n,T,1),(x+T-1-n,y,1,T),(x,y+T-1-n,T,1),(x+n,y,1,T))[index]
                self.base.fill((teinte,teinte,teinte),bord,special_flags=pg.BLEND_RGB_MULT)

    def amenager(self, grille, faces, atlas, r):
        centre = (self.largeur//2,self.hauteur//2)
        r.shuffle(faces)
        faces.sort(key=lambda f: 0 if 2 < math.dist(f[:2],centre) < 5 else 1)
        occupe = set()
        points = []
        for x,y,s in faces:
            if any(math.dist((x,y),p)<7.1 for p in points):
                continue
            points.append((x,y))
            occupe.add((x,y))
            centrer(self.base,atlas.sprite("lampe",19),(x*T+T//2,(y+1)*T-10))
            self.lampes.append((x+0.5,y+1.03,0 if s==SECTEUR_UNIFORME else s))

        accessoires = ["lit","fauteuil","chariot","casiers","vanne","radio","racines"]
        r.shuffle(accessoires)
        poses = []
        for x,y,s in faces:
            if (x,y) in occupe or any(math.dist((x,y),p)<4.0 for p in poses):
                continue
            nom = accessoires[len(poses) % len(accessoires)]
            large = (nom in ("lit","casiers") and x+1 < self.largeur-1 and grille[y][x+1] == "#"
                     and grille[y+1][x+1] != "#" and (x+1,y) not in occupe and (x+1,y) not in self.portes)
            if nom == "lit" and not large:
                continue
            colonnes = range(x,x+(2 if large else 1))
            bas = nom in ("lit","chariot","fauteuil")
            if bas and any(grille[y-1][col] != "#" for col in colonnes):
                continue
            poses.append((x,y))
            occupe.add((x,y))
            if large:
                occupe.add((x+1,y))
            niche = pg.Rect(x*T+2,y*T+1,(2 if large else 1)*T-4,T-3)
            if bas:
                # L'alcôve donne sur le couloir. Le meuble occupe les cases solides
                # mais le faisceau peut en éclairer le dessus et le mur du fond.
                for col in colonnes:
                    self.optique[y][col] = " "
                    self.base.blit(r.choice(atlas.sols[s]),(col*T,y*T))
                    self.base.fill(nuance(EMAIL[s],-27),(col*T,y*T,T,4))
                    self.base.fill(nuance(EMAIL[s],18),(col*T,y*T,T,1))
                pg.draw.line(self.base,nuance(EMAIL[s],-21),niche.topleft,niche.bottomleft,2)
                pg.draw.line(self.base,nuance(EMAIL[s],-21),niche.topright,niche.bottomright,2)
                ombre = niche.inflate(-4,-7).move(1,3)
                pg.draw.ellipse(self.base,nuance(SOLS[s],-44),ombre)
            elif nom=="casiers":
                pg.draw.rect(self.base,nuance(EMAIL[s],-34),niche)
                pg.draw.rect(self.base,nuance(EMAIL[s],-52),niche,2)
                pg.draw.line(self.base,nuance(EMAIL[s],24),niche.bottomleft,niche.bottomright,2)
            taille = 55 if large and nom=="lit" else 28
            centrer(self.base,atlas.sprite(nom,taille,90 if nom=="lit" else 0),niche.center)

        panneaux = []
        for x,y,s in faces:
            if (x,y) in occupe or any(math.dist((x,y),p)<10.5 for p in panneaux):
                continue
            panneaux.append((x,y))
            nom = "TECH." if s==SECTEUR_UNIFORME else ("ARCH.", "SOINS", "TECH.")[s]
            rect = pg.Rect(x*T+2,y*T+8,28,13)
            pg.draw.rect(self.base,(38,39,47),rect.move(0,1))
            pg.draw.rect(self.base,nuance(EMAIL[s],-20),rect)
            pg.draw.rect(self.base,(162,149,126),rect,1)
            self.plaques.append((x,y,nom))

