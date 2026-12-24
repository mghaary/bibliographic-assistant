=====================================================================
 ASSISTANT DE RECHERCHE BIBLIOGRAPHIQUE
 Interroger en langage naturel un corpus d'articles scientifiques (PDF)
 et obtenir des réponses sourcées (citations : fichier + page)
=====================================================================

TABLE DES MATIÈRES
   1. Présentation
   2. Démarrage rapide (la méthode la plus simple)
   3. Prérequis
   4. Installation manuelle (avec pip)
   5. Configuration (fichier .env)
   6. Utilisation
   7. Structure du projet
   8. Déploiement avec Docker (optionnel)
   9. Publication sur GitHub
  10. Déploiement en ligne (optionnel)
  11. Tests
  12. Dépannage
  13. Limites connues
  14. Contenu des livrables
  15. Travail en équipe (collaborateurs)


1. PRÉSENTATION
---------------
L'application répond à des questions sur vos articles PDF et cite ses
sources : chaque affirmation renvoie à un passage précis (fichier, page).

Principe (RAG = Retrieval-Augmented Generation) :
  PDF --pypdf--> texte --> passages --embeddings--> index FAISS
  Question --embedding--> recherche des 5 passages les plus proches
  passages + question --> LLM (API) --> réponse avec citations [n]

Technologies : Python, pypdf (extraction PDF), sentence-transformers
(embeddings locaux, multilingues) ou API OpenAI, faiss-cpu (index
vectoriel), API de LLM (Groq, OpenAI ou Anthropic), Streamlit
(interface web).


2. DÉMARRAGE RAPIDE
-------------------
WINDOWS
  1) Installer Python 3.10 à 3.12 : https://www.python.org/downloads/
     (cocher « Add python.exe to PATH » dans l'installateur).
  2) Double-cliquer sur  install.bat
     Il crée l'environnement virtuel, exécute « pip install -r
     requirements.txt », crée le fichier .env et l'ouvre.
  3) Dans .env, coller votre clé après  GROQ_API_KEY=  puis enregistrer.
     (Clé Groq : https://console.groq.com/keys . Il est aussi possible de
     coller la clé directement dans l'application, étape 5.)
  4) Double-cliquer sur  run.bat
     L'application s'ouvre dans le navigateur : http://localhost:8501
  5) Dans l'application : ajouter les PDF (barre latérale), cliquer sur
     « Indexer / réindexer », puis poser vos questions.

LINUX / MACOS
  bash install.sh
  nano .env            (coller la clé après GROQ_API_KEY=)
  bash run.sh

La première indexation télécharge le modèle d'embeddings (Internet
nécessaire, une seule fois) : elle peut prendre quelques minutes.


