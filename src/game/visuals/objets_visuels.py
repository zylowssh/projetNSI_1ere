"""Sprites des objets lisibles au sol et dans les petites cases du sac."""
import math
import random

import pygame as pg


ENCRE = (37,32,40)


def planche():
    return pg.Surface((48,48),pg.SRCALPHA)


def detourer(image):
    return image.subsurface(image.get_bounding_rect()).copy()


def cle(fer=False):
    img = planche()
    ombre,metal,lumiere = ((56,72,83),(133,154,159),(215,222,210)) if fer else (
        (102,65,41),(192,146,75),(248,215,141))
    pg.draw.ellipse(img,ENCRE,(3,12,23,25))
    pg.draw.rect(img,ENCRE,(18,20,26,12),border_radius=2)
    pg.draw.rect(img,ENCRE,(34,26,10,11 if fer else 10),border_radius=1)
    if not fer:
        pg.draw.rect(img,ENCRE,(27,27,5,9))
    pg.draw.rect(img,ombre,(17,22,25,9))
    pg.draw.rect(img,metal,(19,22,23,5))
    img.fill(lumiere,(24,23,16,1))
    for x in (37,41) if fer else (29,36,41):
        pg.draw.line(img,metal,(x,28),(x,34),2)
    pg.draw.ellipse(img,ombre,(5,14,20,22))
    pg.draw.ellipse(img,metal,(5,14,18,19))
    pg.draw.arc(img,lumiere,(6,15,16,16),.25,3.45,2)
    pg.draw.ellipse(img,ENCRE,(10,20,9,9))
    pg.draw.ellipse(img,(0,0,0,0),(11,21,7,7))
    return detourer(pg.transform.rotate(img,28 if fer else 32))


def flacon(molotov=False):
    img = planche()
    verre = (100,66,49) if molotov else (52,100,93)
    bord = (154,109,70) if molotov else (86,153,139)
    reflet = (222,165,108) if molotov else (168,211,184)
    pg.draw.polygon(img,ENCRE,((19,5),(30,5),(30,15),(35,21),(37,38),(34,45),
                             (15,45),(11,40),(12,22),(18,16)))
    pg.draw.polygon(img,verre,((20,7),(28,7),(28,16),(34,23),(34,40),(31,43),
                              (16,43),(13,39),(14,23),(20,16)))
    pg.draw.lines(img,bord,False,((17,39),(16,25),(22,17),(22,9)),2)
    pg.draw.lines(img,reflet,False,((17,38),(17,26),(20,22)),2)
    pg.draw.line(img,bord,(19,40),(30,40),2)
    if molotov:
        pg.draw.polygon(img,(104,80,64),((19,12),(16,7),(19,4),(18,1),(25,2),(31,8),(29,13)))
        pg.draw.lines(img,(220,191,144),False,((20,11),(19,7),(21,4),(20,2),(26,4),(29,8)),3)
        pg.draw.line(img,(146,117,85),(20,13),(28,13),2)
    else:
        pg.draw.rect(img,(166,166,133),(19,4,11,4),border_radius=1)
        pg.draw.polygon(img,(193,183,145),((15,26),(32,25),(33,34),(17,36)))
        pg.draw.line(img,(105,116,91),(21,31),(29,30),2)
        img.fill((224,212,167),(20,27,10,1))
    return detourer(pg.transform.rotate(img,-19 if molotov else -25))


def spray():
    img = planche()
    pg.draw.rect(img,ENCRE,(13,11,23,34),border_radius=6)
    pg.draw.rect(img,(110,55,72),(15,12,19,31),border_radius=5)
    pg.draw.rect(img,(158,83,90),(16,16,15,23),border_radius=3)
    pg.draw.ellipse(img,(221,172,152),(16,12,17,7))
    pg.draw.rect(img,(76,79,86),(20,4,11,12),border_radius=2)
    pg.draw.rect(img,(139,144,138),(21,5,9,6),border_radius=1)
    img.fill((36,38,43),(25,6,4,2))
    pg.draw.line(img,(219,140,133),(18,19),(18,35),2)
    pg.draw.polygon(img,(220,203,165),((16,23),(34,23),(33,31),(16,32)))
    pg.draw.line(img,(127,68,77),(22,28),(29,26),2)
    pg.draw.line(img,(126,94,96),(19,42),(31,42))
    return detourer(pg.transform.rotate(img,-17))


def chiffon():
    img = planche()
    pg.draw.polygon(img,ENCRE,((7,11),(14,5),(31,10),(38,8),(42,31),(32,41),(14,43),(5,33)))
    pg.draw.polygon(img,(160,141,119),((8,12),(15,7),(30,12),(37,10),(40,30),(31,39),(14,41),(7,32)))
    pg.draw.polygon(img,(214,194,158),((9,13),(16,8),(29,12),(27,30),(16,35),(10,32)))
    pg.draw.lines(img,(114,95,81),False,((14,16),(22,15),(24,27),(34,29)),2)
    pg.draw.lines(img,(225,205,169),False,((15,36),(25,35),(31,33),(38,28)),2)
    for x in range(13,34,5):
        pg.draw.line(img,(178,159,135),(x,37-x%3),(x+1,40-x%3))
    return detourer(img)


