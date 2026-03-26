import requests
from requests.exceptions import ConnectionError, HTTPError, RequestException,Timeout
import argparse
import re
import nltk
import matplotlib.pyplot as plt
from wordcloud import WordCloud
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
import json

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

@mem.cache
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

@mem.cache
def extract_topics(texte:str):
    texte = re.split(r'(?i)\b(?:chapter|part|book|adventure)\s+[ivxlcdm0-9]+', texte)

    texte = [s.strip() for s in texte if len(s.strip()) > 500]
    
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

    modelAllocation = NMF(n_components=4, max_iter=200,random_state=17)
    modelAllocation.fit(vecteur_fit)

    mot_vocabulaire = modelvectorisation.get_feature_names_out()

    resultat = {}

    for i,poids_mots in enumerate(modelAllocation.components_):
        indice_top_mots = poids_mots.argsort()[-10:][::-1]

        top_mots = [mot_vocabulaire[index] for index in indice_top_mots]

        resultat[i+1] = top_mots
    
    return resultat

def decoupe(texte:str):
        for i in range(0,len(texte),10000):
            yield texte[i:i + 10000]

@mem.cache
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

@mem.cache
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

    resultat = [x for x in resultat if x[0] != id]

    return [livres[x[0]] for x in resultat[:5]]

def get_metadata(book_id):
    categories = {
        11: "Children/Young Adult", 12: "Children / Young Adult", 16: "Children / Young Adult",
        55: "Children / Young Adult", 113: "Children / Young Adult", 120: "Children / Young Adult",
        236: "Children / Young Adult", 108: "Crime, Mystery & Thriller", 834: "Crime, Mystery & Thriller",
        863: "Crime, Mystery & Thriller", 1661: "Crime, Mystery & Thriller", 61262: "Crime, Mystery & Thriller",
        69087: "Crime, Mystery & Thriller", 70114: "Crime, Mystery & Thriller", 35: "Science-Fiction & Fantasy",
        36: "Science-Fiction & Fantasy", 84: "Science-Fiction & Fantasy", 159: "Science-Fiction & Fantasy",
        164: "Science-Fiction & Fantasy", 345: "Science-Fiction & Fantasy"
    }
    
    url = f'https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}'
    try:
        reponse = requests.get(url)
        reponse.raise_for_status()
        text_brut = reponse.text
        
        auteur_match = re.search(r'Author:\s*(.+)', text_brut, re.IGNORECASE)
        auteur = auteur_match.group(1).strip() if auteur_match else "Unknown"
        
    except RequestException:
        auteur = "Unknown"
        
    categorie = categories.get(book_id, "Unknown")
    
    return {"id": str(book_id), "authors": auteur, "bookshelves": categorie}


@mem.cache
def create_card(book_id):
    print(f"Génération de la carte pour l'ID {book_id} en cours (calculs lourds)...")
    
    metadata = get_metadata(book_id)
    texte = cleanbook(book_id)
    
    if not texte:
        return {"error": f"Impossible de traiter le texte pour l'ID {book_id}."}
        
    card = {
        "info": metadata,
        "lexdiv": anayze_lexicon(texte),
        "topics": extract_topics(texte),
        "entities": extract_entities(texte),
        "summary": summarize(texte),
        "similar": similar(book_id)
    }
    
    return card

def export(id):
    data = create_card(id)

    with open(f'book_card_{id}.json','w') as file:
        json.dump(data,file,indent=4)

def cloud(id):
    texte = cleanbook(id)
    nltk.download('stopwords', quiet=True)
    stop_words = stopwords.words('english')

    nuage = WordCloud(stopwords=stop_words)
    nuage.generate(texte)

    plt.imshow(nuage)
    plt.axis('off')
    plt.savefig(f'wordcloud_book_{id}.png')










        

        
        


    
    
        

        















































if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Moteur NLP pour Through the Looking-Glass")

    parser.add_argument('--lexdiv', type=int, metavar=' <ID>', help='Affiche les statistiques de diversité lexicale du livre')
    parser.add_argument('--topics', type=int, metavar=' <ID>', help='Affiche les sujets principaux du livre')
    parser.add_argument('--entities', type=int, metavar=' <ID>', help='Affiche les personnages et lieux du livre')
    parser.add_argument('--summarize', type=int, metavar=' <ID>', help='Affiche un résumé du livre')
    parser.add_argument('--similar', type=int, metavar=' <ID>', help='Affiche 5 livres similaires')
    parser.add_argument('--card', type=int, metavar=' <ID>', help='Génère la fiche métadonnées complète du livre')
    parser.add_argument('--export', type=int, metavar=' <ID>', help='Export la fiche métadonnées complète du livre en json')
    parser.add_argument('--wordcloud', type=int, metavar=' <ID>', help='Gérère un fichier PNG contenant les mots les plus utiliser du livre')

    args = parser.parse_args()

    if not any(vars(args).values()):
        parser.print_help()
    else:
        if args.lexdiv:
            print('\n--- Diversité Lexicale ---')
            texte = cleanbook(args.lexdiv)
            pprint(anayze_lexicon(texte))
            
        if args.topics:
            print('\n--- Sujets ---')
            texte = cleanbook(args.topics)
            pprint(extract_topics(texte))
            
        if args.entities:
            print('\n--- Entités ---')
            texte = cleanbook(args.entities)
            pprint(extract_entities(texte))
            
        if args.summarize:
            print('\n--- Résumé ---')
            texte = cleanbook(args.summarize)
            print(summarize(texte))
            
        if args.similar:
            print('\n--- Livres Similaires ---')
            pprint(similar(args.similar))
            
        if args.card:
            print('\n--- Fiche Récapitulative ---')
            fiche = create_card(args.card)
            pprint(fiche, sort_dicts=False)
        
        if args.wordcloud:
            print('\n--- Création du wordcloud en cours ---')
            cloud(args.wordcloud)
            print('\n--- Création du wordcloud terminée ---')
            
        
        if args.export:
            print('\n--- Exportation de la card en cours ---')
            export(args.export)
            print('\n--- Exportation de la card terminée ---')