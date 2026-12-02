"""Habillage des écrans intermédiaires et des menus en jeu."""
import random
from functools import lru_cache

import pygame as pg

from game.systems.langues import secondes, t
from game.visuals.typographie import PoliceGriffee


CLAIR = (241,229,213)
DISCRET = (194,177,184)
ACCENT = (222,184,135)
VERT = (168,203,181)
FOND = (29,22,35)
LIGNE = (97,75,99)
TUILE = (42,31,48)
CREUX = (32,25,38)


@lru_cache(maxsize=2)
def curseur(visee):
    image = pg.Surface((32,32),pg.SRCALPHA)
    ombre,ivoire = (27,19,34),(236,219,183)
    if visee:
        centre = (15,15)
        pg.draw.circle(image,ombre,centre,9,3)
        pg.draw.circle(image,(164,128,177),centre,8,1)
        branches = (((15,2),(15,8)),((15,22),(15,28)),((2,15),(8,15)),((22,15),(28,15)))
        for a,b in branches:
            pg.draw.line(image,ombre,a,b,4)
            pg.draw.line(image,ivoire,a,b,2)
        pg.draw.circle(image,ombre,centre,3)
        pg.draw.circle(image,ivoire,centre,1)
    else:
        centre = (3,3)
        pointe = (centre,(5,24),(11,18),(16,25),(20,22),(15,15),(23,14))
        pg.draw.polygon(image,ombre,pointe)
        pg.draw.polygon(image,ivoire,pointe,2)
        pg.draw.line(image,(176,137,198),(6,8),(16,13))
    return pg.cursors.Cursor(centre,image)


def installer_curseur(visee=False):
    try:
        pg.mouse.set_cursor(curseur(visee))
    except pg.error:
        # Le pilote vidéo sans fenêtre fournit seulement son curseur par défaut.
        pass


@lru_cache(maxsize=96)
def _police(chemin,taille,serif):
    if chemin=="assets/fonts/HelpMe.ttf":
        return PoliceGriffee(taille)
    if chemin:
        return pg.font.Font(chemin,taille)
    return pg.font.SysFont("georgia" if serif else "segoeui",taille)


def police(chemin,taille,serif=False,libelle=""):
    return _police(chemin,taille,serif)


@lru_cache(maxsize=220)
def _rendu(chaine,taille,teinte,titre,serif):
    chemin = "assets/fonts/HelpMe.ttf" if titre else None
    return _police(chemin,taille,serif).render(chaine,True,teinte)


def texte(chaine,taille,teinte,titre=False,serif=False):
    return _rendu(t(chaine),taille,teinte,titre,serif)


@lru_cache(maxsize=210)
def _texte_ajuste(chaine,taille,teinte,titre,serif,largeur,hauteur):
    def mesure(taille):
        image = _rendu(chaine,taille,teinte,titre,serif)
        # Dans une case on aligne l’encre, en gardant le cadre libre autour.
        if hauteur is not None:
            visible = image.get_bounding_rect()
            if visible.w and visible.h:
                image = image.subsurface(visible)
        facteur = min(1,largeur/max(1,image.get_width()) if largeur is not None else 1,
                      hauteur/max(1,image.get_height()) if hauteur is not None else 1)
        return image,facteur

    image,facteur = mesure(taille)
    if facteur<1:
        image,facteur = mesure(max(1,int(taille*facteur)))
    if facteur<1:
        image = pg.transform.smoothscale(image,tuple(max(1,int(d*facteur)) for d in image.get_size()))
    return image


def texte_ajuste(chaine,taille,teinte,largeur=None,hauteur=None,titre=False,serif=False):
    return _texte_ajuste(t(chaine),taille,teinte,titre,serif,largeur,hauteur)


def poser_texte(surface,zone,chaine,taille,teinte,ancre="center"):
    image = texte_ajuste(chaine,taille,teinte,zone.w,zone.h)
    rect = image.get_rect(**{ancre:getattr(zone,ancre)})
    surface.blit(image,rect)
    return rect


def lignes(chaine,fonte,largeur):
    ligne = ""
    for mot in chaine.split():
        ensemble = f"{ligne} {mot}".strip()
        if ligne and fonte.size(ensemble)[0]>largeur:
            yield ligne
            ligne = mot
        else:
            ligne = ensemble
    if ligne:
        yield ligne


