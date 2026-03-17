import string

translator = str.maketrans('','',string.punctuation)
texte = "Bonjour, dit le lapin. Bonjour à toi !"

texte = texte.translate(translator)

print(texte)