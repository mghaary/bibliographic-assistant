=====================================================================
 ASSISTANT DE RECHERCHE BIBLIOGRAPHIQUE  (RAG sur PDF scientifiques)
=====================================================================

Depot GitHub : https://github.com/mghaary/bibliographic-assistant

1. PRESENTATION
---------------
Cet outil permet d'interroger en langage naturel un corpus d'articles
scientifiques au format PDF et d'obtenir des reponses SOURCEES : chaque
affirmation est accompagnee d'une citation [n] qui renvoie au fichier
PDF et au numero de page.

Principe (RAG - Retrieval Augmented Generation) :
  PDF --pypdf--> texte --> chunks --embeddings--> index FAISS
  Question --embedding--> recherche top-k dans FAISS --> extraits
  extraits + question --> LLM (API) --> reponse avec citations [n]

Technologies : Python 3.10+, pypdf, faiss-cpu, sentence-transformers
(embeddings locaux) ou API OpenAI (embeddings), Streamlit (interface web),
LLM via API Groq, Anthropic ou OpenAI.

2. STRUCTURE DU PROJET
----------------------
  app.py                  interface web Streamlit
  main.py                 interface ligne de commande (ingest / ask / chat)
  requirements.txt        dependances Python
  .env.example            modele de configuration (cles API, modeles)
  .gitignore              fichiers exclus de GitHub (.env, venv, index)
  Dockerfile              deploiement conteneurise
  readme.txt              ce fichier (installation et deploiement)
  biblio/config.py        parametres (chunking, top-k, modeles)
  biblio/pdf_extract.py   extraction pypdf + nettoyage + decoupage
  biblio/embeddings.py    embeddings : local | openai | dummy (tests)
  biblio/index.py         index FAISS (IndexFlatIP, cosinus)
  biblio/llm.py           appel du LLM : groq | anthropic | openai | echo (tests)
  biblio/rag.py           pipeline ingestion + question/reponse + citations
  data/pdfs/              DEPOSER ICI les articles PDF
  index/                  index genere (faiss.index + chunks.json)
  tests/test_pipeline.py  tests de bout en bout hors-ligne
  docs/                   rapport PDF et presentation PPTX

3. PREREQUIS
------------
  - Python 3.10 ou superieur
  - Git (pour cloner le depot)
  - Acces Internet pour installer les paquets (et telecharger le modele
    d'embeddings la premiere fois)
  - Une cle API pour le LLM : Groq (GROQ_API_KEY), Anthropic
    (ANTHROPIC_API_KEY) ou OpenAI (OPENAI_API_KEY)
  - Docker (uniquement pour la section 7)
  - Les PDF doivent contenir du texte. Les PDF scannes (images) ne sont
    pas lus par pypdf : il faudrait un OCR (ex. pytesseract), non inclus.

4. INSTALLATION (Windows / Linux / macOS)
-----------------------------------------
  a) Recuperer le projet :
       git clone https://github.com/mghaary/bibliographic-assistant.git
       cd bibliographic-assistant

  b) Creer et activer un environnement virtuel :
       python -m venv venv
       Linux/macOS :  source venv/bin/activate
       Windows     :  venv\Scripts\activate

  c) Installer les dependances :
       pip install -r requirements.txt

  d) Configurer les cles API :
       Linux/macOS :  cp .env.example .env
       Windows     :  copy .env.example .env
     puis editer .env et renseigner GROQ_API_KEY (ou ANTHROPIC_API_KEY /
     OPENAI_API_KEY).
     Ne JAMAIS publier le fichier .env (GitHub, rapport, etc.).

5. UTILISATION EN LOCAL
-----------------------
  INTERFACE WEB (recommande) :
       streamlit run app.py
     puis ouvrir http://localhost:8501 . Ajouter les PDF dans la barre
     laterale, cliquer sur "Indexer / reindexer", puis poser les questions.

  LIGNE DE COMMANDE :
  1) Copier les articles PDF dans  data/pdfs/
  2) Construire l'index (a refaire quand les PDF changent) :
       python main.py ingest
  3) Poser une question :
       python main.py ask "Quelle methode les auteurs utilisent-ils ?"
  4) Ou ouvrir une conversation :
       python main.py chat        (taper q pour quitter)

  Exemple de sortie :
       Les auteurs utilisent l'auto-attention [1][3] ...
       Sources :
         [1] paper_nlp.pdf, p.2  (similarite 0.61)
         [3] paper_nlp.pdf, p.5  (similarite 0.48)

