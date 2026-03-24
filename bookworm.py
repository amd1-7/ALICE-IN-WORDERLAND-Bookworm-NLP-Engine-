import requests
from requests.exceptions import ConnectionError, HTTPError, RequestException,Timeout
import argparse
import re
import nltk
from joblib import Memory
from nltk import word_tokenize,sent_tokenize
from nltk.corpus import stopwords
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction import text
import networkx as nx
from sklearn.decomposition import NMF
from sklearn.metrics.pairwise import cosine_similarity
from pprint import pprint
import spacy

cache = './cache'
mem = Memory(cache,verbose=0)

@mem.cache
def cleanbook(book_id:str):

    url = f'https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}'

    try:
        reponse = requests.get(url)
        reponse.raise_for_status()

        text = reponse.text
    except ConnectionError as erreur:
        print(f'Connection error: {erreur}')
    except HTTPError as erreur:
        print(f'HTTP Error: {erreur.response.status_code}')
    except RequestException as erreur:
        print(f'Requests exception error: {erreur}')
    except Timeout as erreur:
        print(f'Timeout over: {erreur}')


    start = re.search(r'\*\*\* START OF .*?\*\*\*',text)
    if start:
        text = text[start.start():]
    
    end = re.search(r'\*\*\* END OF .*?\*\*\*',text)
    if end:
        text = text[:end.end()]
    
    return text.strip()

def anayze_lexicon(text:str):
    decoupe = word_tokenize(text)
    clean = []
    
    for i in decoupe:
        i = i.lower()
        if i.isalpha():
            clean.append(i)
    
    token = len(clean)
    typ = len(set(clean))

    hap = 0

    for key,value in Counter(clean).items():
        if value == 1:
            hap += 1
    
    resultat = {
        'tok':0,
            'typ':0,
            'hap':0,
            'ttr':0,
            'mwl':0,
            'mwf':0
        }
    if not token == 0:
        ttr = typ/token # Proportion de nombre unique

        moyenne = 0
        for i in clean:
            moyenne += len(i)
        mwl = moyenne/token # Moyenne longeur des mots

        mwf = token/typ # Proportion repetition des mots

        resultat = {
            'tok':token,
            'typ':typ,
            'hap':hap,
            'ttr':ttr,
            'mwl':mwl,
            'mwf':mwf
            }
    return resultat

def extract_topics(texte:str):
    texte = texte.split('Chapter')
    
    nb_docs = len(texte)
    
    # LOGIQUE DE SÉCURITÉ ABSOLUE
    if nb_docs <= 5:
        # Très peu de texte : on accepte tout (min 1 doc, max 100%)
        m_df = 1.0
        n_df = 1
    elif nb_docs <= 10:
        # Texte moyen : au moins 2 docs, mais pas tous (max_df = nb_docs - 1)
        m_df = nb_docs - 1 
        n_df = 2
    else:
        # Gros texte : on repasse sur des pourcentages agressifs
        m_df = 0.3
        n_df = 2

    stop_words = list(text.ENGLISH_STOP_WORDS)
    modelvectorisation = TfidfVectorizer(stop_words=stop_words,min_df=n_df,max_df=m_df,token_pattern=r'(?u)\b[a-zA-Z]{4,}\b')
    vecteur_fit = modelvectorisation.fit_transform(texte)

    modelAllocation = NMF(n_components=2, max_iter=200,random_state=17)
    modelAllocation.fit(vecteur_fit)

    mot_vocabulaire = modelvectorisation.get_feature_names_out()

    resultat = {}

    for i,poids_mots in enumerate(modelAllocation.components_):
        indice_top_mots = poids_mots.argsort()[-5:][::-1]

        top_mots = [mot_vocabulaire[index] for index in indice_top_mots]

        resultat[f'SUJET N°{i+1}'] = top_mots
    
    return resultat

def decoupe(texte:str):
        for i in range(0,len(texte),10000):
            yield texte[i:i + 10000]

def extract_entities(text:str):
    generateur_blocs = decoupe(text)
    nlp = spacy.load('en_core_web_sm')

    characters = []
    location = []
    for doc in nlp.pipe(generateur_blocs):
        for ent in doc.ents:
            if ent.label_ == 'PERSON':
                valeur = ent.text.upper()
                valeur = valeur.strip()
                valeur = re.sub(r'[\r\n]+','',valeur)
                if re.search(r'[0-9]',valeur):
                    continue
                characters.append(valeur)

            elif ent.label_ in ['LOC','GPE']:
                valeur = ent.text.upper()
                valeur = valeur.strip()
                valeur = re.sub(r'[\r\n]+','',valeur)

                if re.search(r'[0-9]',valeur):
                    continue
                if isinstance(valeur,str):
                    if valeur.isalpha():
                        location.append(valeur)
    resultat = {
        'characters':list(set(characters)),
        'locations':list(set(location))
        }
    
    return resultat

