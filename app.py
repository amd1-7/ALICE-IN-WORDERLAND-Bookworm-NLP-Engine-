import streamlit as st
import requests
import re
from bookworm import create_card

st.set_page_config(layout="wide")
st.title('📚 Librairie Fondation Gutenberg')

@st.cache_data
def recuperer_livres(nb_livres):
    liste_livres = []
    entetes = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    
    for i in range(1, nb_livres + 1):
        url = f'https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt'
        try:
            reponse = requests.get(url, timeout=3, headers=entetes)
            if reponse.status_code == 200:
                title_match = re.search(r'Title:\s*(.+)', reponse.text, re.IGNORECASE)
                title = title_match.group(1).strip() if title_match else f"Livre #{i}"
                liste_livres.append((i, title))
        except Exception:
            continue
    if not liste_livres:
        return [], []
        
    ids, titres = zip(*liste_livres)
    return list(ids), list(titres)

ids, titres = recuperer_livres(11)

st.sidebar.header("Navigation")
if titres:
    choix = st.sidebar.selectbox(label='Choisissez un livre', options=titres)
    bouton = st.sidebar.button(label='Récupérer les métadonnées')
else:
    st.error("Aucun livre n'a pu être chargé.")
    bouton = False

if bouton:
    index = titres.index(choix)
    vrai_id = ids[index]
    
    with st.spinner("Analyse du livre en cours..."):
        données = create_card(vrai_id)
        
    if "error" in données:
        st.error(données["error"])
    else:
        st.header(données['info'].get('authors', 'Auteur Inconnu'))
        st.caption(f"Catégorie : {données['info'].get('bookshelves', 'Non classé')} | ID Gutenberg : {données['info'].get('id')}")
        
        tab1, tab2, tab3, tab4 = st.tabs(["Résumé & Recommandations", "Lexique", "Sujets", "Entités"])
        
        with tab1:
            st.subheader("Résumé Généré")
            st.write(données['summary'])
            
            st.markdown("---")
            st.subheader("Livres similaires suggérés")
            similaires = données['similar']
            if isinstance(similaires, list):
                for sim in similaires:
                    st.markdown(f"- **{sim}**")
            else:
                st.warning(similaires) 
                
        with tab2:
            st.subheader("Diversité Lexicale")
            lex = données['lexdiv']
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Total Tokens", lex.get('tok', 0))
            col_b.metric("Mots uniques (Types)", lex.get('typ', 0))
            col_c.metric("Hapax (Mots uniques apparus 1 fois)", lex.get('hap', 0))
            
            col_d, col_e, col_f = st.columns(3)
            col_d.metric("Ratio TTR", f"{lex.get('ttr', 0):.3f}")
            col_e.metric("Longueur Moyenne d'un mot", f"{lex.get('mwl', 0):.2f}")
            col_f.metric("Fréquence Moyenne", f"{lex.get('mwf', 0):.2f}")

        with tab3:
            st.subheader("Extraction des Sujets (NMF)")
            for topic_id, mots in données['topics'].items():
                with st.expander(f"Sujet {topic_id}"):
                    # Affichage des mots sous forme de tags/badges
                    st.write(" • ".join(mots))
                    
        with tab4:
            col_loc, col_char = st.columns(2)
            with col_loc:
                st.subheader("Lieux identifiés")
                for loc in données['entities'].get('locations', []):
                    st.write(f"🌍 {loc}")
            with col_char:
                st.subheader("Personnages")
                for char in données['entities'].get('characters', []):
                    st.write(f"👤 {char}")