POUR L'ÉVALUATEUR (depuis GitHub)
  Sans Git : sur la page du dépôt, « Code » > « Download ZIP », puis
  extraire l'archive. Avec Git :
      git clone https://github.com/VOTRE_COMPTE/NOM_DU_DEPOT.git
      cd NOM_DU_DEPOT
  Ensuite : Windows -> install.bat, coller une clé Groq dans .env,
  run.bat ; Linux/macOS -> bash install.sh, nano .env, bash run.sh.
  La clé API n'est jamais publiée sur GitHub : l'évaluateur utilise la
  sienne (gratuite sur https://console.groq.com/keys) ou une clé fournie
  séparément par l'auteur. Dans l'application : indexer, puis questionner.

3. PRÉREQUIS
------------
  - Python 3.10 à 3.12 (si l'installation de faiss-cpu échoue avec une
    version plus récente, installer Python 3.12)
  - Connexion Internet (installation, premier téléchargement du modèle,
    appels à l'API du LLM)
  - Environ 3 Go d'espace disque (PyTorch + modèle d'embeddings)
  - Une clé API : Groq (par défaut), OpenAI ou Anthropic
  - Des PDF contenant du texte. Les PDF scannés (images) ne sont pas
    lus (pas d'OCR).


4. INSTALLATION MANUELLE (équivalent de install.bat / install.sh)
-----------------------------------------------------------------
Ouvrir un terminal dans le dossier du projet, puis :

  Windows (PowerShell)                 Linux / macOS
  --------------------                 -------------
  python -m venv venv                  python3 -m venv venv
  venv\Scripts\activate                source venv/bin/activate
  pip install -r requirements.txt      pip install -r requirements.txt
  copy .env.example .env               cp .env.example .env
  notepad .env                         nano .env

Si PowerShell refuse l'activation (« l'exécution de scripts est
désactivée ») :
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Lancer ensuite :  streamlit run app.py


5. CONFIGURATION (fichier .env)
-------------------------------
Pas de guillemets, pas d'espaces autour du signe =. Exemple (Groq) :

  LLM_PROVIDER=groq
  LLM_MODEL=llama-3.3-70b-versatile
  GROQ_API_KEY=gsk_votre_cle

  EMBED_PROVIDER=local
  EMBED_MODEL=paraphrase-multilingual-MiniLM-L12-v2

Variables disponibles :
  LLM_PROVIDER     groq | openai | anthropic
  LLM_MODEL        nom du modèle du fournisseur choisi
  GROQ_API_KEY / OPENAI_API_KEY / ANTHROPIC_API_KEY   clé du fournisseur
  EMBED_PROVIDER   local (défaut, gratuit) | openai
  EMBED_MODEL      modèle d'embeddings (défaut : multilingue, 384 dim.)
  CHUNK_SIZE       taille d'un passage en caractères (défaut 900)
  CHUNK_OVERLAP    chevauchement entre passages (défaut 150)
  TOP_K            nombre de passages envoyés au LLM (défaut 5)

Le nom des variables doit être exact (LLM_PROVIDER, et non LLMA_PROVIDER
ni LLM-PROVIDER). Si vous changez de modèle d'embeddings, réindexer.
SÉCURITÉ : ne jamais publier le fichier .env (il est exclu par .gitignore).


6. UTILISATION
--------------
INTERFACE WEB (recommandée) : lancer run.bat / bash run.sh
  - Barre latérale : ajout de PDF, bouton « Indexer / réindexer »,
    champ pour coller une clé API, réglage du nombre de passages.
  - Zone centrale : conversation. Sous chaque réponse, le bloc
    « Sources » montre le fichier, la page, le score et l'extrait.

LIGNE DE COMMANDE (environnement virtuel activé) :
  python main.py ingest                 indexe les PDF de data/pdfs
  python main.py ask "Votre question"   pose une question
  python main.py chat                   conversation (q pour quitter)

Fichiers et dossiers manipulés :
  data/pdfs/   dépôt des articles PDF
  index/       index généré (faiss.index + chunks.json), recréé par
               l'indexation ; supprimer ces deux fichiers force une
               reconstruction complète.

Commandes utiles sur les fichiers (PowerShell) :
  dir data\pdfs                          lister les PDF du corpus
  copy "C:\chemin\*.pdf" data\pdfs\      ajouter des PDF
  del index\faiss.index, index\chunks.json    réinitialiser l'index
(Linux/macOS : ls data/pdfs ; cp /chemin/*.pdf data/pdfs/ ;
 rm -f index/faiss.index index/chunks.json)


7. STRUCTURE DU PROJET
----------------------
  app.py                  interface web Streamlit
  main.py                 interface ligne de commande
  install.bat / run.bat   installation et lancement (Windows)
  install.sh / run.sh     installation et lancement (Linux / macOS)
  requirements.txt        dépendances Python
  .env.example            modèle de configuration (copier en .env)
  .gitignore              fichiers exclus de GitHub (.env, venv, index)
  .dockerignore           fichiers exclus de l'image Docker
  .streamlit/             thème Streamlit + modèle de secrets
  Dockerfile, docker-compose.yml   déploiement conteneurisé
  biblio/config.py        paramètres
  biblio/pdf_extract.py   extraction pypdf, nettoyage, découpage
  biblio/embeddings.py    embeddings : local | openai | dummy (tests)
  biblio/index.py         index FAISS (IndexFlatIP, similarité cosinus)
  biblio/llm.py           LLM : groq | openai | anthropic | echo (tests)
  biblio/rag.py           pipeline : indexation + question/réponse
  data/pdfs/              articles PDF du corpus
  index/                  index généré
  tests/test_pipeline.py  tests de bout en bout hors-ligne
  docs/                   rapport PDF et présentation PPTX


8. DÉPLOIEMENT AVEC DOCKER 
--------------------------------------
Prérequis : Docker Desktop. Le fichier .env doit exister (section 5).

  docker compose up --build
  -> application sur http://localhost:8501  (arrêt : Ctrl+C)

Sans compose (PowerShell) :
  docker build -t biblio-assistant .
  docker run --rm -p 8501:8501 --env-file .env `
      -v "${PWD}/data:/app/data" -v "${PWD}/index:/app/index" biblio-assistant

Ligne de commande dans le conteneur :
  docker run --rm -it --env-file .env -v "${PWD}/data:/app/data" `
      -v "${PWD}/index:/app/index" biblio-assistant python main.py ingest

Les clés ne sont pas copiées dans l'image (.dockerignore) : elles sont
transmises par --env-file.


9. PUBLICATION SUR GITHUB
-------------------------
Prérequis : compte GitHub, Git installé, dépôt VIDE créé sur github.com
(sans README ni .gitignore ajoutés par GitHub).
Le fichier .gitignore doit exister AVANT le premier « git add » : il
empêche d'envoyer .env (clés API), venv/ et index/.

  git config --global user.name  "Votre Nom"
  git config --global user.email "vous@exemple.com"
  git init
  git branch -M main
  git add .
  git status          (vérifier : .env et venv ne doivent PAS apparaître)
  git commit -m "Assistant de recherche bibliographique (RAG)"
  git remote add origin https://github.com/VOTRE_COMPTE/NOM_DU_DEPOT.git
  git push -u origin main

Le dépôt contient alors le code, README.txt, requirements.txt et le
dossier docs/ (rapport PDF + présentation PPTX).
Si une clé API a été envoyée par erreur : la révoquer immédiatement et
en créer une nouvelle (la supprimer du dépôt ne suffit pas).
Pour récupérer le projet sur une autre machine :
  git clone https://github.com/VOTRE_COMPTE/NOM_DU_DEPOT.git
puis suivre la section 2.


10. DÉPLOIEMENT EN LIGNE 
----------------------------------------------------------------
  1) Pousser le projet sur GitHub (section 9).
  2) https://share.streamlit.io -> se connecter avec GitHub ->
     « Create app » : dépôt, branche main, fichier principal app.py.
  3) « Advanced settings » > « Secrets » : coller le contenu de
     .streamlit/secrets.toml.example (en mettant votre vraie clé).
  4) « Deploy », puis dans l'application : ajouter les PDF et cliquer
     sur « Indexer / réindexer ».
Limites : le disque est temporaire (PDF et index disparaissent au
redémarrage) et la mémoire de l'offre gratuite est limitée : le modèle
d'embeddings local peut être trop lourd. Pour une démonstration
fiable, lancer l'application en local (section 2).


11. TESTS
---------
  python tests/test_pipeline.py
Crée 3 PDF synthétiques, construit un index avec un embedding factice
et vérifie que la recherche retrouve le bon document. Aucune clé API
ni Internet requis. Le test utilise reportlab (inclus dans requirements.txt).


12. DÉPANNAGE
-------------
  « Python introuvable » : réinstaller Python en cochant « Add python.exe
      to PATH », ou essayer « py » à la place de « python ».
  Activation du venv bloquée (PowerShell) : voir section 4.
  Erreur pendant « pip install » : vérifier la connexion Internet ;
      essayer Python 3.12 ; relancer install.bat.
  « No module named ... » : l'environnement virtuel n'est pas activé
      (utiliser run.bat, ou venv\Scripts\activate).
  Première indexation très lente : téléchargement du modèle (une fois).
  « Aucun texte extrait » : data/pdfs est vide, ou PDF scannés.
  « FileNotFoundError ... faiss.index » : indexer d'abord (bouton
      « Indexer / réindexer » ou python main.py ingest).
  « Clé API manquante » / erreur d'authentification : clé absente ou
      incomplète dans .env, ou nom de variable incorrect (section 5).
  Erreur 429 (Groq) : limite de requêtes atteinte, patienter un peu.
  Réponses hors sujet : augmenter TOP_K, réindexer avec d'autres
      CHUNK_SIZE / CHUNK_OVERLAP.
  Le port 8501 est occupé : streamlit run app.py --server.port 8502


13. LIMITES CONNUES
-------------------
  - Pas d'OCR ; tableaux et formules mal extraits par pypdf.
  - Index FAISS exact (IndexFlatIP) : adapté jusqu'à quelques dizaines
    de milliers de passages.
  - Le LLM peut mal attribuer une citation : vérifier les sources.


14. CONTENU DES LIVRABLES
-------------------------
  README.txt        ce fichier (installation et déploiement)
  docs/Rapport_Assistant_Recherche_Bibliographique.pdf
  docs/Presentation_Assistant_Recherche_Bibliographique.pptx
  code source       app.py, main.py, biblio/, tests/


15. TRAVAIL EN ÉQUIPE (COLLABORATEURS)
--------------------------------------
Pour le propriétaire du dépôt : GitHub > Settings > Collaborators >
« Add people » > nom d'utilisateur ou e-mail. Le collaborateur accepte
l'invitation reçue par e-mail.

Pour le collaborateur (une fois : installation, sections 2 et 5) :
  git clone https://github.com/COMPTE/NOM_DU_DEPOT.git
  cd NOM_DU_DEPOT
  git checkout -b ma-modification     (une branche par modification)
  ... modifier les fichiers, tester (run.bat ou python tests/test_pipeline.py) ...
  git status
  git add .
  git commit -m "Description courte de la modification"
  git push -u origin ma-modification
Puis, sur GitHub : « Compare & pull request » > le propriétaire relit
et clique sur « Merge ». Pour récupérer les changements des autres :
  git checkout main
  git pull

