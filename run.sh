#!/usr/bin/env bash
# Lancement sous Linux / macOS :  bash run.sh
cd "$(dirname "$0")"
if [ ! -f venv/bin/activate ]; then
  echo "L'installation n'a pas ete faite. Lancez d'abord : bash install.sh"
  exit 1
fi
source venv/bin/activate
exec streamlit run app.py
