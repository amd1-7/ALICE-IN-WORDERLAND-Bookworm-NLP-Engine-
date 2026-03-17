import nltk
from nltk.tokenize import word_tokenize

# On demande explicitement le nouveau paquet requis par ta version


# Notre phrase de test
texte = "It's 2 o'clock, we shouldn't be late!"

# Découpage intelligent de la phrase
tokens = word_tokenize(texte)

print(tokens)