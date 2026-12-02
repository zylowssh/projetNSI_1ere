"""Quantités, raccourcis et recettes de l'inventaire."""
from collections import Counter


OBJETS = {
    "C":"cle", "P":"spray", "V":"bouteille",
    "R":"chiffon", "M":"allumettes",
}
NOMS = {
    "spray":"Spray", "bouteille":"Bouteille", "chiffon":"Chiffon",
    "allumettes":"Allumettes", "molotov":"Cocktail Molotov", "bandage":"Bandage antiseptique",
    "cle_maison":"Clé en fer",
}
RACCOURCIS = ("spray","bouteille","molotov","bandage")
RECETTES = {"molotov":{"chiffon":1,"bouteille":1,"allumettes":1},
            "bandage":{"chiffon":1,"bouteille":1}}
RECETTES_EXIGEANTES = {"molotov":{"chiffon":2,"bouteille":2,"allumettes":1},
                       "bandage":{"chiffon":2,"bouteille":1}}


class Sac:
    def __init__(self,recettes_exigeantes=False):
        self.stock = Counter()
        self.cases = [None]*5
        self.recettes = RECETTES_EXIGEANTES if recettes_exigeantes else RECETTES

    def ajouter(self,objet):
        self.stock[objet] += 1
        if objet in RACCOURCIS and objet not in self.cases:
            self.cases[self.cases.index(None)] = objet

    def retirer(self,objet,quantite=1):
        if self.stock[objet]<quantite:
            return False
        self.stock[objet] -= quantite
        if not self.stock[objet] and objet in self.cases:
            self.cases[self.cases.index(objet)] = None
        return True

    def peut_fabriquer(self,produit):
        return all(self.stock[objet]>=q for objet,q in self.recettes[produit].items())

    def fabriquer(self,produit):
        if not self.peut_fabriquer(produit):
            return False
        for objet,quantite in self.recettes[produit].items():
            self.retirer(objet,quantite)
        self.ajouter(produit)
        return True
