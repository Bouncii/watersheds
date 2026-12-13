from pathlib import Path
import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.enums import Resampling
from scipy.ndimage import distance_transform_edt
import matplotlib.pyplot as plt

def fusionner_dalles(dossier: str, resolution_cible: float = 2.0):
    fichiers = sorted(Path(dossier).glob("*.tif"))
    if not fichiers:
        raise FileNotFoundError(f"Aucun fichier .tif trouvé dans '{dossier}'")
    print(f"{len(fichiers)} dalles trouvées. Fusion à {resolution_cible} m en cours...")

    datasets = [rasterio.open(f) for f in fichiers]
    try:
        nodata_src = datasets[0].nodata
        mosaique, transform = merge(
            datasets,
            res=resolution_cible,
            resampling=Resampling.average
        )
    finally:
        for ds in datasets:
            ds.close()

    Z = mosaique[0].astype(np.float32)

    # Nettoyage des valeurs manquantes (NoData)

    # valeurs absurdes
    trop_basses = Z < -1000
    Z[trop_basses] = np.nan

    # la valeur nodata déclarée dans les fichiers
    if nodata_src is not None:
        cases_nodata = Z == nodata_src
        Z[cases_nodata] = np.nan

    if np.isnan(Z).any():
        indices = distance_transform_edt(np.isnan(Z), return_distances=False, return_indices=True)
        Z = Z[tuple(indices)]

    x_min = float(transform.c)
    y_max = float(transform.f)
    res = float(transform.a)

    print(f"Grille prête : {Z.shape[1]} x {Z.shape[0]} points | Altitude : {Z.min()} m à {Z.max()} m")
    return Z, x_min, y_max, res


if __name__ == "__main__":
    Z, x_min, y_max, res = fusionner_dalles("dalles_chartreuse", resolution_cible=5.0)

    np.savez_compressed("chartreuse_mnt.npz", Z=Z, x_min=x_min, y_max=y_max, res=res)
    print("Fichier 'chartreuse_mnt.npz' créé avec succès !")

    plt.figure(figsize=(8, 7))
    plt.imshow(Z, cmap="terrain")
    plt.colorbar(label="Altitude (m)")
    plt.title(f"MNT Chartreuse fusionné ({Z.shape[1]}x{Z.shape[0]} points, pas = {res} m)")
    plt.show()