def summarize(text:str):
    texte = re.sub(r'[\r\n\t]+', ' ', text)
    phrases = [p.strip() for p in sent_tokenize(text=texte) if len(p.strip()) > 10]

    phrases_pertinentes = phrases[:500]

    nltk.download('stopwords', quiet=True)
    stop_words = stopwords.words('english')
    
    Vecteur = TfidfVectorizer(stop_words=stop_words)
    matrice = Vecteur.fit_transform(phrases_pertinentes)

    matrice_similaire = cosine_similarity(matrice, matrice)

    Graph = nx.from_numpy_array(matrice_similaire)
    scores = nx.pagerank(G=Graph)

    meilleurs_index = sorted(scores, key=scores.get, reverse=True)[:5]
    
    phrases_resumees = [phrases_pertinentes[i] for i in meilleurs_index]

    return ' '.join(phrases_resumees)

@mem.cache
def similar(id):
    livres = {
    11: "Alice's Adventures in Wonderland",
    12: "Through the Looking-Glass",
    16: "Peter Pan",
    55: "The Wonderful Wizard of Oz",
    113: "The Secret Garden",
    120: "Treasure Island",
    236: "The Jungle Book",
    108: "The Return of Sherlock Holmes",
    834: "The Memoirs of Sherlock Holmes",
    863: "The Mysterious Affair at Styles",
    1661: "The Adventures of Sherlock Holmes",
    61262: "Poirot Investigates",
    69087: "The murder of Roger Ackroyd",
    70114: "The Big Four",
    35: "The Time Machine",
    36: "The War of the Worlds",
    84: "Frankenstein; Or, The Modern Prometheus",
    159: "The island of Doctor Moreau",
    164: "Twenty Thousand Leagues under the Sea",
    345: "Dracula"
    }
    if id not in livres.keys():
        return f'ID n°{id} n\'est pas dans les livres sélectionnés {livres}'
    dictionnaire = {}
    for i in livres.keys():
        texte = cleanbook(i)
        
        dictionnaire[i] = texte

    model = TfidfVectorizer(stop_words='english')

    X = model.fit_transform(dictionnaire.values())

    liste_ids = list(dictionnaire.keys())
    index_id = liste_ids.index(id)

    vecteur_ref = X[index_id]

    similarité = cosine_similarity(vecteur_ref,X).flatten()

    resultat = sorted(
        zip(dictionnaire.keys(),similarité),
        key= lambda x: x[1],
        reverse=True)
    
    resultat = resultat[1:]

    resultat = [x for x in resultat if x[0] != id]

    return [livres[x[0]] for x in resultat[:5]]









        

        
        


    
    
        

        















































if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Analyse de livre provenant de l\'organisation Gutenberg')

    parser.add_argument('id',type=int,default=0,help='Entrez l\'id du livre.')
    parser.add_argument('--lexdiv',action='store_true',help='Afficher les statistiques de la diversité lexicale')
    parser.add_argument('--topics',action='store_true',help='Afficher les sujets abordés par le livre')
    parser.add_argument('--entities',action='store_true',help='Afficher les personnages et les lieux evoqué dans le film')
    parser.add_argument('--summarize',action='store_true',help='Phrase résumant le mieu le livre')
    parser.add_argument('--similar',type=int,help='Entrez l\'id du livre pour trouver des livres similaires')

    arg = parser.parse_args()
    texte = cleanbook(arg.id)
    
    if arg.lexdiv:
        print('Analyse Lexicale:\n')
        pprint(anayze_lexicon(texte))
    
    if arg.topics:
        print('\nSUJETS:\n',)
        pprint(extract_topics(texte))

    if arg.entities:
        print('\nENTITÉS:\n')
        pprint(extract_entities(texte))
    if arg.summarize:
        print('\nSUMMARIZE\n')
        pprint(summarize(texte))
    
    if arg.similar:
        print('\nSIMILAR:')
        pprint(similar(arg.similar))
    if not arg.id:
        parser.print_help()