def allumettes():
    img = planche()
    pg.draw.rect(img,ENCRE,(4,13,39,25),border_radius=3)
    pg.draw.rect(img,(100,71,64),(6,15,35,21),border_radius=2)
    pg.draw.rect(img,(222,190,142),(26,15,15,19),border_radius=1)
    for i in range(5):
        y = 17+i*4
        pg.draw.line(img,(249,217,157),(28,y),(39,y))
        pg.draw.circle(img,(147,58,62),(39,y),2)
    pg.draw.rect(img,(160,61,65),(6,12,23,24),border_radius=2)
    pg.draw.rect(img,(205,87,77),(7,14,20,18),1,border_radius=2)
    pg.draw.polygon(img,(239,198,127),((12,28),(12,23),(17,16),(17,21),(20,19),(23,25),(18,29)))
    for x in range(8,27,3):
        pg.draw.line(img,(98,58,54),(x,33),(x,35))
    return detourer(pg.transform.rotate(img,13))


def bandage():
    img = planche()
    pg.draw.polygon(img,ENCRE,((5,27),(22,25),(39,30),(43,39),(19,42),(4,36)))
    pg.draw.polygon(img,(204,190,154),((6,28),(23,27),(38,32),(40,38),(19,40),(6,35)))
    pg.draw.rect(img,ENCRE,(12,9,24,27),border_radius=7)
    pg.draw.rect(img,(183,177,156),(14,11,20,23),border_radius=6)
    pg.draw.ellipse(img,(235,219,177),(14,10,20,13))
    pg.draw.ellipse(img,(145,130,115),(20,13,9,7))
    pg.draw.ellipse(img,(224,200,155),(22,14,5,4))
    pg.draw.line(img,(118,151,130),(21,27),(29,27),2)
    pg.draw.line(img,(118,151,130),(25,24),(25,30),2)
    for x in range(8,17,3):
        pg.draw.line(img,(157,141,118),(x,32),(x+1,36))
    return detourer(img)


def note():
    img = planche()
    pg.draw.polygon(img,ENCRE,((8,5),(32,3),(41,13),(37,42),(10,44),(6,36)))
    pg.draw.polygon(img,(220,202,160),((10,7),(31,5),(39,13),(35,40),(11,42),(8,35)))
    pg.draw.polygon(img,(245,225,178),((31,5),(38,13),(29,16)))
    pg.draw.line(img,(158,137,111),(9,31),(36,29))
    for x,y,w in ((13,16,10),(13,21,21),(13,25,17),(13,34,13),(15,37,6)):
        pg.draw.line(img,(126,106,93),(x,y),(x+w,y-1),1)
    pg.draw.line(img,(181,132,109),(10,41),(34,39),1)
    return detourer(img)


def piege(ferme=False):
    img = planche()
    cy = 25
    h = 16 if ferme else 32
    pg.draw.ellipse(img,(43,42,47),(4,cy-h//2,40,h))
    pg.draw.ellipse(img,(120,104,87),(5,cy-h//2+1,38,h-3),3)
    pg.draw.arc(img,(174,148,112),(5,cy-h//2+1,38,h-3),0,math.pi,2)
    for i in range(12):
        a = math.tau*i/12
        x,y = 24+math.cos(a)*17,cy+math.sin(a)*(h/2-3)
        dent = ((x-2,y-1),(x+2,y+1),(x-math.cos(a)*4,y-math.sin(a)*5))
        pg.draw.polygon(img,(181,159,121),dent)
    pg.draw.rect(img,(92,88,84),(16,cy-3,16,6),border_radius=2)
    pg.draw.rect(img,(144,126,99),(18,cy-2,12,3),border_radius=1)
    for x in (4,40):
        pg.draw.rect(img,(135,102,84),(x,cy-5,4,10),border_radius=2)
    pg.draw.line(img,(108,103,93),(24,cy+2),(28,44),2)
    pg.draw.ellipse(img,(141,128,103),(26,42,6,4),1)
    return detourer(img)


def trou():
    img = planche()
    hasard = random.Random(140)
    for i in range(24):
        a = i*math.tau/24
        x,y = 24+math.cos(a)*17,25+math.sin(a)*12
        teinte = hasard.choice(((74,68,51),(97,91,65),(111,101,73),(58,72,57)))
        pg.draw.ellipse(img,teinte,(x-6,y-3,hasard.randrange(7,14),hasard.randrange(4,9)))
    pg.draw.ellipse(img,(44,43,40),(8,13,33,24))
    pg.draw.ellipse(img,(28,31,32),(10,14,28,19))
    pg.draw.ellipse(img,(16,23,24),(14,15,21,13))
    for x,y in ((7,20),(32,12),(38,26),(14,33)):
        pg.draw.lines(img,(113,112,74),False,((x,y),(x-2,y-6),(x+2,y-3)),1)
    return detourer(img)


def sprites_objets():
    return {"cle":cle(),"cle_maison":cle(fer=True),"spray":spray(),"bouteille":flacon(),
            "molotov":flacon(molotov=True),"chiffon":chiffon(),"allumettes":allumettes(),
            "bandage":bandage(),"note":note(),"piege":piege(),"piege_ferme":piege(ferme=True),
            "trou":trou()}
