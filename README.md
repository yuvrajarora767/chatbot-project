# Nova Chatbot

A small Python chatbot web app using Flask, ChatterBot, NLTK, and spaCy. It includes a browser chat UI, starter responses, and a trainer for Cornell's Movie-Dialogs Corpus.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt
python app.py
```

Open http://127.0.0.1:5000.

ChatterBot is treated as an optional runtime engine. If its database or NLP model cannot initialize, Nova still serves the fallback responses and the health endpoint shows which layers are active.

## Train with Cornell dialogs

Download the free corpus from [Cornell Movie-Dialogs Corpus](https://www.cs.cornell.edu/~cristian/Cornell_Movie-Dialogs_Corpus.html), extract it, then run:

```bash
python scripts/train_cornell.py "data/cornell movie-dialogs corpus"
```

The generated `nova.sqlite3` file is local and ignored by git. The corpus itself is not bundled in this repository.

## Deploy to Heroku

```bash
heroku login
heroku create nova-chatbot
heroku config:set PYTHONUNBUFFERED=1
 git push heroku main
heroku open
```

The included `Procfile` starts Gunicorn. For durable trained data in production, attach a managed database or object storage instead of relying on Heroku's ephemeral filesystem.
