import pygame
import random
import sys
import math
import os
import json
import ctypes
from game.ui import ecrans, chapitres
from collections import deque
from dataclasses import dataclass
from game.world.labyrinthe import generer_jeu, distances_depuis, itineraire
from game.visuals.decor import Atlas, Decor, centrer, distance_mur
from game.visuals.lumiere import Eclairage, DEMI_ANGLE, portees
from game.world.jardin import (Jardin, APPUIS_CALIBRAGE, APPUIS_PIEGE, DUREE_PIEGE,
                               DUREE_TROU, RELAIS_REQUIS)
from game.visuals.decor_jardin import DecorJardin
from game.world.foret import Foret
from game.systems.langues import LANGUES, choisir_langue, langue_actuelle, t
from game.visuals.decor_foret import DecorForet, silhouettes_habitant
from game.systems.difficulte import DIFFICULTES
from game.chapters.epilogue import Epilogue, DUREE_FONDU
from game.world.appartement import Appartement
from game.chapters.fin_b04 import APPARITION_TITRE, DUREE_TITRE, FinB04, axe_ecran, titre_suite
from game.systems.ramassage import Ramassage, bruit_manivelle, bruit_pas, tintement
from game.systems.sac import Sac, OBJETS, NOMS
from game.systems.feu import EXPOSITION, Foyer, avancer_foyers
from game.systems.contacts import dessiner_impact, fraction_avance, son_impact
from game.chapters.histoire import (APPUIS_PRISE, CREDITS, DUREE_PRISE, NOTES, Prise,
                      objets_sous_sol, pictogrammes_histoire, portes_de_service)
from game.session import GameSession


try:
    from game.ui.essais_prives import MenuEssai
except ModuleNotFoundError as erreur:
    if erreur.name!="essais_prives":
        raise
    menu_essai = None
else:
    menu_essai = MenuEssai()


@dataclass
class ReglesPartie:
    invincible: bool = False
    ignorer: bool = False
    endurance: bool = False
    vision: bool = False


regles_partie = ReglesPartie()
difficulte = DIFFICULTES["normale"]

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if sys.platform == "win32":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('echoesofthehollow.tropheensi.2025')

pygame.init()

largeur = 1920
hauteur = 1080
# Les niveaux ne doivent pas tous avoir la même sensation spatiale. Le sous-sol
# est volontairement serré ; le jardin laisse respirer ; la forêt garde une vue
# assez proche pour que l'obscurité et les sons restent importants.
PROFILS_CAMERA = {
    1: {"cases": 13.2, "regard": 0.62, "regard_visee": 1.46, "suivi": 0.14},
    2: {"cases": 14.8, "regard": 0.88, "regard_visee": 1.72, "suivi": 0.17},
    3: {"cases": 14.0, "regard": 0.74, "regard_visee": 1.56, "suivi": 0.16},
}
cases_en_hauteur = PROFILS_CAMERA[1]["cases"]
taille_case = round(min(largeur,hauteur)/cases_en_hauteur)
nombre_lignes, nombre_colonnes = 56, 96

icone = pygame.image.load("assets/images/icone.png")

logo_img = pygame.image.load("assets/images/logo.png")

font_helpme = "assets/fonts/HelpMe.ttf"

fichier_parametres = "config/settings.json"
volume = 0.5
controles = {
    "Haut": pygame.K_z,
    "Bas": pygame.K_s,
    "Gauche": pygame.K_q,
    "Droite": pygame.K_d
}
plein_ecran = True
montrer_fps = False

musique_poursuite = pygame.mixer.Sound("assets/audio/outlast_run.mp3") if pygame.mixer.get_init() else None
est_en_poursuite = False
temps_perdu_vue = 0
delai_arret_musique = 120
temps_dernier_pas = 0
delai_pas_marche = 500
delai_pas_course = 300
son_en_cours = None
musique_ambiance = None
musique_ambiance_position = 0

nombre_cles = 3
cles_collectees = 0
nombre_ennemis = 3
vies_max = 2
vies = vies_max
jambe_blessee = False
protection = 0
dernier_impact = -100
direction_impact = (1,0)
duree_protection = 150  # 2,5 s à 60 pas de simulation par seconde.

