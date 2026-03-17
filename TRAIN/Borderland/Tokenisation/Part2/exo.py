mots = ["le", "lapin", "blanc", "court", "vite", "très", "vite"]

tok = len(mots)

vocabulaire = ["thé", "montre", "thé", "chapelier", "montre", "fou", "thé"]

typ = len(set(vocabulaire))

print(typ)

from collections import Counter
texte = ["alice", "tombe", "dans", "le", "trou", "le", "trou", "est", "profond", "alice", "sourit"]

texteCount = Counter(texte)

hap = 0

for key,value in texteCount.items():
    if value == 1:
        hap += 1
print(hap)

if tok != 0:
    TTR = typ/tok #Proportion de mot unique
    MWL = 0 
    for i in set(vocabulaire):
        MWL += len(i)
    MWL = MWL/typ # Moyenne de longeur des mots
    MWF = tok/typ # Frequence d'utilisation de mot
else:
    tok =  {int(len(mots) * '0')}

def analyze_lexicon(tokens):
    tok = len(tokens)
    typ = len(set(tokens))
    hap = 0

    motCount = Counter(tokens)
    for key,value in motCount.items():
        if value == 1:
            hap += 1

    if tok != 0:
        TTR = typ/tok #Proportion de mot unique
        
        MWL = 0 
        for i in tok:
            MWL += len(i)
        MWL = MWL/typ # Moyenne de longeur des mots

        MWF = tok/typ # Frequence d'utilisation de mot
        return {
            'tok':tok,
            'typ':typ,
            'hap':hap,
            'mwl':MWL,
            'mwf':MWF,
            'ttr':TTR
            }
    else:
        return {
            'tok':0,
            'typ':0,
            'hap':0,
            'mwl':0,
            'mwf':0,
            'ttr':0
            }