6. CONFIGURATION (fichier .env ou variables d'environnement)
-----------------------------------------------------------
  LLM_PROVIDER     groq | anthropic | openai
  LLM_MODEL        nom du modele du fournisseur choisi
                   (ex. llama-3.3-70b-versatile pour Groq)
  GROQ_API_KEY     cle API Groq (si LLM_PROVIDER=groq)
  ANTHROPIC_API_KEY / OPENAI_API_KEY   cles des autres fournisseurs
  EMBED_PROVIDER   local (defaut) | openai
  EMBED_MODEL      paraphrase-multilingual-MiniLM-L12-v2 (defaut, multilingue)
  CHUNK_SIZE       taille d'un passage en caracteres (defaut 900)
  CHUNK_OVERLAP    chevauchement entre passages (defaut 150)
  TOP_K            nombre de passages envoyes au LLM (defaut 5)

  Important : si vous changez de modele d'embeddings, relancer
  "python main.py ingest" (les dimensions des vecteurs different).

7. DEPLOIEMENT AVEC DOCKER
--------------------------
  Construire l'image (une seule fois, a la racine du projet) :
       docker build -t biblio-assistant .

  A) Interface web Streamlit (http://localhost:8501) :
       docker run --rm -it --env-file .env -p 8501:8501 -v "<chemin>/data:/app/data" -v "<chemin>/index:/app/index" --entrypoint streamlit biblio-assistant run app.py --server.address=0.0.0.0

  B) Ligne de commande :
       docker run --rm -it --env-file .env -v "<chemin>/data:/app/data" -v "<chemin>/index:/app/index" biblio-assistant ingest
       docker run --rm -it --env-file .env -v "<chemin>/data:/app/data" -v "<chemin>/index:/app/index" biblio-assistant chat

  Notes :
  - Remplacer <chemin> par le chemin absolu du projet
    (Windows PowerShell : ${PWD} ; Linux/macOS : $(pwd)).
  - --env-file .env transmet les cles API au conteneur (le fichier .env
    n'est jamais copie dans l'image ni envoye sur GitHub).
  - Les volumes -v conservent les PDF et l'index apres l'arret du
    conteneur.

8. PUBLICATION SUR GITHUB
-------------------------
  Prerequis : un compte GitHub, Git installe, et un depot VIDE cree sur
  github.com (sans README, sans .gitignore, sans licence).

  Le fichier .gitignore doit exister AVANT le premier "git add" : il
  empeche d'envoyer .env (cles API), venv/ et index/. Contenu :
       .env
       venv/
       index/
       __pycache__/

    git config --global user.name  "Votre Nom"
    git config --global user.email "vous@exemple.com"
    git init
    git branch -M main
    git add .
    git status                  (verifier : .env et venv ne doivent PAS apparaitre)
    git commit -m "Assistant de recherche bibliographique (RAG)"
    git remote add origin https://github.com/mghaary/bibliographic-assistant.git
    git push -u origin main
    git ls-files                (verifier que .env n'est PAS dans la liste)

  Problemes frequents :
  - "Push cannot contain secrets" : une cle API est dans le commit.
    Retirer .env de l'index (git rm --cached .env), l'ajouter a
    .gitignore, puis refaire le commit (git commit --amend).
  - "email privacy restrictions" : utiliser l'adresse noreply de GitHub
    (ID+compte@users.noreply.github.com) dans git config user.email.
  - Si une cle API a ete envoyee par erreur sur GitHub : la revoquer
    immediatement et en creer une nouvelle (la supprimer du depot ne
    suffit pas).

9. DEPLOIEMENT EN LIGNE (Streamlit Community Cloud)
---------------------------------------------------
  1) Pousser le projet sur GitHub (section 8).
  2) Aller sur https://share.streamlit.io , se connecter avec GitHub,
     puis "Create app" : choisir le depot, la branche main et le
     fichier principal  app.py .
  3) Dans "Advanced settings" > "Secrets", coller (format TOML) :
       LLM_PROVIDER = "groq"
       LLM_MODEL = "llama-3.3-70b-versatile"
       GROQ_API_KEY = "gsk_..."
       EMBED_PROVIDER = "local"
       EMBED_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
  4) Cliquer sur "Deploy", puis dans l'application : ajouter les PDF et
     cliquer sur "Indexer / reindexer".
  Limites : le disque est temporaire (PDF et index disparaissent au
  redemarrage) et l'offre gratuite a une memoire limitee ; le modele
  d'embeddings local peut etre lourd. La cle API ne doit jamais etre
  ecrite dans le code : uniquement dans "Secrets". Pour une demonstration
  fiable, lancer l'application en local (section 5) ou avec Docker
  (section 7).

10. TESTS
---------
  python tests/test_pipeline.py
  Les tests creent 3 PDF synthetiques, construisent un index avec un
  embedding factice et verifient que la recherche retrouve le bon
  document. Ils ne necessitent ni cle API ni Internet.

11. DEPANNAGE
-------------
  - "Aucun texte extrait" : PDF absents de data/pdfs ou PDF scannes.
  - "FileNotFoundError ... faiss.index" : lancer d'abord "ingest".
  - Erreur d'authentification : verifier la cle dans .env.
  - Reponses hors sujet : augmenter TOP_K, ou ajuster CHUNK_SIZE.
  - Docker : "port is already allocated" : fermer Streamlit local ou
    utiliser -p 8502:8501 puis ouvrir http://localhost:8502 .

12. LIMITES CONNUES
-------------------
  - Pas d'OCR, tableaux et formules mal extraits par pypdf.
  - Index FlatIP exact : suffisant jusqu'a quelques dizaines de milliers
    de passages ; au-dela, passer a un index IVF ou HNSW de FAISS.
  - Le LLM peut mal citer : toujours verifier les passages sources.