"""Silhouettes et accessoires que le joueur peut reconnaître dans la pénombre."""
import math
from functools import lru_cache

import pygame as pg

from game.visuals.decor import nuance


def puits():
    img = pg.Surface((88,83),pg.SRCALPHA)
    pg.draw.ellipse(img,(39,49,46,190),(9,47,69,34))
    pg.draw.ellipse(img,(73,84,81),(12,37,63,40))
    pg.draw.ellipse(img,(88,95,89),(12,31,63,39))
    pg.draw.ellipse(img,(154,154,129),(12,29,63,33))
    pg.draw.ellipse(img,(75,80,76),(18,33,51,25))
    pg.draw.ellipse(img,(31,43,49),(22,34,43,22))
    pg.draw.arc(img,(84,119,125),(25,40,37,13),3.65,5.4,2)
    for i in range(13):
        a = i*math.tau/13
        ox,oy = math.cos(a),math.sin(a)
        pg.draw.line(img,(100,107,94),(43+ox*30,45+oy*16),(43+ox*24,45+oy*12),2)
    for i in range(12):
        petites = (15+(i*13)%50,55+(i*7)%14)
        pg.draw.line(img,((118,134,97),(136,139,106),(101,122,93))[i%3],
                     petites,(petites[0]+4,petites[1]-1),1)
    for x in (25,64):
        pg.draw.rect(img,(72,54,46),(x-3,19,9,36),border_radius=1)
        pg.draw.line(img,(157,130,91),(x,19),(x,49),2)
    pg.draw.line(img,(110,82,60),(26,29),(64,29),4)
    pg.draw.line(img,(182,154,100),(50,28),(50,46))
    pg.draw.polygon(img,(87,66,55),((44,46),(55,44),(53,54),(46,54)))
    pg.draw.arc(img,(157,146,111),(44,41,11,8),0,math.pi,1)
    toit = ((14,20),(26,5),(63,5),(75,20),(70,25),(19,25))
    pg.draw.polygon(img,(62,53,55),toit)
    pg.draw.polygon(img,(111,86,75),((15,19),(27,6),(62,6),(73,19)))
    for y in (9,13,17):
        pg.draw.line(img,(69,60,56),(21+(17-y)//2,y),(69-(17-y)//2,y))
    pg.draw.line(img,(162,125,94),(14,20),(75,20),2)
    return img


def rocher():
    img = pg.Surface((77,62),pg.SRCALPHA)
    pg.draw.ellipse(img,(37,49,48,210),(3,31,72,28))
    contour = ((5,45),(9,26),(23,11),(46,5),(66,17),(73,35),(63,50),(34,57))
    pg.draw.polygon(img,(66,75,74),contour)
    pg.draw.polygon(img,(111,121,114),((9,26),(23,11),(46,5),(57,16),(46,29),(23,34)))
    pg.draw.polygon(img,(145,150,132),((18,23),(27,13),(46,7),(55,14),(37,22),(28,26)))
    pg.draw.polygon(img,(91,103,101),((57,16),(66,17),(73,35),(59,38),(36,49),(23,34),(46,29)))
    pg.draw.lines(img,(56,67,66),False,((46,8),(44,18),(53,24),(51,31),(61,38),(63,50)),2)
    for x,y in ((13,30),(20,24),(29,11),(47,11),(61,19),(9,38)):
        pg.draw.ellipse(img,(87,111,87),(x,y,9,4))
        pg.draw.line(img,(132,147,105),(x+2,y),(x+6,y-1))
    for x,y in ((8,46),(28,53),(63,44),(69,43)):
        pg.draw.polygon(img,(118,127,109),((x-5,y+3),(x-1,y-2),(x+5,y),(x+5,y+3)))
    return img


def borne():
    img = pg.Surface((50,56),pg.SRCALPHA)
    pg.draw.ellipse(img,(40,48,44,200),(6,38,39,15))
    pg.draw.rect(img,(85,97,91),(9,37,32,12),border_radius=4)
    pg.draw.polygon(img,(86,93,85),((14,44),(15,13),(23,6),(34,11),(36,41),(31,46)))
    pg.draw.polygon(img,(145,146,124),((15,13),(23,6),(26,14),(24,42),(15,44)))
    pg.draw.polygon(img,(109,116,101),((23,6),(34,11),(31,17),(26,14)))
    pg.draw.rect(img,(104,94,77),(17,25,8,7),border_radius=1)
    pg.draw.rect(img,(164,127,78),(18,26,6,4),border_radius=1)
    pg.draw.line(img,(54,65,65),(31,25),(28,33))
    pg.draw.line(img,(167,158,131),(17,15),(17,22))
    for x,y in ((12,43),(19,41),(28,44),(32,38)):
        pg.draw.ellipse(img,(91,114,83),(x,y,7,3))
    return img


def arbre_mort():
    img = pg.Surface((83,62),pg.SRCALPHA)
    pg.draw.ellipse(img,(37,47,43,180),(8,30,63,26))
    pg.draw.lines(img,(55,48,46),False,((22,49),(39,33),(68,17)),14)
    pg.draw.lines(img,(116,91,68),False,((22,45),(38,32),(67,16)),10)
    pg.draw.lines(img,(151,122,86),False,((23,41),(39,30),(66,13)),3)
    pg.draw.lines(img,(119,95,72),False,((48,26),(53,16),(52,6)),4)
    pg.draw.line(img,(93,71,57),(41,34),(65,38),4)
    pg.draw.ellipse(img,(183,145,92),(64,11,12,10))
    pg.draw.ellipse(img,(133,101,67),(66,13,7,6),1)
    pg.draw.polygon(img,(84,64,51),((8,51),(16,40),(15,32),(26,29),(34,35),(32,43),(37,49),(25,48)))
    pg.draw.ellipse(img,(163,134,88),(15,29,19,12))
    pg.draw.ellipse(img,(111,88,64),(18,31,13,8),1)
    pg.draw.ellipse(img,(128,100,69),(22,33,7,5),1)
    return img


@lru_cache(maxsize=4)
def repere(nom):
    return {"rocher":rocher,"borne":borne,"ruine":puits,"arbre_mort":arbre_mort}[nom]()


def voiture_police():
    """Break de patrouille vu du dessus, avant à droite."""
    img = pg.Surface((106,61),pg.SRCALPHA)
    pg.draw.ellipse(img,(22,29,33,160),(1,8,105,52))
    for x in (16,73):
        for y in (4,46):
            pg.draw.rect(img,(27,31,37),(x,y,18,11),border_radius=3)
    coque = pg.Rect(4,6,98,47)
    pg.draw.rect(img,(49,58,66),coque,border_radius=10)
    pg.draw.rect(img,(181,192,187),coque.inflate(-4,-4),border_radius=8)
    for y in (10,45):
        pg.draw.line(img,(65,98,127),(13,y),(91,y),3)
        pg.draw.line(img,(221,218,191),(17,y-1),(84,y-1))
    # Vitrage continu puis montants, pavillon et reflets du pare-brise.
    pg.draw.rect(img,(39,55,66),(16,10,57,38),border_radius=7)
    pg.draw.polygon(img,(75,107,124),((64,12),(69,14),(75,21),(75,36),(69,44),(64,46),(60,42),(60,16)))
    pg.draw.lines(img,(145,166,171),False,((71,16),(73,21),(69,32)),2)
    pg.draw.rect(img,(80,103,114),(18,14,12,30),border_radius=4)
    pg.draw.line(img,(133,152,152),(21,20),(26,16))
    pg.draw.rect(img,(205,209,196),(29,13,33,32),border_radius=4)
    for x in (30,55):
        pg.draw.line(img,(80,92,96),(x,11),(x+2,14),2)
        pg.draw.line(img,(80,92,96),(x+2,44),(x,47),2)
    pg.draw.rect(img,(52,65,75),(41,13,9,32),border_radius=3)
    pg.draw.rect(img,(102,169,221),(42,15,7,10),border_radius=2)
    pg.draw.rect(img,(207,96,98),(42,33,7,10),border_radius=2)
    img.fill((196,220,224),(43,16,5,2))
    img.fill((240,185,173),(43,34,5,2))
    for y,dy in ((12,1),(46,-1)):
        pg.draw.lines(img,(144,157,154),False,((77,y),(90,y+dy),(95,y+5*dy)))
        pg.draw.rect(img,(67,86,99),(63,y-7 if dy==1 else y+2,6,7),border_radius=2)
        pg.draw.rect(img,(242,224,169),(95,y+1 if dy==1 else y-6,4,7),border_radius=2)
        pg.draw.rect(img,(179,83,78),(6,y+3 if dy==1 else y-8,3,7),border_radius=2)
    pg.draw.rect(img,(57,69,76),(97,23,3,14),border_radius=1)
    pg.draw.line(img,(116,127,128),(87,16),(86,40))
    pg.draw.line(img,(65,89,113),(81,20),(81,36),3)
    return img


def policier():
    """La lampe tenue devant l'épaule droite suit la rotation de l'uniforme."""
    img = pg.Surface((40,40),pg.SRCALPHA)
    for x in (11,23):
        pg.draw.rect(img,(35,42,52),(x,22,7,11),border_radius=2)
        img.fill((87,93,91),(x+1,30,4,2))
    pg.draw.polygon(img,(38,51,65),((4,18),(9,13),(27,12),(34,16),(32,25),(24,30),(12,29),(6,24)))
    pg.draw.rect(img,(81,103,95),(9,15,17,12),border_radius=3)
    for y in (18,23):
        pg.draw.line(img,(207,202,137),(11,y),(24,y),2)
    pg.draw.ellipse(img,(165,129,103),(13,8,14,12))
    pg.draw.ellipse(img,(55,79,99),(12,6,16,11))
    pg.draw.line(img,(105,141,153),(14,9),(24,9),2)
    img.fill((222,187,115),(19,10,3,3))
    pg.draw.line(img,(52,67,79),(31,20),(29,12),5)
    pg.draw.circle(img,(166,131,105),(29,12),3)
    pg.draw.rect(img,(38,44,52),(26,4,6,11),border_radius=2)
    img.fill((238,223,174),(26,4,6,3))
    return img

def toile_toit(image,teinte,serre=False):
    """Faîtière, débords et reflets du toit déjà peint par DecorBatiments."""
    w,h = image.get_size()
    ombre = nuance(teinte,-29)
    image.fill(ombre,(0,0,w,4))
    image.fill(ombre,(0,h-6,w,6))
    image.fill(ombre,(0,0,5,h))
    image.fill(ombre,(w-5,0,5,h))
    for y,c in ((h//2-3,nuance(teinte,-17)),(h//2-1,nuance(teinte,32)),(h//2+2,teinte)):
        pg.draw.line(image,c,(6,y),(w-7,y),2)
    for x in (7,w-10):
        pg.draw.line(image,nuance(teinte,20),(x,7),(x,h-8),2)
    if serre:
        for x in range(18,w-25,39):
            for y in (h//4,h*3//4):
                pg.draw.line(image,nuance(teinte,27),(x-5,y+12),(x+13,y-6),2)
    else:
        for x in range(21,w-17,34):
            for y in (h//2-2,h-8):
                pg.draw.circle(image,nuance(teinte,-35),(x,y),1)
