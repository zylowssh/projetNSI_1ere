"""Interface locale incluse dans l'édition de test."""

import pygame as pg

from game.ui import ecrans


OPTIONS = (
    ("invincible","Invincibilité"),
    ("ignorer","Ignoré par les zombies"),
    ("endurance","Endurance infinie"),
    ("vision","Vision complète"),
)
RACCOURCI = (pg.K_F1,pg.K_F12)


class MenuEssai:
    def __init__(self):
        self.maintenu = False

    def raccourci(self,evenements):
        if not self.maintenu and not any(e.type==pg.KEYDOWN and e.key in RACCOURCI for e in evenements):
            return False
        touches = pg.key.get_pressed()
        combo = all(touches[k] for k in RACCOURCI)
        ouvrir = combo and not self.maintenu
        self.maintenu = combo
        return ouvrir

    def afficher(self,regles,niveau,horloge,evenement_fenetre):
        fond = ecrans.Fond(pg.display.get_surface().copy(),opacite=150)
        selection = None
        actions = [attribut for attribut,_ in OPTIONS]
        if niveau<3:
            actions.append("suivant")
        actions.append("Continuer")
        while True:
            surface = pg.display.get_surface()
            fond.dessiner(surface)
            cadre = ecrans.Cadre(surface,580,458)
            cadre.panneau(0,0,580,458)
            cadre.texte("Mode de test",30,24,48,titre=True,limite=520,hauteur=60)
            rectangles = {}
            for i,(attribut,libelle) in enumerate(OPTIONS):
                y = 99+i*55
                actif = getattr(regles,attribut)
                rectangles[attribut] = cadre.bouton(libelle,30,y,520,45,actif=selection==attribut,
                                                    reserve_droite=158)
                cadre.texte("Activé" if actif else "Désactivé",524,y+23,21,
                            ecrans.VERT if actif else ecrans.DISCRET,"midright",limite=130,hauteur=30)
            rectangles["suivant"] = cadre.bouton("Niveau suivant",30,331,520,45,
                                                actif=selection=="suivant",disponible=niveau<3)
            rectangles["Continuer"] = cadre.bouton("Continuer",30,392,520,43,
                                                  actif=selection=="Continuer",primaire=True,centre=True)
            pg.display.flip()

            evenements = pg.event.get()
            self.raccourci(evenements)
            for event in evenements:
                evenement_fenetre(event)
                choix = None
                if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                    choix = next((a for a in actions if rectangles[a].collidepoint(event.pos)),None)
                if event.type==pg.KEYDOWN:
                    if event.key==pg.K_ESCAPE:
                        return "Continuer"
                    if event.key in (pg.K_UP,pg.K_DOWN,pg.K_TAB):
                        pas = -1 if event.key==pg.K_UP else 1
                        index = actions.index(selection) if selection is not None else -1 if pas>0 else 0
                        selection = actions[(index+pas)%len(actions)]
                    if event.key in (pg.K_RETURN,pg.K_KP_ENTER,pg.K_SPACE):
                        choix = selection
                if choix in ("suivant","Continuer"):
                    return choix
                if choix in actions:
                    setattr(regles,choix,not getattr(regles,choix))
            horloge.tick(60)