@lru_cache(maxsize=36)
def composer_paragraphes(paragraphes,taille,largeur,hauteur):
    for corps in range(taille,0,-1):
        fonte = police(None,corps,serif=True)
        groupes = tuple(tuple(lignes(p,fonte,largeur)) for p in paragraphes)
        hauteur_ligne = fonte.get_height()
        interligne = max(fonte.get_linesize(),hauteur_ligne)+max(1,corps//10)
        espace = max(1,corps//3)
        y = 0
        lignes_placees = []
        for groupe in groupes:
            for ligne in groupe:
                lignes_placees.append((ligne,y))
                y += interligne
            y += espace
        bas = lignes_placees[-1][1]+hauteur_ligne if lignes_placees else 0
        if bas<=hauteur and all(fonte.size(p)[0]<=largeur for p,_ in lignes_placees):
            return corps,tuple(lignes_placees)
    return 1,()


@lru_cache(maxsize=3)
def voile_noir(taille):
    return pg.Surface(taille)


def assombrir(surface,alpha):
    noir = voile_noir(surface.get_size())
    noir.set_alpha(max(0,min(255,round(alpha))))
    surface.blit(noir,(0,0))


class Fond:
    def __init__(self,image,teinte=(14,9,24),opacite=142):
        self.image = image.convert()
        self.teinte = teinte
        self.opacite = opacite
        self.dernier = None

    def dessiner(self,surface):
        w,h = surface.get_size()
        if self.dernier != (w,h):
            self.dernier = w,h
            iw,ih = self.image.get_size()
            rapport = max(w/iw,h/ih)
            img = pg.transform.scale(self.image,(round(iw*rapport),round(ih*rapport)))
            self.fixe = pg.Surface((w,h)).convert()
            self.fixe.blit(img,img.get_rect(center=(w//2,h//2)))
            voile = pg.Surface((42,24),pg.SRCALPHA)
            for y in range(24):
                for x in range(42):
                    distance = min(1,((x-22)/24)**2+((y-10)/17)**2)
                    voile.set_at((x,y),(*self.teinte,min(255,round(self.opacite+57*distance))))
            self.fixe.blit(pg.transform.smoothscale(voile,(w,h)),(0,0))
        surface.blit(self.fixe,(0,0))


def fond_parametres(taille):
    w,h = taille
    image = pg.Surface(taille).convert()
    for i in range(1,6):
        plan = pg.image.load(f"assets/images/textures/background_{i}.png")
        image.blit(pg.transform.scale(plan,(round(w*1.20),round(h*1.15))),
                   (-round(w*0.09),-round(h*0.04)))
    return Fond(image,opacite=62)


@lru_cache(maxsize=18)
def matiere(taille,teinte,relief):
    """Grain et lueur peints une fois par dimension d’interface."""
    w,h = taille
    essai = pg.Surface((min(w,160),min(h,100)))
    hasard = random.Random(114)
    ew,eh = essai.get_size()
    for y in range(eh):
        for x in range(ew):
            lumiere = relief*max(0,1-((x/ew-.21)*1.05)**2-(y/eh*1.04)**2)
            ecart = round(lumiere+hasard.choice((-3,-1,0,1,3)))
            essai.set_at((x,y),tuple(max(0,min(255,v+ecart)) for v in teinte))
    return pg.transform.scale(essai,taille)


def ancrages(rect,coin):
    x,y,w,h = rect
    return ((x+coin,y),(x+w-coin-1,y),(x+w-1,y+coin),(x+w-1,y+h-coin-1),
            (x+w-coin-1,y+h-1),(x+coin,y+h-1),(x,y+h-coin-1),(x,y+coin))


@lru_cache(maxsize=40)
def plaque_bouton(taille,actif,primaire,disponible,avec_losange=True):
    contour = ACCENT if actif else (127,92,114) if primaire else LIGNE
    couleur = (67,41,74) if actif else (49,27,61) if primaire else TUILE if disponible else CREUX
    w,h = taille
    coin = min(9,max(3,h//7),w//5,h//4)
    piece = pg.Surface(taille,pg.SRCALPHA)
    forme = ancrages(piece.get_rect(),coin)
    pg.draw.polygon(piece,"white",forme)
    piece.blit(matiere(taille,couleur,13 if actif else 7),(0,0),special_flags=pg.BLEND_RGBA_MULT)
    pg.draw.lines(piece,contour,True,forme)
    pg.draw.line(piece,(93,67,90),(coin+3,3),(max(coin+3,w-coin-6),3))
    if avec_losange and (actif or primaire):
        chevron = max(3,h//8)
        pg.draw.polygon(piece,ACCENT if actif else (166,128,122),
                        ((8,h//2),(8+chevron,h//2-chevron),(8+chevron*2,h//2),(8+chevron,h//2+chevron)))
    return piece


def bouton_principal(surface,rect,nom,taille,actif,primaire):
    surface.blit(plaque_bouton(rect.size,actif,primaire,True),rect)
    image = texte_ajuste(nom,taille,CLAIR if actif else (222,205,204),rect.w-38,rect.h-10,titre=True)
    surface.blit(image,image.get_rect(center=rect.center))


class Cadre:
    def __init__(self,surface,w,h):
        self.surface = surface
        sw,sh = surface.get_size()
        self.u = min((sw-32)/w,(sh-28)/h,1.5)
        self.x = (sw-w*self.u)/2
        self.y = (sh-h*self.u)/2

    def pixel(self,n):
        return round(n*self.u)

    def rect(self,x,y,w,h):
        return pg.Rect(round(self.x+x*self.u),round(self.y+y*self.u),
                       max(1,self.pixel(w)),max(1,self.pixel(h)))

    def texte(self,chaine,x,y,taille=25,teinte=CLAIR,ancre="topleft",titre=False,serif=False,
              limite=None,hauteur=None):
        taille_pixels = max(13,self.pixel(taille))
        rendu = texte_ajuste(chaine,taille_pixels,teinte,
                             None if limite is None else max(1,self.pixel(limite)),
                             None if hauteur is None else max(1,self.pixel(hauteur)),titre,serif)
        rect = rendu.get_rect()
        setattr(rect,ancre,self.rect(x,y,1,1).topleft)
        self.surface.blit(rendu,rect)
        return rect

    def paragraphes(self,paragraphes,x,y,w,h,taille,teinte,centre=False,opacite=255):
        zone = self.rect(x,y,w,h)
        corps,lignes_placees = composer_paragraphes(tuple(t(p) for p in paragraphes),
                                                    max(1,self.pixel(taille)),zone.w,zone.h)
        for ligne,decalage in lignes_placees:
            image = _rendu(ligne,corps,teinte,False,True)
            if opacite<255:
                image = image.copy()
                image.set_alpha(opacite)
            px = zone.centerx-image.get_width()//2 if centre else zone.left
            self.surface.blit(image,(px,zone.top+decalage))

    def panneau(self,x,y,w,h):
        rect = self.rect(x,y,w,h)
        pg.draw.rect(self.surface,(10,7,18),rect.move(0,5),border_radius=3)
        self.surface.blit(matiere(rect.size,FOND,14),rect)
        pg.draw.rect(self.surface,LIGNE,rect,1)
        pg.draw.rect(self.surface,(56,41,59),rect.inflate(-8,-8),1)
        a = max(7,self.pixel(16))
        for px,py,dx,dy in ((rect.left+1,rect.top+1,1,1),(rect.right-2,rect.top+1,-1,1),
                            (rect.left+1,rect.bottom-2,1,-1),(rect.right-2,rect.bottom-2,-1,-1)):
            pg.draw.lines(self.surface,ACCENT,False,[(px+dx*a,py),(px,py),(px,py+dy*a)])
            pg.draw.circle(self.surface,(163,125,111),(px+dx*5,py+dy*5),1)
        return rect

    def bouton(self,nom,x,y,w,h,actif=False,primaire=False,disponible=True,centre=False,griffe=True,
               reserve_droite=0):
        rect = self.rect(x,y,w,h)
        survol = disponible and (actif or rect.collidepoint(pg.mouse.get_pos()))
        self.surface.blit(plaque_bouton(rect.size,survol,primaire and disponible,disponible),rect)
        fg = CLAIR if disponible else (156,140,151)
        taille = min(25,h*.55) if griffe else 23
        if centre:
            self.texte(nom,x+w/2,y+h/2,taille,fg,"center",titre=griffe,limite=w-32,hauteur=h-10)
        else:
            self.texte(nom,x+30,y+h/2,taille,fg,"midleft",titre=griffe,
                       limite=w-46-reserve_droite,hauteur=h-10)
        return rect


def interlude(surface,fond,rubrique,titre,description,statut,progression=None,teinte=ACCENT):
    fond.dessiner(surface)
    ui = Cadre(surface,940,470)
    ui.panneau(0,79,760,315)
    ui.texte(rubrique,37,110,25,teinte,limite=675,hauteur=26)
    ui.texte(titre,35,150,56,titre=True,limite=675,hauteur=73)
    bande = ui.rect(38,236,667,1)
    pg.draw.rect(surface,LIGNE,bande)
    for i,ligne in enumerate((description,) if isinstance(description,str) else description):
        ui.texte(ligne,38,254+31*i,26,CLAIR,limite=670,hauteur=28)
    ui.texte(statut,38,323,23,DISCRET if progression is None else teinte,limite=670,hauteur=25)
    if progression is not None:
        piste = ui.rect(38,355,667,5)
        pg.draw.rect(surface,LIGNE,piste,border_radius=2)
        longueur = round(piste.w*progression)
        pg.draw.rect(surface,teinte,(piste.x,piste.y,longueur,piste.h),border_radius=2)


def feuille(surface,fond,titre,paragraphes,touche):
    fond.dessiner(surface)
    ui = Cadre(surface,770,608)
    papier = ui.rect(0,0,770,608)
    pg.draw.rect(surface,(9,12,14),papier.move(3,7),border_radius=4)
    surface.blit(matiere(papier.size,(214,194,154),13),papier)
    pg.draw.rect(surface,(142,116,89),papier.inflate(-8,-8),1,border_radius=3)
    coin = (ui.rect(740,0,1,1).topleft,papier.topright,ui.rect(769,29,1,1).topleft)
    pg.draw.polygon(surface,(181,155,118),coin)
    encre = (52,43,39)
    ui.texte(titre,50,38,47,encre,serif=True,limite=665,hauteur=65)
    pg.draw.rect(surface,(157,134,106),ui.rect(50,111,665,1))
    ui.paragraphes(paragraphes,51,143,665,368,26,encre)
    fermer = ui.bouton("Refermer",534,536,183,45,primaire=True,centre=True)
    ui.texte(t("{touche} ou Échap",touche=touche),52,558,25,(92,73,59),"midleft",limite=460,hauteur=32)
    return fermer


@lru_cache(maxsize=3)
def ombre_armoire(taille):
    voile = pg.Surface((180,110),pg.SRCALPHA)
    for y in range(110):
        for x in range(180):
            bord = max(abs(x-89.5)/53,abs(y-54.5)/46)
            alpha = round(68+183*min(1,max(0,bord-0.42)*1.64))
            voile.set_at((x,y),(20,13,15,alpha))
    return pg.transform.smoothscale(voile,taille)


def saisir(surface,prise,titre="Agrippé",limite_basse=None):
    ui = Cadre(surface,310,149)
    bas = surface.get_height()-ui.pixel(18)
    ui.y = min(bas,limite_basse if limite_basse is not None else bas)-ui.pixel(149)
    encre,blanc = (16,16,17),(249,248,241)
    ui.texte(titre,155,0,24,blanc,"midtop",titre=True,limite=288,hauteur=24)
    # La touche bondit, puis revient sèchement à sa taille de repos.
    cote = 80+10*(prise.rebond/8)**2
    carre = ui.rect(155-cote/2,73-cote/2,cote,cote)
    pg.draw.rect(surface,encre,carre.inflate(6,6))
    largeur = max(3,ui.pixel(5))
    pg.draw.rect(surface,(88,89,88),carre,largeur)
    piste = carre.inflate(-largeur,-largeur)
    sommets = (piste.midtop,piste.topright,piste.bottomright,piste.bottomleft,piste.topleft,piste.midtop)
    reste = prise.charge*2*(piste.w+piste.h)
    for a,b in zip(sommets,sommets[1:]):
        vecteur = pg.Vector2(b)-a
        longueur = vecteur.length()
        if reste<=0 or not longueur:
            break
        pg.draw.line(surface,blanc,a,pg.Vector2(a)+vecteur*min(1,reste/longueur),largeur)
        reste -= longueur
    ui.texte("E",155,72,48,blanc,"center",limite=58,hauteur=43)
    ui.texte(t("{temps} s",temps=secondes(prise.restant/60)),155,99,16,blanc,"center",limite=66,hauteur=14)
    zone = ui.rect(0,124,310,25)
    etiquette = texte_ajuste("Appuie vite et plusieurs fois",max(13,ui.pixel(20)),blanc,zone.w,zone.h)
    rect = etiquette.get_rect(center=zone.center)
    pg.draw.rect(surface,encre,rect.inflate(12,5))
    surface.blit(etiquette,rect)