joueur_pos = [nombre_colonnes // 2, nombre_lignes // 2]
camera_offset = [0, 0]

liste_ennemis = []

delai_mouvement = 100
dernier_mouvement = 0

index_case_selectionnee = 0

resolutions = [
    (1280, 720),
    (1366, 768),
    (1600, 900),
    (1920, 1080),
    pygame.display.get_desktop_sizes()[0]
]
resolution_index = 4

endurance_max = 100
endurance_actuelle = endurance_max
taux_diminution = 0.34
taux_recuperation = 0.28
delai_mouvement_normal = 100
delai_mouvement_rapide = 40

vitesse_patrouille = 0.054
vitesse_poursuite = 0.155
vitesse_ralenti = 0.022
portee_reperage = 7.2

vitesse_base = 0.125
vitesse_sprint = 0.1875
derniere_position = [0, 0]

nombre_sprays = 2

spray_actif = False
temps_spray = 0
duree_affichage_spray = 680

niveau_actuel = 1
session = GameSession()
jardin = None
foret = None
habitant_foret = None
notes_positions = {}
notes_lues = set()
porte_bleue = None
porte_bleue_ouverte = False
portes_service = ()
prise = None
pas_foret = None
son_prise = None
vent_foret = None
canal_foret = None
TITRES_NIVEAUX = {1:"Dans les abysses",2:"Le jardin",3:"La forêt"}
MUSIQUE_FINS = "assets/audio/Metro_ Last Light.mp3"
MUSIQUE_B04 = "assets/audio/Dirge for the Planet.ogg"
CREDIT_MUSIQUE_B04 = ("FireLake","Musique de fin  ·  Dirge for the Planet")
DUREE_NOIR_EPILOGUE = 3000
DUREE_APPARITION = 1250
DUREE_APPARITION_POLICE = 2000
instant_jeu = 0
ramassages = []
onde_relais = None
duree_onde_relais = 68

nombre_bouteilles = 2
bouteilles_lancees = []
vitesse_bouteille = 0.28
vitesse_distraction = 180

sac = Sac()
foyers = {1:[],2:[],3:[]}

noir = '#000000'
blanc = '#ffffff'
gris = '#808080'
gris_fonce = '#323232'
gris_clair = '#969696'
gris2 = '#584a5a'
bordeaux = '#280000'
couleur_ennemis = (255, 0, 0, 1)
spray = '#ffa500'
marron_spray = (139, 69, 19, 100)
joueur = '#0000ff'
violet_fonce = '#180c1a'
sortie = '#00ff00'
mur = '#64281e'
sol = '#736d73'
cle = '#ffdf00'
bouteille_verre = '#8b4513'

atlas = None
decor = None
eclairage = None
foulee_joueur = 0.0
origine_spray = (0, 0)
direction_spray = 0
pygame.display.set_caption("Echoes of the Hollow")
pygame.display.set_icon(icone)

horloge = pygame.time.Clock()


class Ennemi:
    def __init__(self,x,y,traqueur=False):
        self.x = x
        self.y = y
        self.traqueur = traqueur
        self.pas_patrouille = 0
        self.cases_patrouille = None
        self.but_patrouille = None
        self.derniere_pos_joueur = None
        self.temps_memoire = 0
        self.duree_memoire_max = 186 if traqueur else 86
        self.reperage = 0
        self.recul = 0
        self.angle = 270
        self.foulee = 0
        self.vitesse_patrouille = (0.066 if traqueur else vitesse_patrouille)*difficulte.vitesse
        self.vitesse_poursuite = (0.171 if traqueur else vitesse_poursuite)*difficulte.vitesse
        self.delai_reperage = difficulte.reaction
        self.portee_reperage = 7.8 if traqueur else portee_reperage
        self.but_recherche = None
        self.ralenti = False
        self.temps_ralenti = 0
        self.distrait = False
        self.temps_distraction = 0
        self.zone_patrouille = (x,y)
        self.chemin = deque()
        self.but_route = None
        self.delai_route = 0
        self.bruit = None
        self.temps_bruit = 0
        self.exposition = 0

    def peut_voir_joueur(self, joueur_pos, jeu):
        if self.distrait:
            return False
        if self.ralenti:
            return False
            
        if math.dist(joueur_pos,(self.x,self.y)) > self.portee_reperage:
            return False
        return not a_mur_entre([self.x, self.y], joueur_pos, jeu)


class Habitant(Ennemi):
    def __init__(self,foret):
        super().__init__(*foret.resident)
        self.trajet = foret.patrouille
        self.etape = min(range(len(self.trajet)),key=lambda i:math.dist(foret.resident,self.trajet[i]))
        self.grille = foret.grille_resident
        self.delai_reperage = 22
        self.recherche = 0
        self.piste = None
        self.armoire = None

    @property
    def hors_combat(self):
        return self.exposition>EXPOSITION

    def voit(self,position):
        if self.armoire is not None:
            return False
        origine = self.x,self.y
        proche = math.dist(position,origine)<1.5
        return (proche or est_dans_cone(origine,position,self.angle,8.2,110)) and (
            not a_mur_entre(origine,position,self.grille))

    def armoire_proche(self,foret,position):
        proches = [(math.dist(position,armoire),armoire) for armoire,entrees in foret.armoires.items()
                   if math.dist(position,armoire)<=1.4 and any(
                       math.dist(position,entree)<=0.76 and not a_mur_entre(position,entree,self.grille)
                       for entree in entrees)]
        return min(proches)[1] if proches else None

    def changer_cachette(self,position,armoire=None):
        vu = armoire is not None and self.voit(position)
        self.armoire = armoire
        self.reperage = 0
        if vu:
            self.piste = tuple(position)
            self.recherche = 84
        elif armoire is not None:
            self.recherche = min(self.recherche,84)
        if armoire is not None:
            ailleurs = [i for i,p in enumerate(self.trajet) if math.dist(p,position)>=5]
            self.etape = min(ailleurs,key=lambda i:math.dist((self.x,self.y),self.trajet[i]),
                             default=self.etape)

    def avancer(self,position,bruit):
        self.delai_route = max(0,self.delai_route-1)
        if gerer_effets_ennemi(self,self.grille,limite=90):
            self.reperage = self.recherche = 0
            self.piste = None
            return False
        x,y = case_du_point(position)
        origine = self.x,self.y
        distance = math.dist(origine,position)
        dans_maison = self.grille[y][x]!="#"

        entend = bruit and distance<=4.2 and not a_mur_entre(origine,position,self.grille)
        if dans_maison and self.armoire is None and (entend or self.voit(position)):
            self.reperage = min(self.delai_reperage,self.reperage+1)
            self.piste = tuple(position)
            self.recherche = 150 if self.reperage==self.delai_reperage else max(70,self.recherche)
            if self.reperage==self.delai_reperage:
                suivre_cible(self,self.grille,self.piste,0.157,limite=90)
                return math.dist((self.x,self.y),position)<=0.57 and not a_mur_entre(
                    (self.x,self.y),position,self.grille)
            self.angle = math.degrees(math.atan2(position[1]-self.y,position[0]-self.x))
            return False

        self.reperage = max(0,self.reperage-2)
        if self.recherche:
            self.recherche -= 1
            if math.dist(origine,self.piste)>0.32:
                suivre_cible(self,self.grille,self.piste,0.111,limite=90)
            else:
                if self.recherche>40:
                    self.recherche = 40
                self.angle = (self.angle+5)%360
        else:
            cible = self.trajet[self.etape]
            if math.dist(origine,cible)<0.12:
                self.etape = (self.etape+1)%len(self.trajet)
            else:
                suivre_cible(self,self.grille,cible,0.059,limite=90)
        return False


class BouteilleLancee:
    def __init__(self,x,y,angle,objet="bouteille",portee=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        angle_rad = math.radians(angle)
        self.dx = math.cos(angle_rad) * vitesse_bouteille
        self.dy = math.sin(angle_rad) * vitesse_bouteille
        self.objet = objet
        self.portee = portee
        self.brisee = False
        self.temps_brisure = 0


class Visee:
    def reinitialiser(self, angle, souris):
        self.angle = self.cible = angle
        self.souris = souris
        self.mouvement = (0,0)
        self.a_la_souris = False
        self.maintien = False

    def angle_souris(self, souris, centre):
        dx,dy = souris[0]-centre[0],souris[1]-centre[1]
        if math.hypot(dx,dy) >= max(6,taille_case*0.18):
            return math.degrees(math.atan2(dy,dx))%360
        return None

    def cliquer(self, souris, centre):
        cible = self.angle_souris(souris,centre)
        if cible is not None:
            self.angle = self.cible = cible
            self.souris = souris
            self.a_la_souris = True

    def avancer(self, mouvement, souris, centre, maintien=False):
        cible = self.angle_souris(souris,centre)
        nouvelle_visee = math.dist(souris,self.souris) >= 2
        if nouvelle_visee:
            self.souris = souris
        if maintien or (nouvelle_visee and cible is not None and not self.maintien):
            self.a_la_souris = True
        elif any(mouvement) and (self.maintien or mouvement!=self.mouvement):
            self.a_la_souris = False
            self.cible = math.degrees(math.atan2(mouvement[1],mouvement[0]))%360
        self.mouvement = mouvement
        self.maintien = maintien
        if self.a_la_souris and cible is not None:
            self.cible = cible
        delta = (self.cible-self.angle+180)%360-180
        self.angle = (self.angle+(delta if abs(delta)<0.75 else delta*0.42))%360


visee = Visee()
visee.reinitialiser(270,(0,0))


def police(chemin, taille, libelle=""):
    return ecrans.police(chemin,taille,libelle=libelle)


def boutons_menu(textes, y_depart, espacement):
    echelle = min(largeur / 1920, hauteur / 1080)
    w, h = round(500 * echelle), round(90 * echelle)
    return [(pygame.Rect((largeur - w) // 2, y_depart + i * espacement * echelle, w, h), texte)
            for i, texte in enumerate(textes)]


def gerer_evenement(event, boutons, selection):
    if event.type == pygame.QUIT:
        raise SystemExit
    if event.type == pygame.VIDEORESIZE and not plein_ecran and event.size != (largeur, hauteur):
        redimensionner_jeu(*event.size)
        return "actualiser", selection
    if event.type == pygame.MOUSEMOTION:
        return None, None
    choix = None
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        choix = next((texte for rect, texte in boutons if rect.collidepoint(event.pos)), None)
    if event.type == pygame.KEYDOWN:
        if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
            precedent = event.key == pygame.K_UP or (event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT)
            pas = -1 if precedent else 1
            if selection is None:
                selection = len(boutons) - 1 if precedent else 0
            else:
                selection = (selection + pas) % len(boutons)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            choix = boutons[selection if selection is not None else 0][1]
        elif event.key == pygame.K_ESCAPE:
            return "escape", selection
    if choix == "Quitter":
        raise SystemExit
    if choix in ("Paramètres", "Crédits"):
        taille_avant = (largeur, hauteur)
        langue_avant = langue_actuelle()
        if choix == "Paramètres":
            afficher_parametres()
        else:
            afficher_credits()
        changement = taille_avant!=(largeur,hauteur) or langue_avant!=langue_actuelle()
        return ("actualiser" if changement else None), selection
    return choix, selection


def afficher_menu():
    pygame.mouse.set_visible(True)
    ecrans.installer_curseur()
    selection = None
    boutons = boutons_menu(("Nouvelle Partie", "Paramètres", "Crédits", "Quitter"), hauteur // 2.5, 150)
    taille_boutons = max(15,round(45*min(largeur/1920,hauteur/1080)))

    background_layers = [
        pygame.image.load("assets/images/textures/background_1.png"),
        pygame.image.load("assets/images/textures/background_2.png"),
        pygame.image.load("assets/images/textures/background_3.png"),
        pygame.image.load("assets/images/textures/background_4.png"),
        pygame.image.load("assets/images/textures/background_5.png")
    ]
    
    scale_factor = 1.3
    scaled_width = int(largeur * scale_factor)
    scaled_height = int(hauteur * scale_factor)
    background_layers = [pygame.transform.scale(layer, (scaled_width, scaled_height)) 
                        for layer in background_layers]
    
    parallax_factors = [0.02, 0.04, 0.08, 0.12, 0.16]
    initial_offset_x = -150

    while True:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        
        center_x = largeur / 2
        center_y = hauteur / 2
        rel_x = (mouse_x - center_x) / (center_x * 0.7)
        rel_y = (mouse_y - center_y) / (center_y * 0.7)

        for i, layer in enumerate(background_layers):
            offset_x = initial_offset_x - rel_x * parallax_factors[i] * (scaled_width - largeur)
            offset_y = -rel_y * parallax_factors[i] * (scaled_height - hauteur)
            
            fenetre.blit(layer, (offset_x, offset_y))

        logo_rect = logo.get_rect(center=(largeur // 2, hauteur // 4.5))
        fenetre.blit(logo, logo_rect)

        for i, (bouton, texte) in enumerate(boutons):
            actif = bouton.collidepoint(mouse_x,mouse_y) if selection is None else selection==i
            ecrans.bouton_principal(fenetre,bouton,"Jouer" if i==0 else texte,taille_boutons,actif,primaire=i==0)

        pygame.display.flip()
        for event in pygame.event.get():
            result, selection = gerer_evenement(event, boutons, selection)
            if result and result != "escape":
                return result
        horloge.tick(60)


def afficher_difficultes(chapitre=1):
    fond = ecrans.Fond(fenetre.copy(),opacite=135)
    selection = tuple(DIFFICULTES.values()).index(difficulte)
    while True:
        fond.dessiner(fenetre)
        cadre = ecrans.Cadre(fenetre,720,462)
        cadre.panneau(0,0,720,462)
        cadre.texte("Difficulté",36,23,53,titre=True)
        boutons = []
        for i,(cle,profil) in enumerate(DIFFICULTES.items()):
            y = 105+90*i
            rect = cadre.rect(36,y,648,75)
            actif = selection==i or rect.collidepoint(pygame.mouse.get_pos())
            fenetre.blit(ecrans.plaque_bouton(rect.size,actif,False,True),rect)
            cadre.texte(profil.nom,69,y+9,26,ecrans.CLAIR,titre=True,limite=579,hauteur=29)
            resume = profil.resume if chapitre==1 else ("Veilleurs distraits, davantage de bouteilles",
                "L’expérience standard","Alerte rapide, bouteilles rares")[i]
            cadre.texte(resume,69,y+46,21,ecrans.DISCRET,limite=579,hauteur=22)
            boutons.append((rect,cle))
        boutons.append((cadre.bouton("Retour",516,390,168,42,actif=selection==3,centre=True),"Menu Principal"))
        pygame.display.flip()
        for event in pygame.event.get():
            choix,selection = gerer_evenement(event,boutons,selection)
            if choix:
                return "Menu Principal" if choix=="escape" else choix
        horloge.tick(60)


def appliquer_volume():
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(volume)
    if musique_poursuite:
        musique_poursuite.set_volume(volume)
    if canal_foret:
        canal_foret.set_volume(volume*(0.27 if est_en_poursuite else 0.83))


def afficher_parametres():
    global resolution_index, plein_ecran, montrer_fps, volume, controles
    sections = ("Affichage","Son","Contrôles","Langue")
    langue_choisie = langue_actuelle()
    directions = tuple(controles)
    presets = {
        "ZQSD": dict(zip(directions,(pygame.K_z,pygame.K_s,pygame.K_q,pygame.K_d))),
        "WASD": dict(zip(directions,(pygame.K_w,pygame.K_s,pygame.K_a,pygame.K_d))),
        "Flèches": dict(zip(directions,(pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT))),
        "Personnalisé": controles.copy(),
    }
    preset = next(nom for nom,touches in presets.items() if touches==controles)
    section = 0
    attente_touche = None
    glisse_volume = False
    message,fin_message = "",0
    fond = ecrans.fond_parametres(fenetre.get_size())
    while True:
        fond.dessiner(fenetre)
        ui = ecrans.Cadre(fenetre,990,582)
        ui.panneau(0,0,990,582)
        ui.texte("Paramètres",36,29,54,titre=True,limite=918,hauteur=68)
        onglets = [ui.bouton(nom,36+171*i,110,158,46,actif=section==i,centre=True)
                   for i,nom in enumerate(sections)]
        pygame.draw.line(fenetre,ecrans.LIGNE,ui.rect(36,174,1,1).topleft,ui.rect(954,174,1,1).topleft)
        retour = ui.bouton("Retour",36,510,165,45,centre=True)
        sauver = ui.bouton("Sauvegarder",730,510,224,45,primaire=True,centre=True)
        if pygame.time.get_ticks()<fin_message:
            ui.texte(message,704,533,24,ecrans.DISCRET,"midright",limite=482,hauteur=30)

        if section==0:
            ui.texte("Résolution",36,197,27)
            lignes = []
            for i,(w,h) in enumerate(resolutions):
                libelle = t("Bureau  ·  {w} × {h}",w=w,h=h) if i==len(resolutions)-1 else f"{w} × {h}"
                lignes.append(ui.bouton(libelle,36,235+47*i,390,40,actif=i==resolution_index,griffe=False))
            ui.texte("Fenêtre",482,197,27)
            mode = ui.bouton("Plein écran" if plein_ecran else "Mode fenêtré",482,235,472,46,actif=plein_ecran)
            compteur = ui.bouton(t("Afficher les FPS   ·   {etat}",etat=t("Oui" if montrer_fps else "Non")),
                                 482,294,472,46,actif=montrer_fps)
        elif section==1:
            ui.texte("Volume général",36,220,31)
            ui.texte(f"{round(volume*100)} %",924,236,37,ecrans.ACCENT,"midright")
            piste = ui.rect(39,294,880,8)
            pygame.draw.rect(fenetre,ecrans.LIGNE,piste,border_radius=4)
            longueur = round(piste.w*volume)
            pygame.draw.rect(fenetre,ecrans.ACCENT,(piste.x,piste.y,longueur,piste.h),border_radius=4)
            pygame.draw.circle(fenetre,ecrans.ACCENT,(piste.left+longueur,piste.centery),max(7,ui.pixel(11)))
            ui.texte("Muet",39,328,23,ecrans.DISCRET)
            ui.texte("Maximum",920,328,23,ecrans.DISCRET,"topright")
        elif section==2:
            ui.texte("Disposition du clavier",36,197,27)
            ui.texte("Déplacement",482,197,27)
            zones_presets = [ui.bouton(nom,36,235+49*i,390,42,actif=nom==preset)
                             for i,nom in enumerate(presets)]
            zones_touches = []
            for i,direction in enumerate(directions):
                en_attente = direction==attente_touche
                rect = ui.bouton(direction,482,235+49*i,472,42,actif=en_attente,reserve_droite=245)
                valeur = "Appuie sur une touche" if en_attente else libelle_touche(controles[direction])
                ui.texte(valeur,932,256+49*i,23,ecrans.ACCENT,"midright",limite=235,hauteur=30)
                zones_touches.append(rect)
            ui.texte(t("{touche}  Inventaire",touche=libelle_touche(touche_inventaire())),
                     482,437,22,ecrans.DISCRET,limite=472)
            ui.texte(t("{touche}  Interagir     ·     Maj  Sprint",touche=libelle_touche(touche_relais())),
                     482,464,22,ecrans.DISCRET,limite=472)
            ui.texte("Clic droit maintenu  ·  Viser",36,449,22,ecrans.DISCRET,limite=390)
        else:
            ui.texte("Langue du jeu",36,208,33)
            ui.texte("Choisis une langue, puis sauvegarde.",36,251,25,ecrans.DISCRET)
            boutons_langues = [ui.bouton(nom,36+i*249,308,228,53,actif=code==langue_choisie,centre=True)
                               for i,(code,nom) in enumerate(LANGUES.items())]

        pygame.display.flip()
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                raise SystemExit
            if event.type==pygame.VIDEORESIZE and not plein_ecran and event.size!=(largeur,hauteur):
                redimensionner_jeu(*event.size)
                break
            if event.type==pygame.KEYDOWN:
                if attente_touche:
                    if event.key!=pygame.K_ESCAPE and pygame.key.name(event.key):
                        for action in directions:
                            if controles[action]==event.key:
                                controles[action] = controles[attente_touche]
                                break
                        controles[attente_touche] = event.key
                        presets["Personnalisé"] = controles.copy()
                        preset = "Personnalisé"
                    attente_touche = None
                elif event.key==pygame.K_ESCAPE:
                    return
                elif event.key in (pygame.K_LEFT,pygame.K_RIGHT):
                    section = (section+(1 if event.key==pygame.K_RIGHT else -1))%len(sections)
                    glisse_volume = False
                    break
                continue
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                if retour.collidepoint(event.pos):
                    return
                if sauver.collidepoint(event.pos):
                    ancienne_langue = langue_actuelle()
                    choisir_langue(langue_choisie)
                    try:
                        sauvegarder_parametres()
                        message = "Paramètres enregistrés"
                    except OSError:
                        choisir_langue(ancienne_langue)
                        message = "Enregistrement impossible"
                    fin_message = pygame.time.get_ticks()+1800
                    continue
                onglet = next((i for i,rect in enumerate(onglets) if rect.collidepoint(event.pos)),None)
                if onglet is not None:
                    section,attente_touche,glisse_volume = onglet,None,False
                    break
                if section==0:
                    i = next((i for i,rect in enumerate(lignes) if rect.collidepoint(event.pos)),None)
                    if i is not None:
                        resolution_index = i
                        redimensionner_jeu(*resolutions[i])
                        break
                    if mode.collidepoint(event.pos):
                        plein_ecran = not plein_ecran
                        redimensionner_jeu(*resolutions[resolution_index])
                        break
                    if compteur.collidepoint(event.pos):
                        montrer_fps = not montrer_fps
                elif section==1:
                    glisse_volume = piste.inflate(ui.pixel(25),ui.pixel(37)).collidepoint(event.pos)
                elif section==2:
                    for nom,rect in zip(presets,zones_presets):
                        if rect.collidepoint(event.pos):
                            preset,attente_touche = nom,None
                            controles = presets[nom].copy()
                            break
                    for direction,rect in zip(directions,zones_touches):
                        if rect.collidepoint(event.pos):
                            attente_touche = direction
                            break
                else:
                    for code,rect in zip(LANGUES,boutons_langues):
                        if rect.collidepoint(event.pos):
                            langue_choisie = code
                            break
            if glisse_volume and event.type in (pygame.MOUSEBUTTONDOWN,pygame.MOUSEMOTION,pygame.MOUSEBUTTONUP):
                volume = max(0,min(1,(event.pos[0]-piste.left)/piste.width))
                appliquer_volume()
            if event.type==pygame.MOUSEBUTTONUP and event.button==1:
                glisse_volume = False
        horloge.tick(60)


def charger_parametres():
    global resolution_index, plein_ecran, montrer_fps, volume, controles
    try:
        with open(fichier_parametres, encoding="utf-8-sig") as file:
            donnees = json.load(file)
    except (OSError, ValueError):
        donnees = {}
    if not isinstance(donnees, dict):
        donnees = {}
    choisir_langue(donnees.get("langue"))
    index = donnees.get("resolution_index")
    resolution_index = index if type(index) is int and 0 <= index < len(resolutions) else 4
    plein_ecran = donnees.get("plein_ecran", True) is True
    montrer_fps = donnees.get("montrer_fps", False) is True
    valeur = donnees.get("volume", 0.5)
    volume = max(0, min(1, valeur)) if isinstance(valeur, (float, int)) and math.isfinite(valeur) else 0.5
    touches = donnees.get("controles")
    if isinstance(touches, dict):
        for action in controles:
            touche = touches.get(action)
            if type(touche) is int and 0 < touche <= 0x7fffffff and pygame.key.name(touche):
                controles[action] = touche
    taille = resolutions[resolution_index]
    personnalisee = donnees.get("taille_fenetre")
    if not plein_ecran and isinstance(personnalisee, list) and len(personnalisee) == 2:
        if all(type(n) is int and 1 <= n <= 16384 for n in personnalisee):
            taille = personnalisee
    redimensionner_jeu(*taille)
    appliquer_volume()


def sauvegarder_parametres():
    donnees = dict(resolution_index=resolution_index, plein_ecran=plein_ecran,
                   montrer_fps=montrer_fps, volume=volume, controles=controles,
                   langue=langue_actuelle())
    if not plein_ecran:
        donnees["taille_fenetre"] = [largeur, hauteur]
    temporaire = fichier_parametres + ".tmp"
    with open(temporaire, "w", encoding="utf-8") as file:
        json.dump(donnees, file, indent=4)
    os.replace(temporaire, fichier_parametres)


def afficher_credits(fin=False,credit_musical=None,issue=None):
    ecrans.installer_curseur()
    vitesse = 1.4 if fin else 4.2
    TITLE_SIZE = 100
    NAME_SIZE = 80
    ROLE_SIZE = 50
    SPACING = 120
    SPACING_2 = 30
    SPACING_3 = 200
    
    credits_data = [("Echoes of the Hollow" if fin else "Développeurs",TITLE_SIZE),("",SPACING_3)]
    if issue is not None:
        chapitres.memoriser(issue)
        credits_data.extend(((chapitres.FINS[issue],NAME_SIZE),("",SPACING_3)))
    personnes = (*CREDITS,credit_musical) if credit_musical else CREDITS
    for nom,role in personnes:
        credits_data.extend(((nom,NAME_SIZE),("",SPACING_2),(role,ROLE_SIZE),("",SPACING)))
    total_height = sum(size if text == "" else 80 for text, size in credits_data)
    y_offset = float(hauteur)
    horloge.tick()

    while True:
        fenetre.fill((0,0,0) if fin else violet_fonce)
        
        echelle = min(largeur / 1920, hauteur / 1080)
        current_y = round(y_offset)
        
        for text, size in credits_data:
            if text and -size <= current_y <= hauteur + size:
                libelle = t(text)
                famille = None if size==ROLE_SIZE else font_helpme
                font = police(famille,max(12,round(size*echelle)),libelle)
                texte = font.render(libelle, True, blanc)
                if texte.get_width()>largeur-44:
                    font = police(famille,max(10,round(size*echelle*(largeur-44)/texte.get_width())),libelle)
                    texte = font.render(libelle,True,blanc)
                texte_rect = texte.get_rect(center=(largeur // 2, current_y))
                if size == TITLE_SIZE:
                    glow = font.render(libelle, True, (100, 100, 100))
                    fenetre.blit(glow, texte_rect.move(2, 2))
                fenetre.blit(texte, texte_rect)

            current_y += round((size if text == "" else 80) * echelle)
        
        for event in pygame.event.get():
            if evenement_interlude(event):
                return

        if y_offset < -total_height * echelle:
            if fin:
                return
            y_offset = float(hauteur)

        pygame.display.flip()
        y_offset -= vitesse*echelle*min(horloge.tick(60),100)*0.06


def evenement_interlude(event):
    if event.type == pygame.QUIT:
        raise SystemExit
    if event.type == pygame.VIDEORESIZE and not plein_ecran and event.size != (largeur, hauteur):
        redimensionner_jeu(*event.size)
    return ((event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN))
            or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1))


def afficher_transition_niveau(niveau,retour=False,preparation=None,direct=False):
    rubrique = t("Retour au niveau {niveau}" if retour else "Niveau {niveau}",niveau=niveau)
    titre = TITRES_NIVEAUX[niveau]
    if retour:
        indice = "Vous reconnaissez les lieux."
    elif niveau==3:
        indice = "Sous les branches, le bruit du complexe s’éteint."
    elif niveau==2:
        indice = "L’air extérieur a une odeur de pluie."
    else:
        indice = "Vous reprenez connaissance au sous-sol. Votre nom vous échappe."
    fond = ecrans.Fond(fenetre.copy(),opacite=112)
    if preparation:
        def progres(ratio,statut):
            pygame.event.pump()
            ecrans.interlude(fenetre,fond,rubrique,titre,indice,statut,ratio)
            pygame.display.flip()
        progres(0.04,"Chargement")
        preparation(progres)
        if direct:
            return
        dessiner_jeu(jeu,joueur_pos,camera_offset)
        fond = ecrans.Fond(fenetre.copy(),opacite=95)
    debut = pygame.time.get_ticks()
    duree = 2100 if retour else 3100
    while pygame.time.get_ticks()-debut<duree:
        ecrans.interlude(fenetre,fond,rubrique,titre,indice,"Espace  Continuer")
        pygame.display.flip()
        for event in pygame.event.get():
            if evenement_interlude(event):
                return
        horloge.tick(60)



def profil_camera(niveau=None):
    return PROFILS_CAMERA.get(niveau_actuel if niveau is None else niveau, PROFILS_CAMERA[1])


def appliquer_echelle_camera():
    """Applique le recul de caméra propre au niveau sans déplacer le joueur."""
    global taille_case, cases_en_hauteur
    ancienne_taille = taille_case
    cases_en_hauteur = profil_camera()["cases"]
    taille_case = round(min(largeur,hauteur)/cases_en_hauteur)
    if ancienne_taille:
        camera_offset[:] = [offset * taille_case / ancienne_taille for offset in camera_offset]


def redimensionner_jeu(nouvelle_largeur, nouvelle_hauteur):
    global fenetre, largeur, hauteur
    global logo
    taille = (max(640, nouvelle_largeur), max(480, nouvelle_hauteur))
    flags = pygame.FULLSCREEN if plein_ecran else pygame.RESIZABLE
    fenetre = pygame.display.set_mode(taille, flags)
    largeur, hauteur = fenetre.get_size()
    appliquer_echelle_camera()
    largeur_logo = largeur // 3
    logo = pygame.transform.scale(logo_img, (largeur_logo, int(largeur_logo * logo_img.get_height() / logo_img.get_width())))

def dessiner_acteur(nom, centre, angle, foulee):
    cx, cy = centre
    pygame.draw.ellipse(fenetre, (57,49,56), (cx-taille_case*0.42, cy+taille_case*0.12, taille_case*0.86, taille_case*0.30))
    frame = (0,1,0,2)[int(foulee*2.25) % 4]
    image = atlas.acteur(nom,frame,round(taille_case*1.40),round(angle/3)*3%360)
    centrer(fenetre, image, centre)


def dessiner_jeu(jeu, joueur_pos, camera_offset,avec_impact=True):
    global spray_actif
    vue_complete = regles_partie.vision
    decor.dessiner(fenetre, camera_offset, taille_case)
    cx,cy = camera_offset
    toits = (decor.dessiner_toits(fenetre,camera_offset,taille_case,joueur_pos)
             if niveau_actuel>1 and not vue_complete else ())

    def projeter(x,y):
        return (round((x+0.5)*taille_case-cx), round((y+0.5)*taille_case-cy))

    def sous_toit(pos):
        return any(b.contient(pos) for b in toits)

    for x,y,case in decor.objets:
        actuelle = jeu[y][x]
        if actuelle != case and not (case=="T" and actuelle=="t"):
            continue
        if sous_toit((x,y)) or not est_visible(joueur_pos,(x,y),jeu):
            continue
        sx,sy = projeter(x,y)
        if case in ("S","<"):
            direction = 90 if x == 0 else -90 if x == len(jeu[0])-1 else 180 if y == len(jeu)-1 else 0
            if niveau_actuel == 2:
                porte = "portail_ouvert" if case=="<" or jardin.porte_ouverte else "portail_ferme"
            else:
                porte = "porte_ouverte" if cles_collectees >= nombre_cles else "porte_fermee"
            centrer(fenetre, atlas.sprite(porte,taille_case,direction), (sx,sy))
            continue
        if case == "T":
            nom = "piege" if actuelle=="T" else "piege_ferme"
            centrer(fenetre,atlas.sprite(nom,round(taille_case*0.93)),(sx,sy))
            continue
        nom = OBJETS[case]
        taille = round(taille_case*(0.87 if case=="C" else 0.80))
        ombre = pygame.Rect(0,0,taille*0.76,max(2,taille*0.23))
        ombre.center = (sx+1,sy+taille*0.37)
        pygame.draw.ellipse(fenetre,(60,51,59),ombre)
        balancement = round(0.055*taille_case*math.sin(instant_jeu*math.tau/240 + x+y))
        centrer(fenetre,atlas.sprite(nom,taille),(sx,sy+balancement))
        phase = (instant_jeu//12 + x*7+y*13) % 26
        if phase < 4:
            px,py = sx+taille//4,sy-taille//3
            rayon = 1+min(phase,3-phase)
            pygame.draw.line(fenetre,(247,228,182),(px-rayon,py),(px+rayon,py))
            pygame.draw.line(fenetre,(247,228,182),(px,py-rayon),(px,py+rayon))

    note = notes_positions[niveau_actuel]
    if not sous_toit(note) and est_visible(joueur_pos,note,jeu):
        centrer(fenetre,atlas.sprite("note",round(taille_case*0.76)),projeter(*note))
    if niveau_actuel==3 and not sac.stock["cle_maison"]:
        if not sous_toit(foret.cle) and est_visible(joueur_pos,foret.cle,jeu):
            centrer(fenetre,atlas.sprite("cle_maison",round(taille_case*0.79)),projeter(*foret.cle))
    if niveau_actuel==1 and est_visible(joueur_pos,porte_bleue.devant,jeu):
        nom = "porte_bleue_ouverte" if porte_bleue_ouverte else "porte_bleue"
        centrer(fenetre,atlas.sprite(nom,taille_case),projeter(*porte_bleue.position))
    if niveau_actuel==1:
        for porte in portes_service:
            if not any(est_visible(joueur_pos,p,jeu) for p in (porte.devant,porte.derriere)):
                continue
            x,y = porte.position
            nom = "service_fermee" if jeu[y][x]=="#" else "service_ouverte"
            centrer(fenetre,atlas.sprite(nom,taille_case,90 if porte.direction[0] else 0),projeter(x,y))

    if niveau_actuel == 2:
        for pos in jardin.relais:
            # Le voyant d'un relais dépasse du décor même au bord du faisceau.
            visible = vue_complete or (math.dist(joueur_pos,pos)<=9 and not a_mur_entre(joueur_pos,pos,jeu)
                                       if not jardin.cache else est_visible(joueur_pos,pos,jeu))
            if visible and not sous_toit(pos):
                nom = "relais_actif" if pos in jardin.relais_actifs else "relais_eteint"
                centrer(fenetre,atlas.sprite(nom,round(taille_case*1.15)),projeter(*pos))

    for ennemi in cibles_objets():
        if sous_toit((ennemi.x,ennemi.y)) or not est_visible(joueur_pos,(ennemi.x,ennemi.y),jeu):
            continue
        centre = projeter(ennemi.x,ennemi.y)
        nom = "habitant" if ennemi is habitant_foret else "traqueur" if ennemi.traqueur else "ennemi"
        dessiner_acteur(nom,centre,ennemi.angle,ennemi.foulee)
        if ennemi.exposition:
            x,y = centre
            t = instant_jeu//3
            for i in range(4):
                xx = x+round((0.28-i*0.17)*taille_case)
                yy = y-round((0.1+((t+i*3)%10)/26)*taille_case)
                pygame.draw.circle(fenetre,(251,156+20*(i%3),76),(xx,yy),max(1,taille_case//15))
        if ennemi.reperage and not ennemi.ralenti and not ennemi.distrait:
            charge = ennemi.reperage >= ennemi.delai_reperage
            teinte = (251,153,109) if charge else (238,205,141)
            sigle = police(None,max(17,round(taille_case*0.54))).render("!" if charge else "?",True,teinte)
            fond = sigle.get_rect(midbottom=(centre[0],round(centre[1]-taille_case*0.50))).inflate(7,2)
            pygame.draw.rect(fenetre,(48,38,47),fond,border_radius=3)
            centrer(fenetre,sigle,fond.center)
    policiers = decor.regards_police(joueur_pos,instant_jeu) if niveau_actuel==3 else ()
    for pos,angle in policiers:
        if vue_complete or not a_mur_entre(joueur_pos,pos,jeu):
            dessiner_acteur("policier",projeter(*pos),angle,0)
    dans_armoire = niveau_actuel==3 and habitant_foret.armoire is not None
    if not dans_armoire or vue_complete:
        dessiner_acteur("joueur",projeter(*joueur_pos),visee.angle,foulee_joueur)
    terrain = terrain_exterieur()
    cache = terrain is not None and terrain.cache
    if cache and not vue_complete:
        case_cache = tuple(int(v+0.5) for v in joueur_pos)
        feuillage = atlas.sprite("buisson",round(taille_case*1.12),decor.feuillages[case_cache]).copy()
        feuillage.set_alpha(165)
        centrer(fenetre,feuillage,projeter(*case_cache))
    dessiner_bouteilles(fenetre,camera_offset,toits)
    if spray_actif:
        age = pygame.time.get_ticks()-temps_spray
        spray_actif = age < duree_affichage_spray
        if spray_actif:
            dessiner_cone_spray(fenetre,age,camera_offset)
    if not vue_complete:
        eclairage.appliquer(fenetre,decor.optique,joueur_pos,camera_offset,taille_case,visee.angle,
                            jardin=niveau_actuel==2,cache=cache or dans_armoire,foret=niveau_actuel==3,
                            policiers=policiers)
    if niveau_actuel==3:
        decor.dessiner_gyrophares(fenetre,projeter,taille_case,instant_jeu,
                                lambda p:est_visible(joueur_pos,p,jeu))
    for foyer in foyers[niveau_actuel]:
        if not sous_toit(foyer.position):
            foyer.dessiner(fenetre,projeter,taille_case)
    if niveau_actuel == 2 and onde_relais:
        pos,debut = onde_relais
        age = instant_jeu-debut
        if age < duree_onde_relais:
            dessiner_onde(projeter(*pos),age)
    if dans_armoire and not vue_complete:
        fenetre.blit(ecrans.ombre_armoire(fenetre.get_size()),(0,0))
    if avec_impact:
        dessiner_impact(fenetre,instant_jeu-dernier_impact,direction_impact)


def dessiner_onde(centre,age):
    rayon = round(taille_case*(0.5+5*age/duree_onde_relais))
    if not fenetre.get_rect().inflate(2*rayon,2*rayon).collidepoint(centre):
        return
    image = pygame.Surface((2*rayon+3,2*rayon+3),pygame.SRCALPHA)
    pg_centre = image.get_rect().center
    alpha = round(145*(1-age/duree_onde_relais)**2)
    pygame.draw.circle(image,(222,161,90,alpha),pg_centre,rayon,max(1,taille_case//30))
    if rayon > taille_case:
        pygame.draw.circle(image,(242,194,115,alpha//2),pg_centre,rayon-taille_case//2,1)
    centrer(fenetre,image,centre)

def deplacement_valide(jeu, pos):
    # La collision suit les épaules, centrées dans la case du sprite.
    for y in (math.floor(pos[1]+0.18),math.floor(pos[1]+0.82)):
        for x in (math.floor(pos[0]+0.18),math.floor(pos[0]+0.82)):
            if not (0 <= y < len(jeu) and 0 <= x < len(jeu[0])) or jeu[y][x] == "#":
                return False
    return True


def centres_corps(exclu=None):
    corps = [(e.x,e.y) for e in liste_ennemis if e is not exclu]
    if niveau_actuel==3 and foret:
        corps.extend(foret.policiers)
        if habitant_foret is not exclu and not habitant_foret.hors_combat:
            corps.append((habitant_foret.x,habitant_foret.y))
    if exclu is not None:
        corps.append(joueur_pos)
    return corps


def bouger(grille,position,dx,dy,vitesse,corps=()):
    if dx and dy:
        vitesse /= math.sqrt(2)
    if dx and deplacement_valide(grille,(position[0]+dx*vitesse,position[1])):
        position[0] += dx*vitesse*fraction_avance(position,(position[0]+dx*vitesse,position[1]),corps)
    if dy and deplacement_valide(grille,(position[0],position[1]+dy*vitesse)):
        position[1] += dy*vitesse*fraction_avance(position,(position[0],position[1]+dy*vitesse),corps)


def decalage_souris(souris, visee_active=False):
    if souris is None:
        return 0,0
    dx,dy = 2*souris[0]/largeur-1,2*souris[1]/hauteur-1
    profil = profil_camera()
    amplitude = profil["regard_visee"] if visee_active else profil["regard"]
    facteur = amplitude*taille_case/max(1,math.hypot(dx,dy))
    return dx*facteur,dy*facteur


def mettre_a_jour_camera(joueur_pos, instantanee=False, souris=None, visee_active=False):
    axes = zip(joueur_pos,(largeur,hauteur),(len(jeu[0]),len(jeu)),camera_offset,
               decalage_souris(souris,visee_active))
    offsets = []
    for coord,vue,cases,offset,regard in axes:
        limite = max(0,cases*taille_case-vue)
        cible = max(0,min((coord+0.5)*taille_case-vue/2+regard,limite))
        nouveau = cible if instantanee else offset+(cible-offset)*profil_camera()["suivi"]
        offsets.append(max(0,min(nouveau,limite)))
    camera_offset[:] = offsets

def echelle_interface():
    return max(0.76, min(1.65, hauteur / 800, largeur / 1280))


def plaque(surface, rect, selection=False):
    couleur = (200,166,110) if selection else (107,100,114)
    pygame.draw.rect(surface,(18,18,26),rect.move(1,2),border_radius=3)
    pygame.draw.rect(surface,(43,37,48) if selection else (33,31,42),rect,border_radius=3)
    pygame.draw.rect(surface,couleur,rect,1,border_radius=3)
    pygame.draw.line(surface,(82,73,83),(rect.left+3,rect.top+2),(rect.right-4,rect.top+2))
    if selection:
        pygame.draw.line(surface,(238,199,129),(rect.left+5,rect.bottom-3),(rect.right-6,rect.bottom-3),2)


def dessiner_inventaire(surface):
    u = echelle_interface()
    taille, espace, marge = round(46*u),round(4*u),round(15*u)
    haut = surface.get_height()-marge-taille
    petit = max(12,round(16*u))
    retrait, chiffre = max(3,round(4*u)),round(12*u)
    for i,nom in enumerate(sac.cases):
        rect = pygame.Rect(marge+i*(taille+espace),haut,taille,taille)
        selection = i==index_case_selectionnee
        plaque(surface,rect,selection)
        interieur = rect.inflate(-2*retrait,-2*retrait)
        numero = pygame.Rect(interieur.left,interieur.top,chiffre,chiffre)
        ecrans.poser_texte(surface,numero,str(i+1),petit,(217,190,144) if selection else (151,143,155),"topleft")
        if nom:
            quantite = pygame.Rect(interieur.left,interieur.bottom-chiffre,interieur.w,chiffre)
            icone = pygame.Rect(numero.right+1,interieur.top,interieur.right-numero.right-1,quantite.top-interieur.top-1)
            centrer(surface,atlas.sprite(nom,min(icone.size)),icone.center)
            ecrans.poser_texte(surface,quantite,str(sac.stock[nom]),petit,(242,231,207),"bottomright")
    touche = libelle_touche(touche_inventaire())
    libelle = t("{touche}  Inventaire",touche=touche)
    zone = pygame.Rect(marge,0,len(sac.cases)*(taille+espace)-espace,round(18*u))
    zone.bottom = haut-max(4,espace+1)
    return ecrans.poser_texte(surface,zone,libelle,petit,(207,196,199),"bottomleft").top

def placer_cles(jeu, nombre_cles):
    """Place les clés comme une progression d'ouverture, pas comme trois tâches identiques.

    La première est assez proche pour sécuriser la découverte du labyrinthe.
    Les deux suivantes obligent ensuite à lire les raccourcis et à composer avec
    les patrouilles. Les positions restent entièrement variables d'une partie à
    l'autre.
    """
    depart = (len(jeu[0]) // 2, len(jeu) // 2)
    distances = distances_depuis(jeu, depart)
    disponibles = {pos: d for pos, d in distances.items()
                   if d > 0 and jeu[pos[1]][pos[0]] == " "}
    distance_max = max(distances.values())
    objectifs = (
        min(20, distance_max*0.18),
        distance_max*0.46,
        distance_max*0.76,
    )
    cles = []
    for ordre in range(min(nombre_cles, len(disponibles))):
        objectif = objectifs[min(ordre,len(objectifs)-1)]
        # Éviter que deux clés tombent dans le même petit embranchement. Le
        # bruit aléatoire ne sert qu'à garder des parties différentes à score égal.
        distances_cles = [distances_depuis(jeu,cle) for cle in cles]
        notes = []
        for position,distance in disponibles.items():
            ecart = min((carte.get(position,0) for carte in distances_cles),default=distance_max)
            penalite = max(0, 14-ecart)*3.5
            notes.append((abs(distance-objectif)+penalite+random.random()*1.6,position))
        notes.sort(key=lambda entree:entree[0])
        # Plusieurs très bons candidats gardent la rejouabilité sans annuler la
        # courbe de distance voulue.
        _,(x,y) = random.choice(notes[:min(18,len(notes))])
        jeu[y][x] = "C"
        cles.append((x,y))
        del disponibles[x,y]
    return cles

def placer_reserves(jeu, nombre, signe, proche, loin):
    depart = (len(jeu[0])//2,len(jeu)//2)
    d = distances_depuis(jeu,depart)
    disponibles = [p for p in d if d[p] > 3 and jeu[p[1]][p[0]] == " "]
    proches = [p for p in disponibles if proche <= d[p] <= loin]
    for i in range(min(nombre,len(disponibles))):
        if i == 0:
            candidats = proches
        else:
            distance_min = max(loin+6, max(d.values())*0.40)
            candidats = [p for p in disponibles if d[p] >= distance_min]
        x,y = random.choice(candidats or disponibles)
        jeu[y][x] = signe
        disponibles.remove((x,y))


def placer_sprays(jeu, nombre_sprays):
    placer_reserves(jeu,nombre_sprays,"P",5,11)


def placer_bouteilles(jeu, nombre):
    placer_reserves(jeu,nombre,"V",11,20)


def placer_objet_pres_de(jeu, origine, signe, minimum=2, maximum=5):
    """Pose un objet de leçon de jeu près d'un moment important du parcours."""
    accessibles = distances_depuis(jeu,origine,maximum)
    candidats = [position for position,distance in accessibles.items()
                 if minimum<=distance<=maximum and jeu[position[1]][position[0]]==" "]
    if not candidats:
        return None
    position = random.choice(candidats)
    jeu[position[1]][position[0]] = signe
    return position


def dessiner_barre_endurance(surface):
    u = echelle_interface()
    marge = round(15*u)
    rect = pygame.Rect(0,0,round(202*u),round(43*u))
    rect.bottomright = (surface.get_width()-marge,surface.get_height()-marge)
    plaque(surface,rect)
    def pt(x,y):
        return (rect.x+round(x*u),rect.y+round(y*u))
    petit = max(13,round(17*u))
    rail = pygame.Rect(*pt(9,26),round(126*u),max(4,round(6*u)))
    legende = pygame.Rect(*pt(9,5),rail.w,rail.top-pt(9,5)[1]-max(3,round(4*u)))
    ecrans.poser_texte(surface,legende,"SOUFFLE",petit,(197,197,186),"bottomleft")
    pygame.draw.rect(surface,(73,68,72),rail)
    ratio = endurance_actuelle/endurance_max
    teinte = (132,193,166) if ratio>0.25 and not jambe_blessee else (227,162,100)
    pygame.draw.rect(surface,teinte,(rail.x,rail.y,round(rail.w*ratio),rail.h))
    for i in range(vies_max):
        x = 151+i*24
        coeur = [(0,2),(3,0),(6,2),(8,4),(10,2),(13,0),(16,2),(16,7),(8,15),(0,7)]
        points = [pt(x+dx,14+dy) for dx,dy in coeur]
        pygame.draw.polygon(surface,(206,128,134) if i<vies else (64,51,63),points)
        pygame.draw.polygon(surface,(239,190,178) if i<vies else (122,92,107),points,1)
    if jambe_blessee or protection>duree_protection-83:
        info = "Jambe blessée  ·  Bandage nécessaire" if jambe_blessee else "Touché ! Éloigne-toi."
        texte = ecrans.texte_ajuste(info,petit,(248,207,181),surface.get_width()//2-marge-12,round(19*u))
        zone = texte.get_rect(bottomright=(rect.right,rect.y-8)).inflate(12,6)
        zone.right = rect.right
        plaque(surface,zone)
        centrer(surface,texte,zone.center)
        return zone.top
    return rect.top

def afficher_fps(surface, horloge):
    font = police(None, 36)
    fps = int(horloge.get_fps())
    fps_text = font.render(f"FPS: {fps}", True, blanc)
    surface.blit(fps_text, (10, 10))

def panneau_cles(surface):
    u = echelle_interface()
    marge = round(15*u)
    rect = pygame.Rect(0,marge,round(122*u),round(56*u))
    rect.right = surface.get_width()-marge
    return rect


def dessiner_compteur_cles(surface, cles_collectees, nombre_cles_total):
    u = echelle_interface()
    rect = panneau_cles(surface)
    plaque(surface,rect)
    centrer(surface,atlas.sprite("cle",round(31*u)),(rect.left+round(24*u),rect.centery))
    x = rect.x+round(46*u)
    largeur_texte = rect.right-round(8*u)-x
    libelle = pygame.Rect(x,rect.y+round(5*u),largeur_texte,round(18*u))
    compteur = pygame.Rect(x,rect.y+round(26*u),largeur_texte,round(23*u))
    petit = max(13,round(16*u))
    ecrans.poser_texte(surface,libelle,"CLÉS",petit,(205,181,139),"midleft")
    ecrans.poser_texte(surface,compteur,f"{cles_collectees} / {nombre_cles_total}",max(20,round(25*u)),
                      (242,230,204),"midleft")
    x,y = (int(coord+0.5) for coord in joueur_pos)
    manque = nombre_cles_total-cles_collectees
    if manque and jeu[y][x]=="S":
        indice = t("Il manque 1 clé") if manque==1 else t("Il manque {n} clés",n=manque)
        texte = ecrans.texte_ajuste(indice,petit,(242,230,204),surface.get_width()//2-28,round(19*u))
        bande = texte.get_rect().inflate(12,6)
        bande.topright = (rect.right,rect.bottom+5)
        plaque(surface,bande)
        centrer(surface,texte,bande.center)


def touche_relais():
    # Les quatre directions peuvent être personnalisées. E reste le choix
    # normal. Choisir une touche libre si elle sert déjà à se déplacer.
    mouvements = controles.values()
    return next(k for k in (pygame.K_e,pygame.K_RETURN,pygame.K_KP_ENTER,pygame.K_f,pygame.K_r)
                if k not in mouvements)


def dessiner_etat_jardin(surface,limite_basse):
    if jardin.piege:
        return
    proche = jardin.relais_a_portee(joueur_pos)
    a_la_grille = math.dist(joueur_pos,jardin.sortie)<=2.4
    total = len(jardin.relais_actifs)
    teinte = (152,210,169) if jardin.porte_ouverte else (229,198,140)
    info = ""
    if jardin.attente_trou:
        info = "Le sol cède !"
    elif proche in jardin.relais_actifs:
        info = t("Générateur en marche  ·  {n} / {total}",n=total,total=RELAIS_REQUIS)
    elif proche and not jardin.relais_est_deverrouille(proche):
        info = t("Relais verrouillé  ·  démarre l’autre générateur")
    elif proche and jardin.mode_relais(proche)=="calibrer":
        if jardin.calibrage:
            info = t("Calibre le signal  ·  {appuis} / {total}",appuis=jardin.calibrage.appuis,total=APPUIS_CALIBRAGE)
        else:
            info = t("Appuie vite sur {touche}  ·  Calibrer le signal",touche=libelle_touche(touche_relais()))
    elif proche:
        info = t("Maintiens {touche}  ·  Démarrer le générateur",touche=libelle_touche(touche_relais()))
    elif a_la_grille:
        info = ("Grille ouverte" if jardin.porte_ouverte else
                t("Grille hors tension  ·  {n} / {total}",n=total,total=RELAIS_REQUIS))
    elif jardin.cache:
        info = "À couvert"
    elif jardin.ralenti:
        info = "Tu sors du feuillage…"
    bande = None
    if info:
        bande = dessiner_invite(surface,info,67,jardin.progression_relais,teinte,limite_basse)
    if jardin.attente_trou:
        anneau = pygame.Rect(0,0,taille_case,taille_case)
        anneau.center = centre_joueur_ecran()
        pygame.draw.arc(surface,(236,189,125),anneau,math.pi/2,
                        math.pi/2+math.tau*jardin.attente_trou/DUREE_TROU,max(2,taille_case//13))
    return bande


def dessiner_invite(surface,info,bas,progression=0,teinte=(229,198,140),limite_basse=None):
    u = echelle_interface()
    w,h = surface.get_size()
    padx,pady = round(12*u),round(6*u)
    texte = ecrans.texte_ajuste(info,max(15,round(19*u)),(242,224,185),w-4*padx,round(23*u))
    fond = texte.get_rect().inflate(2*padx,2*pady)
    if progression:
        fond.height += round(9*u)
    pied = h-round(bas*u)
    fond.midbottom = (w//2,min(pied,limite_basse) if limite_basse is not None else pied)
    plaque(surface,fond)
    centrer(surface,texte,(fond.centerx,fond.top+pady+texte.get_height()//2))
    if progression:
        rail = pygame.Rect(fond.left+round(8*u),fond.bottom-round(9*u),
                           fond.w-round(16*u),max(3,round(4*u)))
        pygame.draw.rect(surface,(74,67,71),rail)
        pygame.draw.rect(surface,teinte,(rail.x,rail.y,round(rail.w*progression),rail.h))
    return fond


def dessiner_interface():
    u = echelle_interface()
    espace = round(8*u)
    limite = min(dessiner_inventaire(fenetre),dessiner_barre_endurance(fenetre))-espace
    if niveau_actuel==2:
        jardin_info = dessiner_etat_jardin(fenetre,limite)
        if jardin_info:
            limite = jardin_info.top-espace
    elif niveau_actuel==1:
        dessiner_compteur_cles(fenetre,cles_collectees,nombre_cles)
    if prise:
        ecrans.saisir(fenetre,prise,limite_basse=limite)
    elif niveau_actuel==2 and jardin.piege:
        ecrans.saisir(fenetre,jardin.piege,titre="Pris au piège",limite_basse=limite)
    else:
        cible = interaction_proche()
        if cible:
            libelle = {"note":"Lire le document","cle":"Prendre la clé","porte":"Déverrouiller B-04",
                       "armoire":"Se cacher dans l’armoire","sortir_armoire":"Sortir de l’armoire",
                       "service_fermee":"Ouvrir la porte","service_ouverte":"Fermer la porte"}[cible]
            touche = libelle_touche(touche_relais())
            invite = ("Porte B-04 verrouillée" if cible=="porte" and not sac.stock["cle_maison"]
                      else f"{touche}  ·  {t(libelle)}")
            dessiner_invite(fenetre,invite,106,limite_basse=limite)
    if ramassages:
        compteur = panneau_cles(fenetre)
        centre_cle = (compteur.x+round(24*u),compteur.centery)
        for effet in ramassages:
            effet.dessiner(fenetre,atlas,camera_offset,taille_case,instant_jeu,centre_cle)


def case_du_point(pos):
    return tuple(math.floor(v+0.5) for v in pos)


def initialiser_ennemis(jeu,nombre_ennemis,depart=None,secteurs=(),traqueurs=False,occupes=(),eviter=()):
    if nombre_ennemis <= 0:
        return []
    depart = depart or (len(jeu[0]) // 2, len(jeu) // 2)
    sortie = next(((x,y) for y,row in enumerate(jeu) for x,c in enumerate(row) if c=="S"), depart)
    cases = [(x,y) for y,row in enumerate(jeu) for x,c in enumerate(row)
             if c==" " and math.dist((x,y),depart)>=13 and math.dist((x,y),sortie)>=4
             and all(math.dist((x,y),p)>=1 for p in occupes)
             and all(math.dist((x,y),p)>=10 for p in eviter)]
    random.shuffle(cases)
    positions = []
    for i in range(nombre_ennemis):
        libres = [p for p in cases if all(math.dist(p,autre)>=9 for autre in positions)]
        if not libres:
            break
        champ = distances_depuis(jeu,secteurs[i],13) if i<len(secteurs) else {}
        proches = [p for p in libres if 6 <= champ.get(p,0) <= 13]
        positions.append((proches or libres)[0])
    return [Ennemi(*pos,traqueur=traqueurs) for pos in positions]

def avancer_ennemi(ennemi, jeu, dx, dy, vitesse):
    distance = math.hypot(dx, dy)
    if distance < 0.02:
        return False
    if ennemi.exposition:
        vitesse *= 0.28
    facteur = min(1, vitesse / distance)
    avant = (ennemi.x, ennemi.y)
    nx, ny = ennemi.x + dx * facteur, ennemi.y + dy * facteur
    corps = centres_corps(ennemi)
    if deplacement_valide(jeu, (nx, ennemi.y)):
        ennemi.x += (nx-ennemi.x)*fraction_avance(avant,(nx,ennemi.y),corps)
    if deplacement_valide(jeu, (ennemi.x, ny)):
        ennemi.y += (ny-ennemi.y)*fraction_avance((ennemi.x,ennemi.y),(ennemi.x,ny),corps)
    ax, ay = ennemi.x - avant[0], ennemi.y - avant[1]
    if abs(ax) + abs(ay) < 0.001:
        return False
    ennemi.angle = math.degrees(math.atan2(ay, ax))
    ennemi.foulee += math.hypot(ax, ay)
    return True


def patrouiller(ennemi, jeu):
    position = (ennemi.x,ennemi.y)
    if ennemi.cases_patrouille is None:
        autour = distances_depuis(jeu,ennemi.zone_patrouille,6)
        ennemi.cases_patrouille = tuple(p for p,d in autour.items() if d>=2 and jeu[p[1]][p[0]] not in "OT")
    if ennemi.pas_patrouille:
        ennemi.pas_patrouille -= 1
        return
    if ennemi.but_patrouille is None:
        options = [p for p in ennemi.cases_patrouille if math.dist(position,p)>=2.5]
        ennemi.but_patrouille = random.choice(options) if options else ennemi.zone_patrouille
    if math.dist(position,ennemi.but_patrouille) < 0.12:
        ennemi.but_patrouille = None
        ennemi.pas_patrouille = random.randint(7,22)
    elif not suivre_cible(ennemi,jeu,ennemi.but_patrouille,ennemi.vitesse_patrouille,limite=62):
        ennemi.but_patrouille = None
        ennemi.pas_patrouille = random.randint(4,12)


def suivre_cible(ennemi,jeu,cible,vitesse,limite=26):
    if cible is None:
        return False
    avant = (ennemi.x,ennemi.y)
    distance = math.dist(avant,cible)
    if distance < 0.035:
        return False
    but = case_du_point(cible)
    if ennemi.but_route != but:
        ennemi.chemin.clear()
        ennemi.but_route = but
    while ennemi.chemin and math.dist(avant,ennemi.chemin[0])<0.035:
        ennemi.chemin.popleft()
    if ennemi.chemin:
        x,y = ennemi.chemin[0]
        if avancer_ennemi(ennemi,jeu,x-ennemi.x,y-ennemi.y,vitesse):
            return True
        ennemi.chemin.clear()
    avance = False
    if not a_mur_entre(avant,cible,jeu):
        avance = avancer_ennemi(ennemi,jeu,cible[0]-ennemi.x,cible[1]-ennemi.y,vitesse)
        if distance-math.dist((ennemi.x,ennemi.y),cible)>vitesse*0.25:
            return True
    if not ennemi.delai_route:
        ennemi.chemin = itineraire(jeu,case_du_point((ennemi.x,ennemi.y)),but,limite)
        ennemi.delai_route = 9
    return avance or bool(ennemi.chemin)


def alerter_par_bruit(jeu,ennemis,position):
    audibles = distances_depuis(jeu,position,15)
    for ennemi in ennemis:
        if case_du_point((ennemi.x,ennemi.y)) in audibles:
            ennemi.bruit = position
            ennemi.temps_bruit = 210


def chercher_joueur(ennemi,jeu):
    derniere = ennemi.derniere_pos_joueur
    position = ennemi.x,ennemi.y
    recherche = ennemi.but_recherche
    if ennemi.traqueur and derniere is not None:
        if recherche is None and math.dist(position,derniere)<0.18:
            recherche = case_du_point(derniere)
        if recherche is not None and math.dist(position,recherche)<0.75:
            autour = distances_depuis(jeu,case_du_point(derniere),4)
            choix = [p for p,d in autour.items() if d>=2 and math.dist(p,position)>1]
            recherche = random.choice(choix) if choix else derniere
        ennemi.but_recherche = recherche
    suivre_cible(ennemi,jeu,recherche or derniere,ennemi.vitesse_poursuite*0.86)


def gerer_effets_ennemi(ennemi,jeu,limite=26):
    if ennemi.recul:
        ennemi.recul -= 1
        return True
    if ennemi.ralenti and pygame.time.get_ticks()-ennemi.temps_ralenti>=2400:
        ennemi.ralenti = False
    if ennemi.distrait:
        ennemi.temps_distraction -= 1
        if ennemi.temps_distraction>0:
            suivre_cible(ennemi,jeu,ennemi.derniere_pos_joueur,
                         vitesse_ralenti if ennemi.ralenti else ennemi.vitesse_patrouille,limite)
            return True
        ennemi.distrait = False
        ennemi.derniere_pos_joueur = None
    if ennemi.ralenti:
        suivre_cible(ennemi,jeu,ennemi.derniere_pos_joueur,vitesse_ralenti,limite)
        return True
    return False


def deplacer_ennemis(jeu,liste_ennemis,joueur_pos,cache=False,e_enfoncee=False,poursuite_habitant=False):
    global est_en_poursuite, temps_perdu_vue, vies, protection, prise
    if prise:
        return None
    protection = max(0, protection - 1)
    masque = cache or regles_partie.ignorer
    poursuit = poursuite_habitant
    for ennemi in liste_ennemis:
        ennemi.delai_route = max(0,ennemi.delai_route-1)
        ennemi.temps_bruit = max(0,ennemi.temps_bruit-1)
        if regles_partie.ignorer or (cache and not ennemi.traqueur):
            ennemi.reperage = ennemi.temps_memoire = 0
            if not ennemi.distrait:
                ennemi.derniere_pos_joueur = None
        if gerer_effets_ennemi(ennemi,jeu):
            continue

        if not masque and ennemi.peut_voir_joueur(joueur_pos, jeu):
            delai = ennemi.delai_reperage
            ennemi.reperage = delai if ennemi.temps_memoire else min(delai,ennemi.reperage+1)
            dx, dy = joueur_pos[0] - ennemi.x, joueur_pos[1] - ennemi.y
            ennemi.angle = math.degrees(math.atan2(dy, dx))
            if ennemi.reperage < delai:
                continue
            poursuit = True
            ennemi.derniere_pos_joueur = joueur_pos[:]
            ennemi.but_recherche = None
            ennemi.temps_memoire = ennemi.duree_memoire_max
            suivre_cible(ennemi,jeu,ennemi.derniere_pos_joueur,ennemi.vitesse_poursuite)
        else:
            ennemi.reperage = 0
            if ennemi.temps_memoire > 0:
                ennemi.temps_memoire -= 1
                chercher_joueur(ennemi,jeu)
            elif ennemi.temps_bruit:
                if math.dist((ennemi.x,ennemi.y),ennemi.bruit) < 0.18:
                    ennemi.temps_bruit = 0
                else:
                    suivre_cible(ennemi,jeu,ennemi.bruit,ennemi.vitesse_poursuite*0.65)
            else:
                ennemi.derniere_pos_joueur = None
                patrouiller(ennemi, jeu)

    if poursuit:
        temps_perdu_vue = 0
        if not est_en_poursuite:
            est_en_poursuite = True
            if musique_poursuite:
                if canal_foret:
                    canal_foret.set_volume(volume*0.27)
                else:
                    pygame.mixer.music.pause()
                musique_poursuite.play(-1)
    elif est_en_poursuite:
        temps_perdu_vue += 1
        if regles_partie.ignorer or temps_perdu_vue >= delai_arret_musique:
            est_en_poursuite = False
            if musique_poursuite:
                musique_poursuite.stop()
                if canal_foret:
                    canal_foret.set_volume(volume*0.83)
                else:
                    pygame.mixer.music.unpause()

    if not masque and not protection and not regles_partie.invincible:
        for ennemi in liste_ennemis:
            if ennemi.reperage<ennemi.delai_reperage or ennemi.ralenti or ennemi.distrait or ennemi.recul:
                continue
            if verifier_collision_ennemis(joueur_pos, (ennemi,)) and not a_mur_entre(joueur_pos, (ennemi.x, ennemi.y), jeu):
                if ennemi.traqueur:
                    prise = Prise(ennemi,e_enfoncee,restant=difficulte.temps_prise,impulsion=difficulte.impulsion)
                    if son_prise:
                        son_prise.set_volume(volume*0.77)
                        son_prise.play()
                    break
                vies -= 1
                subir_impact("zombie",ennemi)
                if not vies:
                    return "game_over"
                protection = duree_protection
                ennemi.recul = 45
                ennemi.reperage = ennemi.temps_memoire = 0
                ennemi.derniere_pos_joueur = None
                break
    return None


def subir_impact(nature,ennemi,sonore=True):
    global dernier_impact,direction_impact
    dernier_impact = instant_jeu
    dx,dy = joueur_pos[0]-ennemi.x,joueur_pos[1]-ennemi.y
    norme = math.hypot(dx,dy)
    direction_impact = (dx/norme,dy/norme) if norme else (0,1)
    son = son_impact(nature) if sonore else None
    if son:
        son.set_volume(volume*0.92)
        son.play()


def montrer_dernier_impact(duree):
    dessiner_jeu(jeu,joueur_pos,camera_offset,avec_impact=False)
    image = fenetre.copy()
    debut = pygame.time.get_ticks()
    while pygame.time.get_ticks()-debut<duree:
        for event in pygame.event.get():
            evenement_interlude(event)
        age = (pygame.time.get_ticks()-debut)*60//1000
        # Le décor reste figé au contact, seule la secousse avance.
        if image.get_size()!=fenetre.get_size():
            dessiner_jeu(jeu,joueur_pos,camera_offset,avec_impact=False)
            image = fenetre.copy()
        fenetre.blit(image,(0,0))
        dessiner_impact(fenetre,age,direction_impact)
        pygame.display.flip()
        horloge.tick(60)


def avancer_prise():
    global prise,protection,vies
    if regles_partie.invincible or regles_partie.ignorer or prise.avancer():
        ennemi = prise.ennemi
        ennemi.recul = 110
        ennemi.reperage = ennemi.temps_memoire = ennemi.temps_bruit = 0
        ennemi.derniere_pos_joueur = ennemi.but_recherche = None
        ennemi.chemin.clear()
        protection = 114
        prise = None
        return None
    if not prise.restant:
        subir_impact("morsure",prise.ennemi)
        prise = None
        vies = 0
        return "morsure"
    return None


def verifier_collision_ennemis(joueur_pos, liste_ennemis):
    return any(math.dist(joueur_pos, (ennemi.x, ennemi.y)) <= 0.68 for ennemi in liste_ennemis)


def est_dans_cone(pos_joueur, pos_cible, angle_vue, longueur_cone, ouverture=60):
    dx = pos_cible[0] - pos_joueur[0]
    dy = pos_cible[1] - pos_joueur[1]
    
    distance = math.sqrt(dx*dx + dy*dy)
    if distance > longueur_cone:
        return False
        
    angle_cible = (math.degrees(math.atan2(dy, dx)) + 360) % 360
    
    diff_angle = (angle_cible - angle_vue + 180) % 360 - 180
    
    return abs(diff_angle) <= ouverture / 2

def est_visible(joueur_pos, case_pos, jeu):
    """Vérifie si une case est visible (dans le cône ou le cercle proche, et pas de mur entre)"""
    if regles_partie.vision:
        return True
    joueur_x, joueur_y = joueur_pos
    case_x, case_y = case_pos

    dx = case_x - joueur_x
    dy = case_y - joueur_y
    distance = math.sqrt(dx*dx + dy*dy)

    terrain = terrain_exterieur()
    proche,portee = portees(niveau_actuel==2,terrain is not None and terrain.cache,niveau_actuel==3)
    if distance <= proche:
        return not a_mur_entre(joueur_pos, case_pos, jeu)

    if not est_dans_cone(joueur_pos,case_pos,visee.angle,portee,2*DEMI_ANGLE):
        return False

    return not a_mur_entre(joueur_pos, case_pos, jeu)

def a_mur_entre(joueur_pos, case_pos, jeu):
    """Parcourt les cases traversées par le segment entre les deux centres."""
    x0, y0 = joueur_pos[0] + 0.5, joueur_pos[1] + 0.5
    x1, y1 = case_pos[0] + 0.5, case_pos[1] + 0.5
    x, y = math.floor(x0), math.floor(y0)
    fin_x, fin_y = math.floor(x1), math.floor(y1)
    dx, dy = x1 - x0, y1 - y0
    pas_x, pas_y = (1 if dx >= 0 else -1), (1 if dy >= 0 else -1)
    intervalle_x = 1 / abs(dx) if dx else math.inf
    intervalle_y = 1 / abs(dy) if dy else math.inf
    t_x = abs((x + (pas_x > 0) - x0) / dx) if dx else math.inf
    t_y = abs((y + (pas_y > 0) - y0) / dy) if dy else math.inf

    def mur_en(cx, cy):
        return not (0 <= cy < len(jeu) and 0 <= cx < len(jeu[0])) or jeu[cy][cx] == "#"

    while not mur_en(x, y):
        if (x, y) == (fin_x, fin_y):
            return False
        # Une diagonale ne permet pas de voir entre deux coins de murs qui se touchent.
        if x != fin_x and y != fin_y and math.isclose(t_x, t_y, rel_tol=0, abs_tol=1e-10):
            if mur_en(x + pas_x, y) and mur_en(x, y + pas_y):
                return True
            x, y = x + pas_x, y + pas_y
            t_x, t_y = t_x + intervalle_x, t_y + intervalle_y
        elif x != fin_x and (y == fin_y or t_x < t_y):
            x += pas_x
            t_x += intervalle_x
        else:
            y += pas_y
            t_y += intervalle_y
    return True


def libelle_touche(code):
    speciales = {pygame.K_RETURN:"Entrée",pygame.K_KP_ENTER:"Entrée pavé",pygame.K_TAB:"Tab",
                 pygame.K_UP:"Haut",pygame.K_DOWN:"Bas",pygame.K_LEFT:"Gauche",pygame.K_RIGHT:"Droite",
                 pygame.K_SPACE:"Espace",pygame.K_ESCAPE:"Échap",
                 pygame.K_LSHIFT:"Maj gauche",pygame.K_RSHIFT:"Maj droite"}
    return t(speciales[code]) if code in speciales else pygame.key.name(code).upper()


def touche_inventaire():
    return next(k for k in (pygame.K_TAB,pygame.K_i,pygame.K_b,pygame.K_F2,pygame.K_F3)
                if k not in controles.values())


def ouvrir_inventaire(code):
    return code==touche_inventaire() or (code==pygame.K_i and code not in controles.values())


def afficher_menu_pause():
    pygame.mouse.set_visible(True)
    fond = ecrans.Fond(fenetre.copy(),opacite=92)
    choix_pause = (("Continuer","Reprendre"),("Inventaire","Inventaire"),("Paramètres","Paramètres"),
                   ("Recommencer","Recommencer"),("Menu Principal","Menu principal"),("Quitter","Quitter"))
    selection = None
    while True:
        fond.dessiner(fenetre)
        ui = ecrans.Cadre(fenetre,1040,540)
        ui.panneau(0,0,410,540)
        ui.texte("Pause",31,24,65,titre=True,limite=343,hauteur=71)
        lieu = t(TITRES_NIVEAUX[niveau_actuel])
        ui.texte(t("Niveau {niveau}  ·  {lieu}",niveau=niveau_actuel,lieu=lieu),
                 36,111,25,ecrans.ACCENT,limite=338,hauteur=30)
        boutons = []
        for i,(action,nom) in enumerate(choix_pause):
            rect = ui.bouton(nom,36,159+i*52,338,43,actif=i==selection,primaire=i==0)
            boutons.append((rect,action))
        ui.texte("Échap  Reprendre",36,492,23,ecrans.DISCRET)
        pygame.display.flip()
        for event in pygame.event.get():
            resultat,selection = gerer_evenement(event,boutons,selection)
            if resultat=="Inventaire":
                afficher_inventaire(fond)
                break
            if resultat=="actualiser":
                break
            if resultat:
                return "Continuer" if resultat=="escape" else resultat
        horloge.tick(60)


def afficher_inventaire(fond=None):
    global index_case_selectionnee
    fond = fond or ecrans.Fond(fenetre.copy(),opacite=112)
    produits = tuple(sac.recettes)
    recette_selectionnee = 0
    message,fin_message = "",0
    fini = False
    while not fini:
        fond.dessiner(fenetre)
        ui = ecrans.Cadre(fenetre,875,460)
        ui.panneau(0,0,875,460)
        ui.texte("Inventaire",27,20,46,titre=True,limite=332,hauteur=50)
        ui.texte("Fabrication",391,24,31,titre=True,limite=440,hauteur=43)
        inventaire_slots = {}
        bouton_bandage = None
        for i,(nom,libelle) in enumerate(NOMS.items()):
            y = 81+i*44
            qty = sac.stock[nom]
            slot = sac.cases.index(nom) if nom in sac.cases else None
            rect = ui.rect(25,y,336,43)
            pygame.draw.rect(fenetre,ecrans.TUILE,rect,border_radius=4)
            pygame.draw.rect(fenetre,ecrans.LIGNE,rect,1,border_radius=4)
            centrer(fenetre,atlas.sprite(nom,ui.pixel(28)),ui.rect(48,y+21,1,1).topleft)
            ui.texte(libelle,73,y+21,22,ecrans.CLAIR if qty else ecrans.DISCRET,
                     "midleft",limite=200,hauteur=26)
            ui.texte(f"× {qty}",349,y+21,22,ecrans.ACCENT if qty else ecrans.DISCRET,
                     "midright",limite=43,hauteur=26)
            if slot is not None:
                inventaire_slots[nom] = rect
                ui.texte(str(slot+1),288,y+21,22,ecrans.ACCENT if slot==index_case_selectionnee else ecrans.DISCRET,
                         "center",limite=18,hauteur=26)

        boutons_craft = []
        for i,produit in enumerate(produits):
            y = 81+152*i
            disponible = sac.peut_fabriquer(produit)
            bord = ui.rect(385,y,464,137)
            pygame.draw.rect(fenetre,ecrans.CREUX,bord,border_radius=5)
            pygame.draw.rect(fenetre,ecrans.ACCENT if i==recette_selectionnee else ecrans.LIGNE,bord,1,border_radius=5)
            ui.texte(NOMS[produit],437,y+26,28,ancre="midleft",limite=395,hauteur=33)
            centrer(fenetre,atlas.sprite(produit,ui.pixel(28)),ui.rect(409,y+26,1,1).topleft)
            for j,(ingredient,quantite) in enumerate(sac.recettes[produit].items()):
                bx = 398+j*143
                case = ui.rect(bx,y+49,135,31)
                pygame.draw.rect(fenetre,ecrans.TUILE,case,border_radius=3)
                centrer(fenetre,atlas.sprite(ingredient,ui.pixel(18)),ui.rect(bx+13,y+64,1,1).topleft)
                teinte = ecrans.VERT if sac.stock[ingredient]>=quantite else ecrans.DISCRET
                ui.texte(NOMS[ingredient],bx+26,y+64,20,teinte,"midleft",
                         limite=72 if quantite>1 else 100,hauteur=23)
                if quantite>1:
                    ui.texte(f"×{quantite}",bx+128,y+64,18,teinte,"midright",limite=25,hauteur=23)
            boutons_craft.append(ui.bouton("Fabriquer",683,y+89,151,33,primaire=disponible,
                                            disponible=disponible,centre=True))
        retour = ui.bouton("Fermer",706,395,143,43,centre=True)
        if sac.stock["bandage"] and (vies<vies_max or jambe_blessee):
            bouton_bandage = ui.bouton("Utiliser un bandage",470,395,220,43,centre=True)
        aide = "Haut / Bas  Choisir    Entrée  Fabriquer" if pygame.time.get_ticks()>=fin_message else message
        ui.texte(aide,26,415,25,ecrans.DISCRET if aide!=message else ecrans.ACCENT,
                 "midleft",limite=420,hauteur=31)

        pygame.display.flip()
        for event in pygame.event.get():
            fabrication = None
            if event.type==pygame.QUIT:
                raise SystemExit
            if event.type==pygame.VIDEORESIZE and not plein_ecran and event.size!=(largeur,hauteur):
                redimensionner_jeu(*event.size)
                break
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE or ouvrir_inventaire(event.key):
                    fini = True
                    break
                if event.key in (pygame.K_UP,pygame.K_DOWN):
                    recette_selectionnee = (recette_selectionnee+1)%len(produits)
                elif event.key in (pygame.K_RETURN,pygame.K_KP_ENTER):
                    fabrication = recette_selectionnee
                elif pygame.K_1 <= event.key <= pygame.K_5:
                    index_case_selectionnee = event.key-pygame.K_1
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                if retour.collidepoint(event.pos):
                    fini = True
                    break
                if bouton_bandage and bouton_bandage.collidepoint(event.pos):
                    blessure = jambe_blessee
                    if utiliser_bandage():
                        message = "Jambe soignée" if blessure else "Un cœur restauré"
                        fin_message = pygame.time.get_ticks()+1750
                    continue
                for nom,zone in inventaire_slots.items():
                    if zone.collidepoint(event.pos) and nom in sac.cases:
                        index_case_selectionnee = sac.cases.index(nom)
                        break
                fabrication = next((i for i,rect in enumerate(boutons_craft) if rect.collidepoint(event.pos)),None)
            if fabrication is not None:
                recette_selectionnee = fabrication
                produit = produits[fabrication]
                if sac.fabriquer(produit):
                    message = t("{objet} fabriqué",objet=t(NOMS[produit]))
                    son = tintement(True)
                    if son:
                        son.set_volume(volume*0.6)
                        son.play()
                else:
                    message = "Composants manquants"
                fin_message = pygame.time.get_ticks()+1800
        horloge.tick(60)
    return "Continuer"


def utiliser_objet_selectionne(position_souris=None):
    if niveau_actuel==3 and habitant_foret.armoire is not None:
        return
    objet = sac.cases[index_case_selectionnee]
    if objet == "bandage":
        utiliser_bandage()
        return
    if objet == "spray" and sac.retirer(objet):
        utiliser_spray(joueur_pos,visee.angle,cibles_objets(),jeu)
    elif objet in ("bouteille","molotov") and sac.retirer(objet):
        portee = None
        if objet == "molotov":
            centre = centre_joueur_ecran()
            cible = position_souris if position_souris is not None else centre
            portee = max(1.2,min(8,math.dist(centre,cible)/taille_case))
        bouteilles_lancees.append(BouteilleLancee(joueur_pos[0]+0.5,joueur_pos[1]+0.5,
                                                  visee.angle,objet,portee))


def utiliser_bandage():
    global vies,jambe_blessee
    if (vies==vies_max and not jambe_blessee) or not sac.retirer("bandage"):
        return False
    vies = min(vies_max,vies+1)
    jambe_blessee = False
    signaler_ramassage("bandage",tuple(joueur_pos))
    return True

def dessiner_cone_spray(surface, age, camera):
    rayon = 5*taille_case
    brume = pygame.Surface((2*rayon+2,2*rayon+2),pygame.SRCALPHA)
    progression = min(1,age/duree_affichage_spray)
    for i in range(38):
        a = math.radians(direction_spray - 14 + (i*23 % 29))
        dx,dy = math.cos(a),math.sin(a)
        distance = 0.3 + progression*3.1 + (i*31 % 53)/53*1.65
        if distance >= distance_mur(jeu,origine_spray,dx,dy,5):
            continue
        x,y = round(rayon+dx*distance*taille_case),round(rayon+dy*distance*taille_case)
        taille = max(1,round(taille_case*(0.035+progression*0.075+(i%3)*0.014)))
        couleur = (213,176+(i%3)*8,127,round((1-progression)*(98+(i%4)*14)))
        pygame.draw.circle(brume,couleur,(x,y),taille)
    centre = (origine_spray[0]*taille_case-camera[0], origine_spray[1]*taille_case-camera[1])
    surface.blit(brume,brume.get_rect(center=centre))

def utiliser_spray(joueur_pos, angle_de_vue, liste_ennemis, jeu):
    global spray_actif, temps_spray, origine_spray, direction_spray
    
    spray_actif = True
    temps_spray = pygame.time.get_ticks()
    origine_spray = (joueur_pos[0]+0.5,joueur_pos[1]+0.5)
    direction_spray = angle_de_vue
    
    for ennemi in liste_ennemis:
        if est_dans_cone(joueur_pos, (ennemi.x, ennemi.y), angle_de_vue, 5, ouverture=30):
            if not a_mur_entre(joueur_pos, (ennemi.x, ennemi.y), jeu):
                ennemi.ralenti = True
                ennemi.temps_ralenti = pygame.time.get_ticks()
                ennemi.reperage = 0
                ennemi.temps_memoire = 0


def cibles_objets():
    if niveau_actuel==3 and not habitant_foret.hors_combat:
        return [*liste_ennemis,habitant_foret]
    return liste_ennemis
    
def dessiner_bouteilles(surface,camera_offset,toits=()):
    for bouteille in bouteilles_lancees:
        pos = (bouteille.x-0.5,bouteille.y-0.5)
        if any(b.contient(pos) for b in toits) or not est_visible(joueur_pos,pos,jeu):
            continue
        x = round(bouteille.x*taille_case-camera_offset[0])
        y = round(bouteille.y*taille_case-camera_offset[1])
        if not bouteille.brisee:
            rotation = round((-bouteille.angle-bouteille.x*15-bouteille.y*15)/15)*15 % 360
            centrer(surface,atlas.sprite(bouteille.objet,round(taille_case*0.64),rotation),(x,y))
        else:
            age = vitesse_distraction-bouteille.temps_brisure
            k = min(1,age/22)
            for i in range(7):
                a = i*2.399+bouteille.angle
                d = k*(0.08+(i%4)*0.065)*taille_case
                sx,sy = x+round(math.cos(a)*d),y+round(math.sin(a)*d)
                n = max(2,round(taille_case*0.08))
                pygame.draw.polygon(surface,(179,192,166) if i%2 else (147,105,73),
                                    [(sx,sy),(sx+n,sy-1),(sx+1,sy+n)])

def mettre_a_jour_bouteilles(jeu,liste_ennemis):
    actives = []
    w,h = len(jeu[0]),len(jeu)
    for bouteille in bouteilles_lancees:
        if not bouteille.brisee:
            for _ in range(5):
                facteur = 0.2 if bouteille.portee is None else min(0.2,bouteille.portee/vitesse_bouteille)
                nx,ny = bouteille.x+bouteille.dx*facteur,bouteille.y+bouteille.dy*facteur
                x,y = math.floor(nx),math.floor(ny)
                mur = not (0<=x<w and 0<=y<h) or jeu[y][x]=="#"
                if not mur:
                    bouteille.x,bouteille.y = nx,ny
                    if bouteille.portee is not None:
                        bouteille.portee -= facteur*vitesse_bouteille
                if mur or (bouteille.portee is not None and bouteille.portee<=1e-6):
                    bouteille.brisee = True
                    bouteille.temps_brisure = vitesse_distraction
                    impact = (bouteille.x-0.5,bouteille.y-0.5)
                    if bouteille.objet == "molotov":
                        foyers[niveau_actuel].append(Foyer(impact,jeu,a_mur_entre))
                        bouteille.temps_brisure = 0
                    for ennemi in liste_ennemis:
                        if math.dist((ennemi.x,ennemi.y),impact)<8:
                            ennemi.distrait = True
                            ennemi.reperage = ennemi.temps_memoire = 0
                            ennemi.derniere_pos_joueur = impact
                            ennemi.temps_distraction = vitesse_distraction
                    break
        if bouteille.brisee:
            bouteille.temps_brisure -= 1
        if not bouteille.brisee or bouteille.temps_brisure>0:
            actives.append(bouteille)
    bouteilles_lancees[:] = actives


def verifier_victoire(joueur_pos, jeu, cles_collectees, nombre_cles):
    if cles_collectees >= nombre_cles:
        x, y = int(joueur_pos[0] + 0.5), int(joueur_pos[1] + 0.5)
        if jeu[y][x] == "S":
            return True
    return False

def afficher_fin(issue):
    if issue=="fuite":
        afficher_epilogue(capture=False)
        return
    if issue=="retour":
        afficher_fin_b04()
        return
    arreter_musiques()
    lancer_musique(MUSIQUE_FINS)
    ecrans.installer_curseur()
    fond = ecrans.Fond(fenetre.copy(),opacite=112)
    titre,rubrique = "Fin de partie","Dans les ténèbres"
    detail = "La morsure vous achève." if issue=="morsure" else "Les créatures vous ont rattrapé."
    teinte = (228,153,132)
    while True:
        ecrans.interlude(fenetre,fond,rubrique,titre,detail,"Espace  Menu principal",teinte=teinte)
        pygame.display.flip()
        for evenement in pygame.event.get():
            if evenement_interlude(evenement):
                return
        horloge.tick(60)


def afficher_fin_b04():
    arreter_musiques()
    ecrans.installer_curseur(visee=True)
    scene = FinB04(atlas)
    if "habitant" not in atlas.personnages:
        atlas.personnages["habitant"] = silhouettes_habitant()
    position = list(scene.depart)
    regard = Visee()
    regard.reinitialiser(270,pygame.mouse.get_pos())
    reste,foulee = 0,0
    entree = pygame.time.get_ticks()
    debut_salle = debut_titre = None
    duree_entree = 420
    horloge.tick()

    while True:
        reste += min(100,horloge.tick(60))*60
        instant = pygame.time.get_ticks()
        for event in pygame.event.get():
            evenement_interlude(event)
            if debut_salle is None and event.type==pygame.KEYDOWN and event.key==touche_relais():
                scene.ouvrir(position)

        dx,dy = directions_joueur(pygame.key.get_pressed()) if debut_salle is None else (0,0)
        while debut_salle is None and reste>=1000:
            reste -= 1000
            avant = tuple(position)
            bouger(scene.grille,position,dx,dy,vitesse_base)
            foulee += math.dist(avant,position)
            if scene.dans_la_salle(position):
                debut_salle = instant
                pygame.mouse.set_visible(False)

        age = None if debut_salle is None else instant-debut_salle
        cible = position
        if age is not None:
            avance = min(1,age/800)
            avance = avance*avance*(3-2*avance)
            cible = tuple(p+(centre-p)*avance for p,centre in zip(position,scene.centre_salle))
        camera = tuple(max(0,min((p+.5)*taille_case-vue/2,cases*taille_case-vue))
                       for p,vue,cases in zip(cible,(largeur,hauteur),(scene.decor.largeur,scene.decor.hauteur)))
        scene.dessiner(fenetre,camera,taille_case,age)
        centre = axe_ecran(position,camera,taille_case)
        if age is None:
            regard.avancer((dx,dy),pygame.mouse.get_pos(),centre,pygame.mouse.get_pressed()[2])
        angle_joueur = regard.angle if age is None else math.degrees(math.atan2(
            scene.centre_salle[1]-position[1],scene.centre_salle[0]-position[0]))
        dessiner_acteur("joueur_appartement",centre,angle_joueur,foulee if age is None else 0)
        habitant = scene.posture_habitant(age,position)
        if habitant:
            pos,angle,pas = habitant
            dessiner_acteur("habitant",axe_ecran(pos,camera,taille_case),angle,pas)
        if scene.pres_de_la_porte(position):
            dessiner_invite(fenetre,f"{libelle_touche(touche_relais())}  ·  {t('Ouvrir la porte')}",106)
        if instant-entree<duree_entree:
            ecrans.assombrir(fenetre,255*(1-(instant-entree)/duree_entree))
        if age is not None and age>=APPARITION_TITRE:
            ecrans.assombrir(fenetre,145)
            image = titre_suite(t("À suivre.").upper(),max(25,round(hauteur*.095)),largeur-88)
            centrer(fenetre,image,(largeur/2,hauteur*.72))
            if debut_titre is None:
                lancer_musique(MUSIQUE_B04)
                debut_titre = pygame.time.get_ticks()
            temps_fondu = instant-debut_titre-DUREE_TITRE
            if temps_fondu>=0:
                ecrans.assombrir(fenetre,255*temps_fondu/DUREE_FONDU)
            if temps_fondu>=DUREE_FONDU:
                pygame.display.flip()
                afficher_credits(fin=True,credit_musical=CREDIT_MUSIQUE_B04,issue="verite")
                return
        pygame.display.flip()


def attendre_noir_epilogue(debut):
    while pygame.time.get_ticks()-debut<DUREE_NOIR_EPILOGUE:
        for event in pygame.event.get():
            evenement_interlude(event)
        fenetre.fill((0,0,0))
        pygame.display.flip()
        horloge.tick(60)


def afficher_epilogue(capture=True):
    arreter_musiques()
    pygame.mouse.set_visible(False)
    fenetre.fill((0,0,0))
    pygame.display.flip()
    debut = pygame.time.get_ticks()
    son = son_impact("brendan") if capture else None
    if son:
        son.set_volume(volume*0.9)
        son.play()
    scene = Epilogue(atlas) if capture else Appartement()
    attendre_noir_epilogue(debut)
    duree_apparition = DUREE_APPARITION if capture else DUREE_APPARITION_POLICE
    lancer_musique(MUSIQUE_FINS)
    apparition = pygame.time.get_ticks()
    position = list(scene.depart)
    ouverture = None
    foulee,reste = 0,0
    regard = (0,0)
    regard_personnage = Visee()
    regard_personnage.reinitialiser(0,pygame.mouse.get_pos())
    taille_icone = -1
    horloge.tick()
    while True:
        reste += min(100,horloge.tick(60))*60
        age_apparition = pygame.time.get_ticks()-apparition
        pret = age_apparition>=duree_apparition
        if pret and not pygame.mouse.get_visible():
            pygame.mouse.set_visible(True)
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                raise SystemExit
            if event.type==pygame.VIDEORESIZE and not plein_ecran and event.size!=(largeur,hauteur):
                redimensionner_jeu(*event.size)
            if (pret and ouverture is None and event.type==pygame.KEYDOWN and event.key==touche_relais()
                    and scene.proche(position)):
                ouverture = pygame.time.get_ticks()
                fond = ecrans.Fond(fenetre.copy(),teinte=(16,12,17),opacite=164)
                ecrans.installer_curseur()

        if ouverture is not None:
            age = pygame.time.get_ticks()-ouverture
            scene.afficher_document(fenetre,fond,age)
            temps_fondu = age-scene.duree_document
            if temps_fondu>=0:
                ecrans.assombrir(fenetre,255*temps_fondu/DUREE_FONDU)
            pygame.display.flip()
            if temps_fondu>=DUREE_FONDU:
                afficher_credits(fin=True,issue="brendan" if capture else "police")
                return
            continue

        dx,dy = directions_joueur(pygame.key.get_pressed()) if pret else (0,0)
        while reste>=1000:
            reste -= 1000
            avant = tuple(position)
            bouger(scene.grille,position,dx,dy,vitesse_base*.78)
            foulee += math.dist(avant,position)
        souris = pygame.mouse.get_pos()
        regard = tuple(a+(b-a)*0.18 for a,b in zip(regard,decalage_souris(souris)))
        apercu = (position[0],position[1]+scene.decalage_camera(position)) if capture else position
        axes = zip(apercu,(largeur,hauteur),regard,(scene.decor.largeur,scene.decor.hauteur))
        camera = tuple(max(0,min((p+0.5)*taille_case-vue/2+decalage,cases*taille_case-vue))
                       for p,vue,decalage,cases in axes)
        scene.decor.dessiner(fenetre,camera,taille_case)
        nouvelle_taille = round(taille_case*.68)
        if nouvelle_taille!=taille_icone:
            taille_icone = nouvelle_taille
            facteur = taille_icone/max(scene.icone.get_size())
            icone = pygame.transform.smoothscale(scene.icone,
                        tuple(max(1,round(v*facteur)) for v in scene.icone.get_size()))
        px,py = ((v+0.5)*taille_case-c for v,c in zip(scene.document,camera))
        centrer(fenetre,icone,(px,py))
        centre = tuple(round((p+0.5)*taille_case-c) for p,c in zip(position,camera))
        regard_personnage.avancer((dx,dy),souris,centre,pygame.mouse.get_pressed()[2])
        dessiner_acteur(scene.acteur,centre,regard_personnage.angle,foulee)
        if scene.proche(position):
            dessiner_invite(fenetre,f"{libelle_touche(touche_relais())}  ·  {t(scene.invitation)}",106)
        if not pret:
            ecrans.assombrir(fenetre,(1-age_apparition/duree_apparition)*255)
        pygame.display.flip()


def lancer_musique(fichier):
    if pygame.mixer.get_init():
        pygame.mixer.music.load(fichier)
        appliquer_volume()
        pygame.mixer.music.play(-1)


def arreter_musiques(garder_vent=False):
    global est_en_poursuite, temps_perdu_vue, canal_foret
    if pygame.mixer.get_init():
        if garder_vent:
            for index in range(pygame.mixer.get_num_channels()):
                canal = pygame.mixer.Channel(index)
                if canal.get_sound() is not vent_foret:
                    canal.stop()
            canal_foret.unpause()
        else:
            pygame.mixer.stop()
        pygame.mixer.music.stop()
    est_en_poursuite = False
    temps_perdu_vue = 0
    if not garder_vent:
        canal_foret = None


def initialiser_atlas():
    global atlas,eclairage
    if atlas is None:
        atlas = Atlas()
        pictogrammes_histoire(atlas)
        eclairage = Eclairage()
        tintement(True)
        tintement(False)
        bruit_manivelle()
        for surface in ("beton","herbe","terre"):
            bruit_pas(surface)
            bruit_pas(surface,True)
        for nature in ("brendan","zombie","morsure"):
            son_impact(nature)


def nouvelle_partie(progres=None):
    global jeu, liste_ennemis, cles_collectees, sac
    global endurance_actuelle, index_case_selectionnee, vies, protection, jambe_blessee
    global atlas, decor, eclairage, niveau_actuel, jardin, instant_jeu
    global foret,habitant_foret,porte_bleue,porte_bleue_ouverte,portes_service,session
    global regles_partie
    global dernier_impact
    dernier_impact = -100
    niveau_actuel, instant_jeu = 1, 0
    session.reset()
    jardin = None
    foret = habitant_foret = None
    notes_positions.clear()
    notes_lues.clear()
    porte_bleue_ouverte = False
    regles_partie = ReglesPartie()
    for feux in foyers.values():
        feux.clear()
    if progres:
        progres(0.14,"Tracé du labyrinthe")
    jeu = generer_jeu(nombre_lignes, nombre_colonnes)
    depart = (len(jeu[0])//2,len(jeu)//2)
    note,porte_bleue = objets_sous_sol(jeu,depart)
    notes_positions[1] = note
    jeu[note[1]][note[0]] = "N"
    emplacements_cles = placer_cles(jeu,nombre_cles)
    bonus = int(difficulte.reserves)
    placer_sprays(jeu,nombre_sprays+bonus)
    # La deuxième clé est le premier lieu où l'on rencontre volontairement une
    # patrouille : une bouteille à proximité permet de tester la distraction.
    if len(emplacements_cles)>1:
        placer_objet_pres_de(jeu,emplacements_cles[1],"V")
    placer_bouteilles(jeu,max(0,nombre_bouteilles+bonus-1))
    if difficulte.reserves:
        placer_reserves(jeu,2,"R",9,20)
        placer_reserves(jeu,2,"M",15,28)
    portes_service = portes_de_service(jeu,depart,porte_bleue)
    if progres:
        progres(0.43,"Éclairage des galeries")
    initialiser_atlas()
    decor = Decor(jeu,atlas,portes=(porte_bleue.position,*(p.position for p in portes_service)),
                  palette_uniforme=difficulte.palette_uniforme)
    secteurs_ennemis = tuple(emplacements_cles[1:])
    if secteurs_ennemis:
        secteurs_ennemis += (secteurs_ennemis[-1],) * max(0,nombre_ennemis-len(secteurs_ennemis))
    liste_ennemis = initialiser_ennemis(jeu,nombre_ennemis,secteurs=secteurs_ennemis,
                                        eviter=emplacements_cles[:1])
    session.store_basement(jeu,decor,liste_ennemis)
    cles_collectees = 0
    sac = Sac(difficulte.recettes_exigeantes)
    endurance_actuelle = endurance_max
    vies = vies_max
    jambe_blessee = False
    protection = 0
    index_case_selectionnee = 0
    if progres:
        progres(0.84,"Mise en place des patrouilles")
    angle = math.degrees(math.atan2(note[1]-depart[1],note[0]-depart[0]))%360
    installer_carte(depart,angle,"assets/audio/Amnesia_02.mp3")


def installer_carte(depart, angle, musique):
    global spray_actif, foulee_joueur, onde_relais, prise
    garder_vent = foret is not None and canal_foret is not None and canal_foret.get_sound() is vent_foret
    arreter_musiques(garder_vent=garder_vent)
    bouteilles_lancees.clear()
    ramassages.clear()
    spray_actif = False
    onde_relais = None
    prise = None
    foulee_joueur = 0
    appliquer_echelle_camera()
    corps = centres_corps()
    if any(math.dist(depart,p)<0.7 for p in corps):
        environs = distances_depuis(jeu,depart,5)
        depart = next((p for p in environs if jeu[p[1]][p[0]]==" " and
                       all(math.dist(p,c)>0.9 for c in corps)),depart)
    joueur_pos[:] = depart
    visee.reinitialiser(angle,pygame.mouse.get_pos())
    eclairage.installer(decor.optique, decor.lampes)
    mettre_a_jour_camera(joueur_pos,instantanee=True)
    pygame.mouse.set_visible(True)
    ecrans.installer_curseur(visee=True)
    if garder_vent:
        appliquer_volume()
    elif foret is not None:
        lancer_ambiance_foret()
    elif musique:
        lancer_musique(musique)


def lancer_ambiance_foret():
    global pas_foret,son_prise,vent_foret,canal_foret
    if not pygame.mixer.get_init():
        return
    if pas_foret is None:
        pas_foret = pygame.mixer.Sound("assets/audio/foret_pas.wav")
        son_prise = pygame.mixer.Sound("assets/audio/foret_prise.wav")
        vent_foret = pygame.mixer.Sound("assets/audio/foret_vent.wav")
    canal_foret = vent_foret.play(-1,fade_ms=420)
    appliquer_volume()


def entrer_jardin(progres=None,depuis_foret=False):
    global jardin, niveau_actuel, jeu, decor, liste_ennemis
    global protection
    if session.garden is None:
        if progres:
            progres(0.20,"Tracé des sentiers et choix des bâtiments")
        jardin = Jardin(reserves=difficulte.reserves,duree_relais=difficulte.temps_relais)
        notes_positions[2] = jardin.note
        if progres:
            progres(0.48,"Préparation du décor et des intérieurs")
        decor_jardin = DecorJardin(jardin,atlas)
        secteurs = tuple(b.entree for b in jardin.batiments)
        ennemis_jardin = initialiser_ennemis(jardin.grille,nombre_ennemis,jardin.depart,secteurs)
        session.store_garden(jardin,decor_jardin,ennemis_jardin)
    jardin = session.garden
    jardin.reprendre()
    niveau = session.activate("garden")
    jeu, decor, liste_ennemis, niveau_actuel = niveau.grid, niveau.decor, niveau.enemies, session.level
    if progres:
        progres(0.86,"Vérification de la grille")
    depart = jardin.sentier[-6] if depuis_foret else jardin.depart
    installer_carte(depart,180 if depuis_foret else 0,"assets/audio/S.T.A.L.K.E.R..mp3")
    if depuis_foret:
        protection = max(protection,54)
    for pos in jardin.relais_actifs:
        eclairage.ajouter_lampes(decor.optique,decor.lampes_relais[pos])


def rejoindre_hopital(progres=None,par_trou=False):
    global niveau_actuel, jeu, decor, liste_ennemis, protection
    jardin.reprendre()
    if progres:
        progres(0.56,"Retour dans les galeries")
    niveau = session.activate("basement")
    jeu, decor, liste_ennemis, niveau_actuel = niveau.grid, niveau.decor, niveau.enemies, session.level
    centre = (len(jeu[0])//2, len(jeu)//2)
    sortie = next((x,y) for x,y,signe in decor.objets if signe=="S")
    if par_trou:
        cases = distances_depuis(jeu,sortie,43)
        possibles = (p for p,d in cases.items() if 28<=d<=43 and jeu[p[1]][p[0]]==" "
                     and all(math.dist(p,(e.x,e.y))>=8 for e in liste_ennemis))
        depart = min(possibles,key=lambda p:abs(cases[p]-34),default=centre)
        angle = 270
    else:
        cases = distances_depuis(jeu,sortie,5)
        possibles = (p for p,d in cases.items() if d>=2)
        depart = min(possibles,key=lambda p:abs(cases[p]-3),default=centre)
        angle = math.degrees(math.atan2(depart[1]-sortie[1],depart[0]-sortie[0]))%360
    installer_carte(depart,angle,"assets/audio/Amnesia_02.mp3")
    if not par_trou:
        protection = max(protection,54)


def entrer_foret(progres=None):
    global foret,habitant_foret,niveau_actuel,jeu,decor,liste_ennemis
    global protection
    if session.forest is None:
        if progres:
            progres(0.22,"Sous-bois et clairières")
        foret = Foret(reserves=difficulte.reserves)
        notes_positions[3] = foret.note
        if progres:
            progres(0.52,"Préparation du sous-bois et de la maison")
        decor_foret_niveau = DecorForet(foret,atlas,difficulte.sentiers_complets)
        ennemis_foret = initialiser_ennemis(foret.grille_traqueurs,len(foret.secteurs),foret.depart,
                                          foret.secteurs,traqueurs=True,occupes=foret.policiers)
        habitant_foret = Habitant(foret)
        session.store_forest(foret,decor_foret_niveau,ennemis_foret,habitant_foret)
    foret,habitant_foret = session.forest,session.forest_resident
    foret.reprendre()
    niveau = session.activate("forest")
    jeu,decor,liste_ennemis,niveau_actuel = niveau.grid,niveau.decor,niveau.enemies,session.level
    if progres:
        progres(0.86,"Mise en place de l’ambiance")
    angle = math.degrees(math.atan2(foret.direction_retour[1],foret.direction_retour[0]))
    installer_carte(foret.depart,angle,None)
    protection = max(protection,54)


def terrain_exterieur():
    return foret if niveau_actuel==3 else jardin if niveau_actuel==2 else None


def interaction_proche():
    if niveau_actuel==3 and habitant_foret.armoire is not None:
        return "sortir_armoire"
    cibles = [("note",notes_positions[niveau_actuel])]
    if niveau_actuel==3 and not sac.stock["cle_maison"]:
        cibles.append(("cle",foret.cle))
    if niveau_actuel==1 and not porte_bleue_ouverte:
        cibles.append(("porte",porte_bleue.devant))
    proches = [(math.dist(joueur_pos,pos),action) for action,pos in cibles
               if math.dist(joueur_pos,pos)<=1.22 and not a_mur_entre(joueur_pos,pos,jeu)]
    if niveau_actuel==1:
        service = service_proche()
        if service:
            distance,porte = service
            x,y = porte.position
            proches.append((distance,"service_fermee" if jeu[y][x]=="#" else "service_ouverte"))
    if proches:
        return min(proches)[1]
    if niveau_actuel==3 and habitant_foret.armoire_proche(foret,joueur_pos):
        return "armoire"
    return None


def afficher_note(numero):
    titre,paragraphes = NOTES[numero]
    notes_lues.add(numero)
    fond = ecrans.Fond(fenetre.copy(),opacite=125)
    while True:
        touche = touche_relais()
        fermer = ecrans.feuille(fenetre,fond,titre,paragraphes,libelle_touche(touche))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                raise SystemExit
            if event.type==pygame.VIDEORESIZE and not plein_ecran and event.size!=(largeur,hauteur):
                redimensionner_jeu(*event.size)
            if event.type==pygame.KEYDOWN and event.key in (pygame.K_ESCAPE,touche):
                return "Continuer"
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and fermer.collidepoint(event.pos):
                return "Continuer"
        horloge.tick(60)


def prendre_cle_foret():
    if not sac.stock["cle_maison"]:
        sac.ajouter("cle_maison")
        signaler_ramassage("cle_maison",foret.cle)


def essayer_porte_bleue():
    global porte_bleue_ouverte
    if not sac.stock["cle_maison"]:
        return False
    x,y = porte_bleue.position
    jeu[y][x] = decor.optique[y][x] = " "
    porte_bleue_ouverte = True
    son = bruit_manivelle()
    if son:
        son.set_volume(volume*0.38)
        son.play()
    return True


def service_proche():
    proches = [(math.dist(joueur_pos,pos),porte) for porte in portes_service
               for pos in (porte.devant,porte.derriere)
               if math.dist(joueur_pos,pos)<=0.88 and not a_mur_entre(joueur_pos,pos,jeu)]
    return min(proches,key=lambda cible:cible[0]) if proches else None


def basculer_porte_service():
    proche = service_proche()
    if proche is None:
        return
    x,y = proche[1].position
    fermee = jeu[y][x]=="#"
    acteurs = [joueur_pos,*((e.x,e.y) for e in liste_ennemis)]
    if not fermee and any(abs(px-x)<0.82 and abs(py-y)<0.82 for px,py in acteurs):
        return
    jeu[y][x] = decor.optique[y][x] = " " if fermee else "#"
    son = bruit_manivelle()
    if son:
        son.set_volume(volume*0.24)
        son.play()


def centre_joueur_ecran():
    return tuple((v+0.5)*taille_case-offset for v,offset in zip(joueur_pos,camera_offset))


fleches = {"Haut": pygame.K_UP, "Bas": pygame.K_DOWN, "Gauche": pygame.K_LEFT, "Droite": pygame.K_RIGHT}


def directions_joueur(touches):
    # Une affectation personnalisée des flèches reste prioritaire.
    fleches_libres = not any(touche in fleches.values() for touche in controles.values())
    def appuye(action):
        return bool(touches[controles[action]] or (fleches_libres and touches[fleches[action]]))
    return (int(appuye("Droite"))-int(appuye("Gauche")),int(appuye("Bas"))-int(appuye("Haut")))


def deplacer_joueur(touches):
    global endurance_actuelle, foulee_joueur
    dx,dy = directions_joueur(touches)
    sprint = (not jambe_blessee and (touches[pygame.K_LSHIFT] or touches[pygame.K_RSHIFT]) and
              (regles_partie.endurance or endurance_actuelle>0))
    vitesse = vitesse_sprint if sprint else vitesse_base
    terrain = terrain_exterieur()
    if ((niveau_actuel==2 and jardin.piege) or
            (niveau_actuel==3 and habitant_foret.armoire is not None)):
        dx = dy = 0
    elif terrain is not None and (terrain.cache or terrain.ralenti):
        vitesse *= 0.5
    avant = tuple(joueur_pos)
    bouger(jeu,joueur_pos,dx,dy,vitesse,centres_corps())
    seuil_pas = int(foulee_joueur/1.15)
    foulee_joueur += math.dist(avant,joueur_pos)
    if canal_foret and pas_foret and int(foulee_joueur/1.15)>seuil_pas:
        pas_foret.set_volume(volume*(0.61 if sprint else 0.40))
        pas_foret.play()
    elif int(foulee_joueur/1.15)>seuil_pas:
        surface = "beton" if niveau_actuel==1 else "herbe" if niveau_actuel==2 else "terre"
        son = bruit_pas(surface,sprint)
        if son:
            son.set_volume(volume*(0.23 if sprint else 0.16))
            son.play()
    if regles_partie.endurance:
        endurance_actuelle = endurance_max
    elif sprint and avant != tuple(joueur_pos):
        endurance_actuelle = max(0, endurance_actuelle - taux_diminution)
    else:
        endurance_actuelle = min(endurance_max, endurance_actuelle + taux_recuperation)
    return dx,dy


def ramasser_objets():
    global cles_collectees
    x,y = case_du_point(joueur_pos)
    for ny in range(max(0,y-1),min(len(jeu),y+2)):
        for nx in range(max(0,x-1),min(len(jeu[0]),x+2)):
            case = jeu[ny][nx]
            if case not in OBJETS or a_mur_entre(joueur_pos,(nx,ny),jeu):
                continue
            nom = OBJETS[case]
            if nom=="cle":
                cles_collectees += 1
            else:
                sac.ajouter(nom)
            jeu[ny][nx] = " "
            signaler_ramassage(nom,(nx,ny))


def signaler_ramassage(nom, position):
    ramassages.append(Ramassage(nom,position,instant_jeu))
    son = tintement(nom == "cle")
    if son:
        son.set_volume(volume*0.68)
        son.play()


def avancer_partie(touches,souris,maintien=False):
    global instant_jeu,onde_relais,jambe_blessee
    instant_jeu += 1
    if prise:
        mettre_a_jour_camera(joueur_pos,souris=souris)
        return avancer_prise()
    ramassages[:] = [e for e in ramassages if instant_jeu-e.debut < e.duree]
    avant = tuple(joueur_pos)
    mouvement = deplacer_joueur(touches)
    mettre_a_jour_camera(joueur_pos,souris=souris,visee_active=maintien)
    visee.avancer(mouvement,souris,centre_joueur_ecran(),maintien)
    ramasser_objets()
    x,y = case_du_point(joueur_pos)
    if niveau_actuel == 2:
        resultat = jardin.avancer(joueur_pos,action=touches[touche_relais()],e_enfoncee=touches[pygame.K_e])
        if resultat:
            evenement,pos = resultat
            if evenement in ("foret","chute","vers_hopital"):
                return evenement
            if evenement == "blessure_piege":
                jambe_blessee = True
            elif evenement == "relais":
                eclairage.ajouter_lampes(decor.optique,decor.lampes_relais[pos])
                son = tintement(True)
                if son:
                    son.set_volume(volume*0.68)
                    son.play()
            elif evenement == "bruit_relais":
                onde_relais = (pos,instant_jeu)
                alerter_par_bruit(jeu,liste_ennemis,pos)
                son = bruit_manivelle()
                if son:
                    son.set_volume(volume*0.65)
                    son.play()
    elif niveau_actuel==3:
        case = jeu[y][x]
        if case=="S":
            return "fuite"
        if case=="<":
            return "vers_jardin"
        foret.couvert(case)
    else:
        if porte_bleue_ouverte and (x,y)==porte_bleue.position:
            return "retour"
        if verifier_victoire(joueur_pos,jeu,cles_collectees,nombre_cles):
            return "jardin"
    cibles = cibles_objets()
    mettre_a_jour_bouteilles(jeu,cibles)
    avancer_foyers(foyers[niveau_actuel],cibles,jeu,a_mur_entre)
    poursuite_habitant = False
    if cibles is not liste_ennemis:
        liste_ennemis[:] = [e for e in cibles if e is not habitant_foret]
        if not habitant_foret.hors_combat:
            capture = habitant_foret.avancer(joueur_pos,bruit=math.dist(avant,joueur_pos)>vitesse_base+0.01)
            if capture and not regles_partie.invincible:
                subir_impact("brendan",habitant_foret,sonore=False)
                return "capture"
            poursuite_habitant = habitant_foret.reperage>=habitant_foret.delai_reperage
    terrain = terrain_exterieur()
    cache = terrain is not None and terrain.cache
    navigation = jeu
    if niveau_actuel==3:
        cache = cache or foret.maison.contient(joueur_pos)
        navigation = foret.grille_traqueurs
    if deplacer_ennemis(navigation,liste_ennemis,joueur_pos,cache,touches[pygame.K_e],poursuite_habitant)=="game_over":
        return "mort"


def choix_menu(ecran):
    choix = "actualiser"
    while choix == "actualiser":
        choix = ecran()
    return choix


def qte_actuel():
    return prise or (jardin.piege if niveau_actuel==2 else None)


def suspendre(ecran,silencieux=True):
    global temps_spray
    debut = pygame.time.get_ticks()
    ecrans.installer_curseur()
    if silencieux and pygame.mixer.get_init():
        pygame.mixer.pause()
        if not canal_foret:
            pygame.mixer.music.pause()
    choix = choix_menu(ecran)
    if choix=="Continuer":
        ecrans.installer_curseur(visee=True)
        visee.reinitialiser(visee.angle,pygame.mouse.get_pos())
        qte = qte_actuel()
        if qte:
            qte.e_enfoncee = bool(pygame.key.get_pressed()[pygame.K_e])
        if silencieux and pygame.mixer.get_init():
            pygame.mixer.unpause()
            if not est_en_poursuite and not canal_foret:
                pygame.mixer.music.unpause()
        pause_ms = pygame.time.get_ticks()-debut
        if spray_actif:
            temps_spray += pause_ms
        for ennemi in cibles_objets():
            if ennemi.ralenti:
                ennemi.temps_ralenti += pause_ms
    horloge.tick()
    return choix


def jouer():
    global index_case_selectionnee
    passages = {
        "jardin": (2,False,entrer_jardin),
        "chute": (1,True,lambda progres:rejoindre_hopital(progres,par_trou=True)),
        "foret": (3,False,entrer_foret),
        "vers_jardin": (2,True,lambda progres:entrer_jardin(progres,depuis_foret=True)),
        "vers_hopital": (1,True,rejoindre_hopital),
    }
    def changer_niveau(evenement,direct=False):
        niveau,retour,preparation = passages[evenement]
        afficher_transition_niveau(niveau,retour,preparation,direct=direct)
        horloge.tick()

    reste = 0
    horloge.tick()
    while True:
        # Un pas de simulation vaut 1/60 s, même si le dessin d'une image prend plus de temps.
        reste += min(horloge.tick(60), 100) * 60
        evenements = pygame.event.get()
        ouvrir_essai = menu_essai is not None and menu_essai.raccourci(evenements)
        for event in evenements:
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type == pygame.VIDEORESIZE and not plein_ecran and event.size != (largeur, hauteur):
                redimensionner_jeu(*event.size)
                continue
            if ouvrir_essai:
                continue
            qte = qte_actuel()
            if qte and not (event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE):
                if event.type in (pygame.KEYDOWN,pygame.KEYUP) and event.key==pygame.K_e:
                    qte.touche(event.type==pygame.KEYDOWN)
                continue
            if event.type == pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE or ouvrir_inventaire(event.key):
                    ecran = afficher_menu_pause if event.key==pygame.K_ESCAPE else afficher_inventaire
                    choix = suspendre(ecran)
                    if choix != "Continuer":
                        return choix
                    reste = 0
                    break
                elif event.key==touche_relais():
                    cible = interaction_proche()
                    if cible=="note":
                        suspendre(lambda:afficher_note(niveau_actuel),silencieux=False)
                        reste = 0
                        break
                    if cible=="cle":
                        prendre_cle_foret()
                    elif cible=="porte":
                        essayer_porte_bleue()
                    elif cible in ("service_fermee","service_ouverte"):
                        basculer_porte_service()
                    elif cible=="armoire":
                        habitant_foret.changer_cachette(joueur_pos,habitant_foret.armoire_proche(foret,joueur_pos))
                    elif cible=="sortir_armoire":
                        habitant_foret.changer_cachette(joueur_pos)
                elif pygame.K_1 <= event.key <= pygame.K_5:
                    index_case_selectionnee = event.key - pygame.K_1
            if event.type == pygame.MOUSEWHEEL:
                index_case_selectionnee = max(0,min(len(sac.cases)-1,index_case_selectionnee-event.y))
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                visee.cliquer(event.pos,centre_joueur_ecran())
                utiliser_objet_selectionne(event.pos)

        if ouvrir_essai:
            choix = suspendre(lambda:menu_essai.afficher(regles_partie,niveau_actuel,horloge,evenement_interlude))
            if choix=="suivant":
                if niveau_actuel==1:
                    valider_sortie_sous_sol()
                    changer_niveau("jardin",direct=True)
                elif niveau_actuel==2:
                    jardin.relais_actifs.update(jardin.relais)
                    changer_niveau("foret",direct=True)
            reste = 0
            continue

        souris = pygame.mouse.get_pos()
        touches = pygame.key.get_pressed()
        maintien = pygame.mouse.get_pressed()[2]
        while reste >= 1000:
            reste -= 1000
            evenement = avancer_partie(touches,souris,maintien)
            if evenement in passages:
                changer_niveau(evenement)
                reste = 0
                break
            if evenement in ("mort","morsure","capture"):
                montrer_dernier_impact(145 if evenement=="capture" else 360)
            if evenement in ("fuite","retour","mort","morsure"):
                afficher_fin(evenement)
                return "Menu Principal"
            if evenement=="capture":
                afficher_epilogue()
                return "Menu Principal"

        dessiner_jeu(jeu, joueur_pos, camera_offset)
        dessiner_interface()
        if montrer_fps:
            afficher_fps(fenetre, horloge)
        pygame.display.flip()


def valider_sortie_sous_sol():
    global cles_collectees
    for x,y,signe in decor.objets:
        if signe=="C":
            jeu[y][x] = " "
    cles_collectees = nombre_cles


def preparer_essai_jardin(progres):
    progres(0.09,"Préparation de la campagne")
    nouvelle_partie()
    valider_sortie_sous_sol()
    entrer_jardin(progres)


def main():
    global difficulte
    charger_parametres()
    essai = "--jardin" in sys.argv[1:]
    chapitre = 1
    choix = "Essai jardin" if essai else "Menu Principal"
    while True:
        if choix=="Menu Principal":
            arreter_musiques()
            lancer_musique("assets/audio/menu_musique.mp3")
            choix = choix_menu(afficher_menu)
            essai = False
        if choix=="Nouvelle Partie":
            choix = choix_menu(lambda:chapitres.afficher_chapitres(sys.modules[__name__]))
            if choix=="Menu Principal":
                continue
            chapitre = 2 if choix=="chapitre2" else 1
            choix = "Difficulté"
        if choix=="Difficulté":
            choix = choix_menu(lambda:afficher_difficultes(chapitre))
            if choix=="Menu Principal":
                choix = "Nouvelle Partie"
                continue
            difficulte = DIFFICULTES[choix]
        if chapitre==2:
            from game.chapters.chapitre_deux import jouer_chapitre_deux
            arreter_musiques()
            initialiser_atlas()
            choix = jouer_chapitre_deux(sys.modules[__name__])
            continue
        if essai and choix in ("Essai jardin","Recommencer"):
            afficher_transition_niveau(2,preparation=preparer_essai_jardin)
        else:
            afficher_transition_niveau(1,preparation=nouvelle_partie)
        choix = jouer()


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
