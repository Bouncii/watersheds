import numpy as np
import matplotlib.pyplot as plt
from mnt import charger_mnt

VOISINES = [
    (-1, -1), (-1, 0), (-1, 1),
    ( 0, -1),          ( 0, 1),
    ( 1, -1), ( 1, 0), ( 1, 1),
]

ARRET = -1


def directions_d8(Z: np.ndarray, res: float) -> np.ndarray:
    """Pour chaque case, numéro de la voisine vers laquelle l'eau s'écoule ou ARRET"""
    nb_lignes, nb_colonnes = Z.shape

    # bordure infranchissable
    Z_borde = np.pad(Z, 1, constant_values=np.inf)

    meilleure_pente = np.zeros(Z.shape)
    direction = np.full(Z.shape, ARRET, dtype=np.int8)

    for numero, (dl, dc) in enumerate(VOISINES):
        voisine = Z_borde[1 + dl : 1 + dl + nb_lignes, 1 + dc : 1 + dc + nb_colonnes]

        # Une voisine en diagonale est plus loin
        distance = res * np.sqrt(dl * dl + dc * dc)
        pente = (Z - voisine) / distance

        plus_raide = pente > meilleure_pente
        meilleure_pente[plus_raide] = pente[plus_raide]
        direction[plus_raide] = numero

    return direction


def suivre_goutte(direction: np.ndarray, ligne: int, colonne: int) -> list[tuple[int, int]]:
    """Liste des cases traversées par une goutte posée en (ligne, colonne)."""
    chemin = [(ligne, colonne)]
    while direction[ligne, colonne] != ARRET:
        dl, dc = VOISINES[direction[ligne, colonne]]
        ligne, colonne = ligne + dl, colonne + dc
        chemin.append((ligne, colonne))
    return chemin


if __name__ == "__main__":
    mnt = charger_mnt("chartreuse_mnt_rempli.npz")  # produit par cuvettes.py
    Z = mnt.Z
    direction = directions_d8(Z, mnt.res)
    nb_arrets = np.sum(direction == ARRET)
    print(f"{nb_arrets} cases sans voisine plus basse sur {direction.size}")
    plt.figure(figsize=(8, 7))
    plt.imshow(Z, cmap="terrain")
    plt.colorbar(label="Altitude (m)")
    plt.title("Clique pour poser une goutte")

    def au_clic(evenement):
        if evenement.xdata is None:
            return
        colonne_depart = round(evenement.xdata)
        ligne_depart = round(evenement.ydata)

        chemin = suivre_goutte(direction, ligne_depart, colonne_depart)
        ligne_arrivee, colonne_arrivee = chemin[-1]
        print(f"Goutte partie à {Z[ligne_depart, colonne_depart]:.0f} m : "
              f"{len(chemin)} cases, arrêtée à {Z[ligne_arrivee, colonne_arrivee]:.0f} m")

        lignes = [l for l, c in chemin]
        colonnes = [c for l, c in chemin]
        plt.plot(colonnes, lignes, color="blue", linewidth=2)
        plt.plot(colonnes[0], lignes[0], "o", color="red")
        plt.plot(colonnes[-1], lignes[-1], "x", color="black", markersize=10)
        plt.draw()

    plt.gcf().canvas.mpl_connect("button_press_event", au_clic)
    plt.show()
