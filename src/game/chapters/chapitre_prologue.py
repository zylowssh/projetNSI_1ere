"""La lettre qui précède le réveil au sous-sol."""
from array import array
from functools import lru_cache
import math
import random

import pygame as pg
from game.ui import ecrans
from game.world.appartement import Appartement, rect_pixels
from game.ui.chapitres import pause_chapitre
from game.visuals.decor import T
from game.systems.langues import langue_actuelle


POEMES = {
    "ru": ("Папа, мне нравится сад за палатой.",
           "Осенью пахнет и мокрой сосной.",
           "Мама мне снится живой, как когда-то.",
           "Очень грущу — и сестра посидит со мной.",
           "Грею ладошки о чашку с малиной",
           "И жду тебя, папа, мой самый любимый."),
    "fr": ("Au pied de mon lit, le jardin prend le frais.",
           "Ici, j’aime bien le matin quand il pleut.",
           "Depuis que maman est partie, tu le sais,",
           "Elle me manque à faire mal jusqu’aux yeux.",
           "Mais on vient m’écouter quand je peine à dormir.",
           "Oh papa, je te garde une place tout près,",
           "Ici, dans mes bras, quand tu voudras venir."),
    "en": ("Here on the ward I like watching the sky.",
           "Even the rain makes a song on the sill.",
           "Losing Mum hurt like the world had gone quiet.",
           "People here listen and sit with me still.",
           "My love to you, Dad, from my small window seat,",
           "Enough for the whole empty side of your sheet."),
}
MOTS = {"ru":"ПОМОГИ","en":"HELPME","fr":"AIDEMOI"}
TEXTES = {
    "ru": ("Звонок в дверь", "Вскрыть конверт", "Перечитать письмо", "Выйти из квартиры",
           "Папе", "Вглядеться в строки", "Первые буквы… «ПОМОГИ». Она ждёт меня.", "Сложить письмо"),
    "fr": ("La sonnette retentit", "Ouvrir l’enveloppe", "Relire la lettre", "Sortir de l’appartement",
           "Pour papa", "Observer les lignes", "Les initiales… « AIDE-MOI ». Elle m’attend.", "Replier la lettre"),
    "en": ("The doorbell rings", "Open the envelope", "Read the letter again", "Leave the apartment",
           "For Dad", "Look closer", "The first letters… “HELP ME”. She’s waiting for me.", "Fold the letter"),
}


@lru_cache(maxsize=1)
def sonnette():
    config = pg.mixer.get_init()
    if not config or config[1]!=-16:
        return None
    rate,_,channels = config
    pcm = array("h")
    for i in range(round(1.7*rate)):
        t = i/rate
        val = 0.
        for start,hz in ((0,748),(.37,594)):
            dt = t-start
            if dt>=0:
                val += min(1,dt*180)*math.exp(-dt*5.4)*(
                    math.sin(math.tau*hz*dt)+.25*math.sin(math.tau*hz*2.7*dt))
        pcm.extend([round(6100*val)]*channels)
    return pg.mixer.Sound(buffer=pcm.tobytes())


class AppartementNuit(Appartement):
    def dessiner_ville(self):
        rng = random.Random(511)
        base = self.decor.base
        w,h = base.get_size()
        horizon = self.origine[1]*T
        base.fill((20,23,35))
        for y in range(horizon+25):
            ratio = y/(horizon+25)
            base.fill((11+round(21*ratio),16+round(19*ratio),32+round(25*ratio)),(0,y,w,1))
        for _ in range(220):
            xy = (rng.randrange(w),rng.randrange(horizon))
            base.set_at(xy,(133,143,169))
        lune = ((self.origine[0]+7)*T,horizon-4*T)
        pg.draw.circle(base,(182,190,203),lune,16)
        for i in range(3):
            x = -32
            while x<w:
                bw,bh = rng.randint(27,78),rng.randint(18,65+i*20)
                by = horizon-46+i*27-bh
                base.fill((45-i*9,48-i*9,68-i*11),(x,by,bw,bh))
                for py in range(by+7,by+bh-4,9):
                    for px in range(x+4,x+bw-2,8):
                        if rng.random()<.22:
                            base.fill(rng.choice(((145,119,91),(96,110,138),(179,143,99))),(px,py,3,4))
                x += bw+rng.randint(1,8)
        for y in (horizon+3*T,horizon+22*T,horizon+27*T):
            base.fill((34,37,48),(0,y,w,2*T))
            for x in range(0,w,35):
                base.fill((88,84,85),(x,y+T,12,1))
            for x in range(29,w,186):
                pg.draw.circle(base,(46,43,47),(x,y-4),19)
                pg.draw.circle(base,(70,59,53),(x,y-4),10)
                pg.draw.circle(base,(219,178,115),(x,y-4),3)

    def soleil_interieur(self,sol):
        sol.fill((113,141,176),special_flags=pg.BLEND_RGB_MULT)
        for x,l in ((3,6),(16,10)):
            vitre = rect_pixels((x,1,l,1)).inflate(-7,-10)
            pg.draw.rect(sol,(52,76,108),vitre)
            pg.draw.line(sol,(130,156,183),vitre.topleft,vitre.topright,2)
            for px in range(vitre.left+8,vitre.right-2,32):
                pg.draw.line(sol,(31,40,59),(px,vitre.top),(px,vitre.bottom),2)
        # Petites lampes laissées allumées dans le vestibule et près du lit.
        for x,y,r in ((7,4,36),(10,17,51),(21,7,30)):
            img = pg.Surface((2*r,2*r))
            for rayon in range(r,0,-1):
                k=(1-rayon/r)**1.5
                pg.draw.circle(img,(round(65*k),round(44*k),round(17*k)),(r,r),rayon)
            sol.blit(img,(x*T-r,y*T-r),special_flags=pg.BLEND_RGB_ADD)


