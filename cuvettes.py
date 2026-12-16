"""Remplissage des cuvettes (algorithme Priority-Flood, Barnes 2014).

On fait monter l'eau depuis les bords de la carte, toujours par la case la plus
basse atteinte. Une case plus basse que le niveau de l'eau est une cuvette :
on la remonte à ce niveau.

Lancer : python cuvettes.py
"""

import heapq

import numpy as np
import matplotlib.pyplot as plt

from mnt import charger_mnt
from d8 import VOISINES, ARRET, directions_d8

# Ce qu'on ajoute à une case remplie pour que l'eau puisse toujours descendre (0,1 mm)
EPSILON = 1e-4


def remplir_cuvettes(Z: np.ndarray) -> np.ndarray:
    """Renvoie une copie de Z où chaque cuvette est remplie jusqu'à son point de débordement."""
    nb_lignes, nb_colonnes = Z.shape

    # Copie en float64 : avec des altitudes autour de 2000 m,
    # le float32 ne saurait pas représenter une différence de 0,1 mm.
    Z_rempli = Z.astype(np.float64)
    deja_vue = np.zeros(Z.shape, dtype=bool)

    # File de priorité : heapq ressort toujours l'élément le plus petit,
    # donc ici la case la plus basse atteinte par l'eau.
    file = []

    # 1. L'eau entre par toutes les cases du bord
    cases_du_bord = []
    for colonne in range(nb_colonnes):
        cases_du_bord.append((0, colonne))
        cases_du_bord.append((nb_lignes - 1, colonne))
    for ligne in range(1, nb_lignes - 1):
        cases_du_bord.append((ligne, 0))
        cases_du_bord.append((ligne, nb_colonnes - 1))

    for ligne, colonne in cases_du_bord:
        heapq.heappush(file, (Z_rempli[ligne, colonne], ligne, colonne))
        deja_vue[ligne, colonne] = True

    # 2. On avance toujours depuis la case la plus basse déjà atteinte
    while file:
        niveau, ligne, colonne = heapq.heappop(file)

        for dl, dc in VOISINES:
            l = ligne + dl
            c = colonne + dc
            if l < 0 or l >= nb_lignes or c < 0 or c >= nb_colonnes:
                continue  # hors de la carte
            if deja_vue[l, c]:
                continue
            deja_vue[l, c] = True

            # 3. Voisine plus basse (ou égale) que le niveau de l'eau : c'est une cuvette,
            #    on la remonte juste au-dessus du niveau.
            if Z_rempli[l, c] <= niveau:
                Z_rempli[l, c] = niveau + EPSILON

            heapq.heappush(file, (Z_rempli[l, c], l, c))

    return Z_rempli


if __name__ == "__main__":
    mnt = charger_mnt("chartreuse_mnt.npz")

    print("Remplissage des cuvettes en cours...")
    Z_rempli = remplir_cuvettes(mnt.Z)

    hauteur_ajoutee = Z_rempli - mnt.Z
    cases_remplies = hauteur_ajoutee > 0.01  # plus d'1 cm : vraie cuvette, pas juste l'epsilon
    print(f"{np.sum(cases_remplies)} cases remplies, "
          f"profondeur max {hauteur_ajoutee.max():.1f} m, "
          f"surface {np.sum(cases_remplies) * mnt.aire_case() / 1e6:.2f} km²")

    avant = np.sum(directions_d8(mnt.Z, mnt.res) == ARRET)
    apres = np.sum(directions_d8(Z_rempli, mnt.res) == ARRET)
    print(f"Cases sans issue : {avant} avant, {apres} après (uniquement au bord)")

    # Même format que le MNT d'origine, pour pouvoir le relire avec charger_mnt
    np.savez_compressed("chartreuse_mnt_rempli.npz", Z=Z_rempli,
                        x_min=mnt.x_min, y_max=mnt.y_max, res=mnt.res)
    print("Fichier 'chartreuse_mnt_rempli.npz' créé.")

    plt.figure(figsize=(8, 7))
    plt.imshow(mnt.Z, cmap="gray")
    cuvettes = np.where(cases_remplies, 1.0, np.nan)  # NaN = case transparente
    plt.imshow(cuvettes, cmap="autumn", interpolation="nearest")
    plt.title("Cuvettes remplies (en rouge)")
    plt.show()
