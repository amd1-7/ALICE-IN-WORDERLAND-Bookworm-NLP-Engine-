# Alice in worderland: Bookworm NLP Engine

## Description
Bookworm est un prototype de moteur NLP (Traitement du Langage Naturel) développé en interface ligne de commande (CLI). Ce projet a pour but d'aider les éditeurs à analyser rapidement de grandes quantités de textes issus du catalogue Project Gutenberg. 

L'outil génère des "fiches de lecture" automatisées (Book Cards) permettant d'extraire l'essence d'un livre sans avoir à le lire entièrement. Le moteur est conçu pour être rapide, léger, et utilise un système de mise en cache pour éviter de recalculer inutilement les opérations coûteuses en ressources.

## Fonctionnalités Principales
* **Analyse de la diversité lexicale :** Évalue la richesse du vocabulaire d'un auteur.
* **Modélisation de sujets (Topic Modeling) :** Extrait les 4 thèmes majeurs du texte à l'aide de l'algorithme TF-IDF et NMF.
* **Reconnaissance d'Entités Nommées (NER) :** Identifie et liste les personnages et les lieux via spaCy.
* **Génération de résumé :** Crée un résumé concis basé sur l'algorithme TextRank.
* **Moteur de recommandation :** Trouve les 5 livres les plus similaires dans le corpus en utilisant la similarité cosinus.
* **Génération de Fiche (Book Card) :** Compile l'intégralité des analyses dans une structure de données unique.
* **Bonus :** Exportation des fiches au format JSON et génération d'un nuage de mots (WordCloud) au format PNG.

## Prérequis et Installation
Assurez-vous d'avoir Python 3.8+ installé sur votre machine.

1. **Cloner le dépôt :**
```bash
    git clone git@github.com:amd1-7/ALICE-IN-WORDERLAND-Bookworm-NLP-Engine-.git
    cd ALICE-IN-WORDERLAND-Bookworm-NLP-Engine-.git
```

2. **Installer les dépendances :**
   Il est recommandé d'utiliser un environnement virtuel.
   ```bash
    pip install requests nltk matplotlib wordcloud joblib scikit-learn networkx spacy
   ```

4. **Télécharger les modèles linguistiques requis :**
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Utilisation
Le script fonctionne via des arguments en ligne de commande. Vous devez fournir le flag de l'opération souhaitée suivi de l'ID du livre Gutenberg.

**Exemples d'utilisation :**

* Afficher les statistiques de diversité lexicale du livre n°11 :
    ```bash
    python bookworm.py --lexdiv 11
    ```

* Extraire les sujets principaux du livre n°108 :
    ```bash
    python bookworm.py --topics 108
    ```

* Générer la fiche récapitulative complète (Book Card) pour le livre n°345 :
    ```bash
    python bookworm.py --card 345
    ```

* Exporter la fiche complète au format JSON pour un usage multiplateforme :
    ```bash
    python bookworm.py --export 164
    ```

* Générer un nuage de mots sous forme d'image PNG pour le livre n°12 :
    ```bash
    python bookworm.py --wordcloud 12
    ```

## Avertissement sur le Cache
Le système utilise joblib.Memory pour stocker les résultats des requêtes réseau et des calculs lourds dans un dossier local ./cache. Lors de la toute première exécution d'une commande sur un ID spécifique, le temps de traitement sera long. Les exécutions suivantes sur le même ID seront instantanées.
