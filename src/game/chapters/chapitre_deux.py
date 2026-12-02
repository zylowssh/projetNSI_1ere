"""Le parc et les ailes de garde, la nuit où le père est venu à l'hôpital."""
from array import array
from functools import lru_cache
import math
import random

import pygame as pg

from game.ui import ecrans
from game.chapters.chapitre_complexe import CLE, PERSONNEL, Infiltration, orientation
from game.chapters.chapitre_decors import DecorComplexe, personnage
from game.visuals.decor import centrer, distance_mur
from game.systems.langues import langue_actuelle
from game.systems.ramassage import bruit_manivelle, tintement


TEXTES = {
    "parc":("Le parc de l’hôpital","Hospital grounds","Больничный парк"),
    "rdc":("Rez-de-chaussée · Admissions","Ground floor · Admissions","Первый этаж · Приёмное отделение"),
    "etage":("Étage · Service de nuit","Upper floor · Night ward","Второй этаж · Ночное отделение"),
    "portail":("Parler au gardien","Talk to the guard","Поговорить с охранником"),
    "dit_portail":("Les visites sont terminées. Revenez demain.","Visiting hours are over. Come back tomorrow.","Посещения окончены. Приходите завтра."),
    "entree":("Essayer la porte vitrée","Try the glass doors","Проверить стеклянные двери"),
    "dit_entree":("Les poignées sont enchaînées de l’intérieur.","A chain holds the handles together on the inside.","Изнутри через ручки протянута цепь."),
    "service":("Ouvrir l’entrée de service","Open the service entrance","Открыть дверь чёрного хода"),
    "monter":("Monter l’escalier","Go upstairs","Подняться по лестнице"),
    "descendre":("Descendre l’escalier","Go downstairs","Спуститься по лестнице"),
    "sous_sol":("Ouvrir la porte du sous-sol","Open the basement door","Открыть дверь подвала"),
    "dit_sous_sol":("Le verrou résiste. La serrure porte un B.","The bolt holds. A B is stamped on the lock.","Засов не поддаётся. На замке выбита буква Б."),
    "registre":("Examiner le registre","Examine the duty log","Осмотреть журнал дежурств"),
    "dit_registre":("Ronde de nuit — Double du sous-sol déposé à la pharmacie, à l’étage.","Night shift — Spare basement key left in the pharmacy upstairs.","Ночная смена. Запасной ключ от подвала оставлен в аптеке на втором этаже."),
    "cle":("Prendre la clé du sous-sol","Take the basement key","Взять ключ от подвала"),
    "obtenue":("Clé du sous-sol","Basement key","Ключ от подвала"),
    "bouteilles":("Bouteilles","Bottles","Бутылки"),
    "lancer":("Clic gauche · Lancer","Left click · Throw","ЛКМ · Бросить"),
    "detection":("On vous observe","Someone is watching","За вами наблюдают"),
    "alarme":("« Un visiteur ! Appelez la sécurité ! »","“A visitor! Call security!”","«Посетитель! Позовите охрану!»"),
    "expulse":("Le gardien vous a reconduit devant la grille.","The guard has escorted you back to the gate.","Охранник вывел вас за ворота."),
    "fin":("Le sous-sol","The basement","Подвал"),
    "phrase_fin":("Je croyais pouvoir la ramener avant le lever du jour. Derrière moi, le verrou a claqué.",
                  "I thought I could bring her home before dawn. Behind me, the bolt slammed shut.",
                  "Я думал, что успею вернуть её домой до рассвета. За моей спиной щёлкнул засов."),
    "chapitre":("Chapitre II","Chapter II","Глава II"),
    "retour":("Entrée · Menu principal","Enter · Main menu","Enter · Главное меню"),
}


def mot(nom):
    return TEXTES[nom][{"fr":0,"en":1,"ru":2}[langue_actuelle()]]


@lru_cache(maxsize=2)
def son_court(nom):
    config=pg.mixer.get_init()
    if not config or config[1]!=-16:
        return None
    hz,_,canaux=config
    rng=random.Random(417)
    duree=.62 if nom=="verre" else .85
    sons=array("h")
    for i in range(round(duree*hz)):
        t=i/hz
        if nom=="verre":
            bruit=rng.uniform(-1,1)*math.exp(-t*54)
            for f,retard in ((1400,0),(2047,.025),(2760,.12),(3150,.21)):
                a=t-retard
                if a>0:
                    bruit+=.43*math.sin(math.tau*f*a)*math.exp(-a*27)
        else:
            bruit=.65*math.sin(math.tau*(594*t+50*t*t))*math.sin(math.pi*t/duree)**.45
            if .28<t<.42:
                bruit*=.1
        sons.extend([round(5100*bruit)]*canaux)
    return pg.mixer.Sound(buffer=sons.tobytes())


def jouer_son(son,volume):
    if son:
        son.set_volume(volume)
        son.play()


