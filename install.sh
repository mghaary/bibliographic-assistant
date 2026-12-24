#!/usr/bin/env bash
# Installation sous Linux / macOS :  bash install.sh
set -e
cd "$(dirname "$0")"
PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3 introuvable. Installez Python 3.10 a 3.12 : https://www.python.org/downloads/"
  exit 1
fi
if [ ! -d venv ]; then
  echo "Creation de l'environnement virtuel..."
  "$PY" -m venv venv
fi
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
mkdir -p data/pdfs index
echo
echo "Installation terminee."
echo "ETAPE SUIVANTE : editez .env (nano .env) et collez votre cle apres GROQ_API_KEY="
echo "Puis lancez l'application avec :  bash run.sh"
