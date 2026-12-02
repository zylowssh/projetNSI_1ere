"""Une pression sur E donne une impulsion, la résistance augmente avec la charge."""
from dataclasses import dataclass


@dataclass
class AppuisRepetes:
    e_enfoncee: bool
    restant: int
    appuis: int = 0
    impulsion: float = 0.195
    charge: float = 0.0
    rebond: int = 0

    def touche(self,enfoncee):
        if enfoncee and not self.e_enfoncee and self.restant>0 and self.charge<1:
            self.appuis += 1
            self.charge = min(1.0,self.charge+self.impulsion)
            self.rebond = 8
        self.e_enfoncee = enfoncee

    def avancer(self):
        if self.charge>=1:
            return True
        self.charge = max(0.0,self.charge-(0.0015+0.0045*self.charge**2))
        self.rebond = max(0,self.rebond-1)
        self.restant = max(0,self.restant-1)
        return False
