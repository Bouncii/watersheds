from pathlib import Path
from urllib.parse import parse_qs, urlparse
import urllib.request

fichier_liens = Path("Liens_de_telechargement.txt")
dossier_sortie = Path("dalles_chartreuse")
dossier_sortie.mkdir(exist_ok=True)

urls = [ligne.strip() for ligne in fichier_liens.read_text(encoding="utf-8").splitlines() if ligne.strip()]
print(f"{len(urls)} dalles à télécharger.")

for i, url in enumerate(urls, 1):
    params = parse_qs(urlparse(url).query)
    nom_fichier = params["FILENAME"][0]
    destination = dossier_sortie / nom_fichier

    if destination.exists() and destination.stat().st_size > 10_000:
        print(f"[{i}/{len(urls)}] Déjà présent : {nom_fichier}")
    else:
        print(f"[{i}/{len(urls)}] Téléchargement de {nom_fichier}...")
        urllib.request.urlretrieve(url, destination)

print("Téléchargements terminés !")