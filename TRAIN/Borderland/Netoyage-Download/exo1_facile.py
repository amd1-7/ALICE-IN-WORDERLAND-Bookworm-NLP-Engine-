texte_brut = "BLABLABLA DEBUT DU MESSAGE SECRET Ceci est la donnée importante. FIN DU MESSAGE SECRET BLABLABLA"

inutile = texte_brut.split()

mot_à_supprimer = "FIN DU MESSAGE SECRET DEBUT DU MESSAGE SECRET"
mot_à_supprimer = mot_à_supprimer.split()
mot_à_supprimer = set(mot_à_supprimer)

for i in mot_à_supprimer:
    inutile.remove(i)
texte = ""
for i in inutile:
    texte += " "
    texte += i
print(texte)