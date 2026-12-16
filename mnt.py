from dataclasses import dataclass

import numpy as np

@dataclass
class MNT:
    Z: np.ndarray
    x_min: float # bord gauche de la grille
    y_max: float # bord haut de la grille
    res: float # côté d'une case en mètre

    def nb_lignes(self) -> int:
        return self.Z.shape[0]

    def nb_colonnes(self) -> int:
        return self.Z.shape[1]

    def aire_case(self) -> float:
        return self.res*self.res


def charger_mnt(chemin: str) -> MNT:
    donnees = np.load(chemin)
    return MNT(
        Z=donnees["Z"],
        x_min=float(donnees["x_min"]),
        y_max=float(donnees["y_max"]),
        res=float(donnees["res"]),
    )