def camera(app,session,souris):
    taille=app.taille_case
    w,h=app.fenetre.get_size()
    decalage=app.decalage_souris(souris)
    return tuple(round(max(0,min((p+.5)*taille-v/2+d,n*taille-v)))
                 for p,v,d,n in zip(session.joueur,(w,h),decalage,
                                    (len(session.plan.grille[0]),len(session.plan.grille))))


def afficher(app,session,decor,cam,regard):
    surface,taille=app.fenetre,app.taille_case
    def proj(p):
        return tuple(round((i+.5)*taille-c) for i,c in zip(p,cam))
    decor.dessiner(surface,cam,taille)
    temps=pg.time.get_ticks()*.001
    bouteilles=app.atlas.sprite("bouteille",round(taille*.67),15)
    for p in session.plan.bouteilles:
        centrer(surface,bouteilles,proj(p))
    if session.lieu=="etage" and not session.cle:
        x,y=proj(CLE)
        centrer(surface,app.atlas.sprite("cle",round(taille*.88),15),(x,y+math.sin(temps*1.6)*2))
    if session.lieu=="rdc":
        from chapitre_complexe import REGISTRE
        centrer(surface,app.atlas.sprite("note",round(taille*.7),0),proj(REGISTRE))
    for p,d,reste in session.vols:
        centrer(surface,app.atlas.sprite("bouteille",round(taille*.52),int(temps*20)%24*15),proj(p))
    for p,t in session.eclats:
        x,y=proj(p)
        for i in range(8):
            a=i*2.39
            d=(1.03-t)*taille*(.4+i*.06)
            dx,dy=math.cos(a),math.sin(a)
            pg.draw.line(surface,(172,197,173),(x+dx*d,y+dy*d),(x+dx*(d+3),y+dy*(d+3)),2)
    def dessiner_npc(role,point,angle,index,pas):
        dist=session.joueur.distance_to(point)
        if dist>13:
            return
        diff=pg.Vector2(point)-session.joueur
        if dist>.8 and distance_mur(session.plan.grille,session.joueur+(.5,.5),
                                     diff.x/dist,diff.y/dist,dist)<dist-.2:
            return
        centre=proj(point)
        pg.draw.ellipse(surface,(49,54,57),(centre[0]-taille*.38,centre[1]+taille*.1,taille*.8,taille*.27))
        centrer(surface,personnage(role,index,pas,round(taille*1.28),round(angle/6)*6),centre)
    if session.lieu=="parc":
        dessiner_npc("garde",PERSONNEL,orientation(PERSONNEL,session.joueur),0,0)
    for i,v in enumerate(session.acteurs):
        anime=v.mode not in ("observe","ecoute") and v.chemin and v.attente<=0
        pas=(0,2,0,-2)[int(temps*4)%4] if anime else 0
        dessiner_npc("patient",v.p,v.angle,i,pas)
    if session.garde:
        dessiner_npc("garde",session.garde.p,session.garde.angle,0,0)
    app.dessiner_acteur("joueur",proj(session.joueur),regard,session.animation)
    if app.eclairage:
        app.eclairage.appliquer(surface,session.plan.grille,session.joueur,cam,taille,regard,
                                jardin=session.lieu=="parc")
    w,h=surface.get_size()
    u=app.echelle_interface()
    marge=round(14*u)
    fond=pg.Rect(marge,h-marge-round(55*u),round(242*u),round(55*u))
    app.plaque(surface,fond)
    for i,texte in enumerate((f"{mot('bouteilles')}   {session.stock}",mot("lancer"))):
        zone=pg.Rect(fond.x+round(10*u),fond.y+round((5+26*i)*u),fond.w-round(20*u),round((23-3*i)*u))
        ecrans.poser_texte(surface,zone,texte,round((23-4*i)*u),ecrans.CLAIR if not i else ecrans.DISCRET,"midleft")
    if session.cle:
        centrer(surface,app.atlas.sprite("cle",round(25*u),0),(fond.right-22*u,fond.top+18*u))
    titre=ecrans.texte_ajuste(mot(session.lieu),round(20*u),ecrans.CLAIR,w-2*marge)
    b=titre.get_rect().inflate(marge*2,marge)
    b.topleft=(marge,marge)
    app.plaque(surface,b)
    centrer(surface,titre,b.center)
    soupcon=max(v.soupcon for v in session.acteurs)
    if soupcon>.015:
        app.dessiner_invite(surface,mot("detection"),132,soupcon,(223,133,103))
    action=session.action_proche()
    if session.duree_message>0:
        app.dessiner_invite(surface,mot(session.message),79)
    elif action:
        app.dessiner_invite(surface,f"{app.libelle_touche(app.touche_relais())}  ·  {mot(action)}",79)
    ecrans.assombrir(surface,255*min(1,max(session.fondu/.65,session.escorte/1.35)))


