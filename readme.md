# KlaasGPT

Private Streamlit-App mit Ollama Cloud.

## Features
- Passwort-Login in der App
- Klaas-Schreibstil
- Chat-Verlauf in der Session
- Reset-Button
- Streamlit Cloud ready

## Lokal starten

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud

1. Repo zu GitHub pushen
2. Auf Streamlit Community Cloud deployen
3. Secrets setzen
4. App privat teilen

## Benötigte Secrets

```toml
OLLAMA_API_KEY = "dein_key"
APP_PASSWORD = "dein_passwort"
```