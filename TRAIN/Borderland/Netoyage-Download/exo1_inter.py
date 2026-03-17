import requests

import time
import os

url = 'https://www.gutenberg.org/cache/epub/17/pg17'




def download(url:str):
    nom_fichier = url.split('/')
    nom_fichier = nom_fichier[-1]

    if os.path.exists(nom_fichier):
        return 'fichier déjà installé'
    requete = requests.get(url=url)

    with open(nom_fichier,'w') as f:
        f.write(requete.text)
    return 'Instalation terminé'

start = time.perf_counter()
print(download(url),f'---  Temps:{time.perf_counter() - start:.4f}')



