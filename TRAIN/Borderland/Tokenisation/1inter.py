import re

texte = "L'horloge fait tic-tac, 106 fois !"

extract = re.findall(pattern='tic-tac',string=texte)

print(extract)