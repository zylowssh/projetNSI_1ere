"""Sélection des chapitres et souvenir des fins atteintes sur ce PC."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from functools import lru_cache

import pygame as pg
from game.ui import ecrans
from game.systems.langues import t

FINS = {"police":"Police", "brendan":"Brendan", "verite":"Fin véritable"}
_session = set()


def fichier_progression():
    dossier = os.environ.get("LOCALAPPDATA") or Path.home()/".local"/"share"
    return Path(dossier)/"Echoes of the Hollow"/"chapitres.json"


def fins_connues():
    try:
        valeurs = json.loads(fichier_progression().read_text(encoding="utf-8"))
        if isinstance(valeurs,list):
            _session.update(k for k in FINS if k in valeurs)
    except (OSError,ValueError):
        pass
    return set(_session)


def memoriser(fin):
    fins = fins_connues()
    _session.add(fin)
    if fin in fins and fichier_progression().is_file():
        return
    chemin = fichier_progression()
    try:
        chemin.parent.mkdir(parents=True,exist_ok=True)
        with NamedTemporaryFile("w",dir=chemin.parent,encoding="utf-8",delete=False) as fichier:
            json.dump(sorted(_session),fichier)
        os.replace(fichier.name,chemin)
    except OSError as erreur:
        print("Progression:",erreur,flush=True)


@lru_cache(maxsize=12)
def gravure(numero,taille):
    art = pg.Surface((288,158))
    for y in range(158):
        art.fill((24+y//9,20+y//11,31+y//9),(0,y,288,1))
    if numero==1:
        # Perspective d'un couloir, en gravure sur la couverture.
        for i in range(6):
            x,y = int(126*(1-.66**i)),int(66*(1-.66**i))
            c=(83-i*6,71-i*5,78-i*4)
            pg.draw.rect(art,c,(x,y,288-2*x,158-2*y),2)
        for coin in art.get_rect().topleft, (0,158),(288,158),(288,0):
            pg.draw.line(art,(112,85,80),coin,(144,77))
        pg.draw.rect(art,(37,28,37),(127,53,34,56))
        pg.draw.rect(art,(171,135,102),(127,53,34,56),2)
        pg.draw.rect(art,(104,128,125),(134,60,19,10))
        pg.draw.circle(art,(208,174,128),(155,85),2)
    else:
        for x,h in ((0,42),(22,32),(48,59),(74,45),(104,69),(163,43),(194,61),(220,36),(254,53)):
            art.fill((21,23,36),(x,158-h,29,h))
            for dx in (5,15,22):
                for dy in range(7,h-2,11):
                    if (x+dx+dy)%3:
                        art.fill((118,104,97),(x+dx,158-h+dy,3,4))
        points=((80,68),(195,40),(207,95),(94,123))
        pg.draw.polygon(art,(142,129,117),points)
        pg.draw.lines(art,(71,56,57),False,[points[0],(149,88),points[1]],2)
        pg.draw.circle(art,(119,67,65),(149,85),7)
    for y in range(2,158,5):
        pg.draw.line(art,(45,37,48),(0,y),(11,y))
    return pg.transform.smoothscale(art,taille)


def afficher_chapitres(app):
    connus = fins_connues()
    selection = 0
    fond = ecrans.Fond(app.fenetre.copy(),opacite=156)
    while True:
        fen = app.fenetre
        fond.dessiner(fen)
        ui = ecrans.Cadre(fen,760,486)
        ui.panneau(0,0,760,486)
        ui.texte("Chapitres",38,28,49,titre=True,limite=680,hauteur=55)
        boutons = []
        for i,(numero,titre) in enumerate((("Chapitre I","Le réveil"),("Chapitre II","La lettre"))):
            x,y = 50+i*352,110
            libre = i==0 or bool(connus)
            rect = ui.rect(x,y,308,308)
            actif = libre and (selection==i or (selection is None and rect.collidepoint(pg.mouse.get_pos())))
            fen.blit(ecrans.plaque_bouton(rect.size,actif,False,libre,avec_losange=False),rect)
            image = ui.rect(x+10,y+10,288,158)
            fen.blit(gravure(i+1,image.size),image)
            if not libre:
                ecrans.assombrir(fen.subsurface(image),120)
                verrou = ui.rect(x+140,y+76,28,23)
                pg.draw.arc(fen,ecrans.CLAIR,verrou.move(0,-verrou.h//2),0,3.15,max(2,ui.pixel(3)))
                pg.draw.rect(fen,ecrans.CLAIR,verrou,border_radius=2)
            ui.texte(numero,x+18,y+178,22,ecrans.ACCENT,limite=272,hauteur=25)
            ui.texte(titre,x+18,y+211,34,titre=True,limite=272,hauteur=39)
            detail = (" · ".join(t(FINS[k]) for k in FINS if k in connus) if i==0
                      else "" if libre else "Terminer le chapitre I")
            ui.texte(detail,x+18,y+265,21,ecrans.DISCRET,limite=272,hauteur=26)
            boutons.append((rect,"chapitre"+str(i+1)))
        boutons.append((ui.bouton("Retour",546,433,164,39,actif=selection==2,centre=True),"Menu Principal"))
        pg.display.flip()
        for ev in pg.event.get():
            if ev.type==pg.KEYDOWN and ev.key in (pg.K_LEFT,pg.K_RIGHT):
                selection = ((0 if selection is None else selection)+(1 if ev.key==pg.K_RIGHT else -1))%2
                continue
            choix,selection = app.gerer_evenement(ev,boutons,selection)
            if choix=="escape":
                return "Menu Principal"
            if choix and (choix!="chapitre2" or connus):
                return choix
        app.horloge.tick(60)


def pause_chapitre(app):
    fond = ecrans.Fond(app.fenetre.copy(),opacite=120)
    ecrans.installer_curseur()
    selection = 0
    while True:
        fond.dessiner(app.fenetre)
        ui = ecrans.Cadre(app.fenetre,520,416)
        ui.panneau(0,0,520,416)
        ui.texte("Pause",38,28,48,titre=True)
        boutons = []
        for i,(cle,nom) in enumerate((("Continuer","Reprendre"),("Paramètres","Paramètres"),
                                     ("Recommencer","Recommencer"),("Menu Principal","Menu principal"))):
            boutons.append((ui.bouton(nom,40,107+i*68,440,52,actif=selection==i),cle))
        pg.display.flip()
        for ev in pg.event.get():
            choix,selection = app.gerer_evenement(ev,boutons,selection)
            if choix=="actualiser":
                break
            if choix:
                ecrans.installer_curseur(visee=True)
                return "Continuer" if choix=="escape" else choix
        app.horloge.tick(60)