def afficher_fin(app):
    app.arreter_musiques()
    jouer_son(bruit_manivelle(),app.volume)
    depart=pg.time.get_ticks()
    while True:
        age=pg.time.get_ticks()-depart
        app.fenetre.fill((15,18,23))
        ui=ecrans.Cadre(app.fenetre,820,420)
        ui.texte(mot("chapitre"),410,75,24,ecrans.ACCENT,"midtop")
        ui.texte(mot("fin"),410,130,68,ecrans.CLAIR,"midtop",titre=True,limite=720)
        ui.paragraphes([mot("phrase_fin")],67,238,686,78,28,ecrans.CLAIR,centre=True)
        if age>2200:
            ui.texte(mot("retour"),410,377,23,ecrans.DISCRET,"midtop",limite=640)
        if age<1400:
            ecrans.assombrir(app.fenetre,255-age*255/1400)
        pg.display.flip()
        for ev in pg.event.get():
            if app.evenement_interlude(ev) and age>2200:
                return
        app.horloge.tick(60)


def jouer_complexe(app):
    from game.ui.chapitres import pause_chapitre
    jeu=Infiltration(app.difficulte)
    visee=app.Visee()
    visee.reinitialiser(-90,pg.mouse.get_pos())
    precedent=None
    pas={}
    vent=None
    if pg.mixer.get_init():
        pas={True:pg.mixer.Sound("assets/audio/foret_pas.wav"),False:pg.mixer.Sound("assets/audio/pas.wav")}
        vent=pg.mixer.Sound("assets/audio/foret_vent.wav")
    pas_suivant=0
    pg.mouse.set_visible(True)
    ecrans.installer_curseur(True)
    try:
        while not jeu.fin:
            dt=min(.05,app.horloge.tick(60)/1000)
            lieu_avant=jeu.lieu
            cle_decor=(jeu.lieu,langue_actuelle())
            if precedent!=cle_decor:
                decor=DecorComplexe(jeu.plan,app.atlas)
                parc=jeu.lieu=="parc"
                if precedent is None or precedent[0]!=jeu.lieu:
                    app.arreter_musiques()
                    if parc and vent:
                        vent.set_volume(app.volume*.65)
                        vent.play(-1)
                    elif not parc:
                        app.lancer_musique("assets/audio/Amnesia_02.mp3")
                if app.eclairage:
                    lampes=([(32,34.4,0),(35,17.8,1),(53.6,8.5,0),(47.5,23,1),(16,30.5,1)] if parc else
                            [(x+.5,15,1) for x in (4,13,22,32,42)]+[(44.5,23,0),(6,6,0),(18.5,6,1),(5,26,1)])
                    app.eclairage.installer(jeu.plan.grille,lampes)
                precedent=cle_decor
            cam=camera(app,jeu,pg.mouse.get_pos())
            for ev in pg.event.get():
                if ev.type==pg.QUIT:
                    raise SystemExit
                if ev.type==pg.VIDEORESIZE and not app.plein_ecran:
                    app.redimensionner_jeu(*ev.size)
                elif ev.type==pg.KEYDOWN and ev.key==pg.K_ESCAPE:
                    resultat=pause_chapitre(app)
                    if resultat!="Continuer":
                        return resultat
                    if vent:
                        vent.set_volume(app.volume*.65)
                    pg.mouse.set_visible(True)
                    ecrans.installer_curseur(True)
                    app.horloge.tick()
                    dt=0
                elif ev.type==pg.KEYDOWN and ev.key==app.touche_relais():
                    jeu.agir()
                elif ev.type==pg.MOUSEBUTTONDOWN and ev.button==1:
                    point=tuple((s+c)/app.taille_case-.5 for s,c in zip(ev.pos,cam))
                    jeu.lancer(point)
            if jeu.fin:
                break
            if jeu.lieu!=lieu_avant:
                continue
            touches=pg.key.get_pressed()
            direction=app.directions_joueur(touches)
            course=touches[pg.K_LSHIFT] or touches[pg.K_RSHIFT]
            avant=jeu.animation
            jeu.marcher(direction,dt,course)
            jeu.avancer(dt)
            if lieu_avant!=jeu.lieu:
                continue
            if pg.mixer.get_init() and jeu.animation>avant and pg.time.get_ticks()>pas_suivant:
                jouer_son(pas[jeu.lieu=="parc"],app.volume*.28)
                pas_suivant=pg.time.get_ticks()+(320 if course else 490)
            for nom in jeu.sons:
                son=(son_court(nom) if nom in ("alarme","verre") else
                     bruit_manivelle() if nom=="verrou" else tintement(nom=="cle"))
                jouer_son(son,app.volume*.8)
            jeu.sons.clear()
            souris=pg.mouse.get_pos()
            cam=camera(app,jeu,souris)
            centre=tuple((p+.5)*app.taille_case-c for p,c in zip(jeu.joueur,cam))
            visee.avancer(direction,souris,centre,pg.mouse.get_pressed()[2])
            afficher(app,jeu,decor,cam,visee.angle)
            pg.display.flip()
        afficher_fin(app)
        return "Menu Principal"
    finally:
        app.arreter_musiques()
        ecrans.installer_curseur()


def jouer_chapitre_deux(app):
    from game.chapters.chapitre_prologue import jouer_prologue
    prologue=jouer_prologue(app)
    if prologue=="Recommencer":
        return prologue
    if not prologue:
        return "Menu Principal"
    return jouer_complexe(app)