def afficher_lettre(app,fond,remarquee):
    code = langue_actuelle()
    mots = TEXTES[code]
    while True:
        fen = app.fenetre
        fond.dessiner(fen)
        ui = ecrans.Cadre(fen,760,565)
        feuille = ui.rect(0,0,760,565)
        pg.draw.rect(fen,(11,11,18),feuille.move(3,5))
        fen.blit(ecrans.matiere(feuille.size,(214,204,178),9),feuille)
        pg.draw.rect(fen,(161,143,116),feuille.inflate(-10,-10),1)
        ui.texte(mots[4],52,35,39,(76,57,51),serif=True,limite=640,hauteur=51)
        pg.draw.line(fen,(178,157,133),ui.rect(54,100,1,1).topleft,ui.rect(705,100,1,1).topleft)
        for i,ligne in enumerate(POEMES[code]):
            y=130+i*37
            ink=(65,52,48)
            if remarquee:
                pg.draw.rect(fen,(213,176,139),ui.rect(51,y-2,27,34),border_radius=2)
            ui.texte(ligne,53,y,25,ink,serif=True,limite=653,hauteur=29)
        if remarquee:
            ui.texte(mots[6],52,418,23,(111,54,49),serif=True,limite=657,hauteur=32)
        bouton = ui.bouton(mots[7 if remarquee else 5],402,478,303,51,primaire=True,centre=True)
        pg.display.flip()
        for ev in pg.event.get():
            app.evenement_interlude(ev)
            confirmer = (ev.type==pg.KEYDOWN and ev.key in (app.touche_relais(),pg.K_RETURN,pg.K_SPACE)
                         or ev.type==pg.MOUSEBUTTONDOWN and ev.button==1 and bouton.collidepoint(ev.pos))
            if confirmer and not getattr(ev,"repeat",False):
                if remarquee:
                    return True
                remarquee=True
            if ev.type==pg.KEYDOWN and ev.key==pg.K_ESCAPE:
                return remarquee
        app.horloge.tick(60)


def jouer_prologue(app):
    scene = AppartementNuit()
    ox,oy = scene.origine
    position = list(scene.depart)
    porte = (ox+10,oy+17.45)
    pg.mouse.set_visible(True)
    ecrans.installer_curseur(visee=True)
    regarde = app.Visee()
    regarde.reinitialiser(90,pg.mouse.get_pos())
    lu = sonne = False
    temps = foulee = 0.
    while True:
        dt = min(0.06,app.horloge.tick(60)/1000)
        temps += dt
        mots = TEXTES[langue_actuelle()]
        if not sonne and temps>=.85:
            sonne = True
            bruit = sonnette()
            if bruit:
                bruit.set_volume(app.volume)
                bruit.play()
        glisse = min(1,max(0,(temps-1.42)/.85))
        lettre = (ox+9.1,oy+18.0-glisse*1.35)
        proche_feuille = glisse==1 and math.dist(lettre,position)<1.32
        proche_porte = lu and math.dist(porte,position)<1.32
        for ev in pg.event.get():
            app.evenement_interlude(ev)
            if ev.type==pg.KEYDOWN:
                if ev.key==pg.K_ESCAPE:
                    action=pause_chapitre(app)
                    if action=="Recommencer":
                        return "Recommencer"
                    if action=="Menu Principal":
                        return False
                    app.horloge.tick()
                if ev.key==app.touche_relais():
                    if proche_porte:
                        return True
                    if proche_feuille:
                        lu = afficher_lettre(app,ecrans.Fond(app.fenetre.copy()),lu)
                        app.horloge.tick()
        dx,dy = app.directions_joueur(pg.key.get_pressed())
        before=tuple(position)
        steps=max(1,math.ceil(dt*60))
        for _ in range(steps):
            app.bouger(scene.grille,position,dx,dy,app.vitesse_base*.78*dt*60/steps)
        foulee+=math.dist(before,position)
        sz=app.taille_case
        camera=tuple(max(0,min((p+.5)*sz-v/2,n*sz-v))
                     for p,v,n in zip(position,app.fenetre.get_size(),(scene.decor.largeur,scene.decor.hauteur)))
        scene.decor.dessiner(app.fenetre,camera,sz)
        def proj(p):
            return tuple(round((i+.5)*sz-c) for i,c in zip(p,camera))
        if glisse>0:
            cx,cy=proj(lettre)
            rect=pg.Rect(0,0,round(sz*.77),round(sz*.45))
            rect.center=(cx,cy)
            pg.draw.rect(app.fenetre,(49,38,44),rect.move(2,2))
            pg.draw.rect(app.fenetre,(226,211,175),rect)
            pg.draw.lines(app.fenetre,(117,91,82),False,[rect.topleft,rect.center,rect.topright])
            pg.draw.circle(app.fenetre,(140,67,68),rect.center,max(1,sz//18))
        centre=proj(position)
        regarde.avancer((dx,dy),pg.mouse.get_pos(),centre,pg.mouse.get_pressed()[2])
        app.dessiner_acteur("joueur_appartement",centre,regarde.angle,foulee)
        if proche_feuille or proche_porte:
            action=mots[3 if proche_porte else 2 if lu else 1]
            app.dessiner_invite(app.fenetre,f"{app.libelle_touche(app.touche_relais())}  ·  {action}",106)
        elif .85<temps<4.2:
            app.dessiner_invite(app.fenetre,mots[0],106)
        if temps<.7:
            ecrans.assombrir(app.fenetre,255*(1-temps/.7))
        pg.display.flip()
