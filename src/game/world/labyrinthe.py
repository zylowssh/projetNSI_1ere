"""Creusement du labyrinthe sur une trame irrégulière, en coordonnées de cases."""
import random
from collections import deque


def voisins_ouverts(jeu, p):
    largeur, hauteur = len(jeu[0]), len(jeu)
    x,y = p
    for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
        if 0 <= nx < largeur and 0 <= ny < hauteur and jeu[ny][nx] != "#":
            yield nx,ny


def distances_depuis(jeu, depart, limite=None):
    distances = {depart: 0}
    file = deque([depart])
    while file:
        p = file.popleft()
        d = distances[p]
        if limite is not None and d >= limite:
            continue
        for v in voisins_ouverts(jeu,p):
            if v not in distances:
                distances[v] = d+1
                file.append(v)
    return distances


def itineraire(jeu, depart, but, limite):
    """Route locale pour contourner un angle ou rejoindre l'origine d'un bruit."""
    parents = {depart: None}
    file = deque([(depart,0)])
    while file:
        p,d = file.popleft()
        if p == but:
            # Inclure le centre de la case de départ pour pouvoir tourner dans un passage étroit.
            chemin = deque()
            while p is not None:
                chemin.appendleft(p)
                p = parents[p]
            return chemin
        if d == limite:
            continue
        for v in voisins_ouverts(jeu,p):
            if v not in parents and d+1+abs(v[0]-but[0])+abs(v[1]-but[1]) <= limite:
                parents[v] = p
                file.append((v,d+1))
    return deque()


def positions_axe(taille):
    centre = taille // 2
    positions = [centre]
    for sens in (-1, 1):
        dernier = centre
        limite = 2 if sens < 0 else taille - 3
        while abs(limite - dernier) >= 5:
            ecart = min(abs(limite - dernier), random.choice((5, 6, 6, 7)))
            dernier += sens * ecart
            positions.append(dernier)
    return sorted(positions)


def generer_jeu(nb_lignes, nb_colonnes):
    if min(nb_lignes, nb_colonnes) < 7:
        raise ValueError("Il faut au moins sept lignes et sept colonnes.")
    jeu = [["#"] * nb_colonnes for _ in range(nb_lignes)]
    xs, ys = positions_axe(nb_colonnes), positions_axe(nb_lignes)
    depart = (nb_colonnes // 2, nb_lignes // 2)
    centres = {(i, j): (x, y) for i, x in enumerate(xs) for j, y in enumerate(ys)}
    racine = (xs.index(depart[0]), ys.index(depart[1]))
    voisins = {s: [v for v in ((s[0]-1,s[1]), (s[0]+1,s[1]), (s[0],s[1]-1), (s[0],s[1]+1))
                   if v in centres] for s in centres}

    def ouvrir(x0, y0, x1, y1):
        # Réserver la bordure pour une seule porte.
        for y in range(max(1, y0), min(nb_lignes - 2, y1) + 1):
            for x in range(max(1, x0), min(nb_colonnes - 2, x1) + 1):
                jeu[y][x] = " "

    def passage(a, b):
        ax, ay = centres[a]
        bx, by = centres[b]
        # Des passages à deux ou trois cases restent franchissables avec la collision du joueur.
        epaisseur = random.choice((1, 2, 2))
        if ay == by:
            ouvrir(min(ax,bx), ay-1, max(ax,bx), ay-1+epaisseur)
        else:
            ouvrir(ax-1, min(ay,by), ax-1+epaisseur, max(ay,by))

    for x, y in centres.values():
        ouvrir(x-1, y-1, x+1, y+1)

    # Un arbre relie toutes les intersections. Repartir parfois d'une ancienne
    # intersection donne une alternance de longues galeries et de petits embranchements.
    visites = {racine}
    actifs = [racine]
    liaisons = {s: set() for s in centres}
    profondeur = random.uniform(0.72, 0.94)
    while actifs:
        indice = len(actifs)-1 if random.random() < profondeur else random.randrange(len(actifs))
        a = actifs[indice]
        possibles = [b for b in voisins[a] if b not in visites]
        if not possibles:
            actifs.pop(indice)
            continue
        b = random.choice(possibles)
        passage(a, b)
        liaisons[a].add(b)
        liaisons[b].add(a)
        visites.add(b)
        actifs.append(b)

    # Quelques impasses débouchent sur un raccourci. Les autres restent des culs-de-sac.
    impasses = [s for s in centres if s != racine and len(liaisons[s]) == 1]
    random.shuffle(impasses)
    boucles = random.randint(2,5) + len(centres)//16
    for a in impasses:
        candidats = [b for b in voisins[a] if b not in liaisons[a]]
        if candidats and len(liaisons[a]) == 1 and boucles:
            b = random.choice(candidats)
            passage(a,b)
            liaisons[a].add(b)
            liaisons[b].add(a)
            boucles -= 1
    alcoves = [s for s in centres if s != racine and len(liaisons[s]) <= 2]
    for s in random.sample(alcoves, min(len(alcoves), random.randint(3,7)+len(centres)//20)):
        x,y = centres[s]
        w,h = random.choice(((2,1), (1,2), (2,2)))
        ouvrir(x-w, y-h, x+w, y+h)

    # Choisir un côté avant la porte évite de placer systématiquement la sortie au sud.
    axe, sens = random.choice(((0,-1), (0,1), (1,-1), (1,1)))
    limite = (len(xs)-1, len(ys)-1)[axe] if sens == 1 else 0
    candidats = [centres[s] for s in centres if s[axe] == limite]
    distances = distances_depuis(jeu, depart)
    candidats.sort(key=distances.get, reverse=True)
    x,y = random.choice(candidats[:max(1, len(candidats)//2)])
    if axe == 0:
        bord = 0 if sens == -1 else nb_colonnes-1
        ouvrir(min(bord,x), y-1, max(bord,x), y+1)
        x = bord
    else:
        bord = 0 if sens == -1 else nb_lignes-1
        ouvrir(x-1, min(bord,y), x+1, max(bord,y))
        y = bord
    jeu[y][x] = "S"
    return jeu
