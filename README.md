# Cambia outfit con un prompt

Prototipo gratuito in cui l'utente carica **una sola foto** e descrive a parole
il nuovo outfit, per esempio:

> red leather jacket, black t-shirt, dark jeans and white sneakers

L'app aggiunge automaticamente istruzioni per mantenere persona, volto, posa,
sfondo, luce e inquadratura.

## Architettura

- **GitHub** conserva il codice.
- **Streamlit Community Cloud** ospita gratuitamente l'interfaccia.
- **Qwen-Image-Edit-2511**, tramite il suo Space ufficiale su Hugging Face,
  esegue la modifica dell'immagine su ZeroGPU.
- Non viene usata una API commerciale, ma serve un token Hugging Face gratuito:
  lo Space ufficiale consuma la quota ZeroGPU dell'account associato al token.

## Avvio locale

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Token

L'utente può incollare il proprio token Hugging Face nell'interfaccia. In
alternativa, per un'app personale, puoi configurarlo nei secrets di Streamlit:

```toml
HF_TOKEN = "hf_..."
```

Non inserire mai il token nel repository GitHub. Se pubblichi l'app con il tuo
token nei secrets, le generazioni di tutti gli utenti consumeranno la tua
quota gratuita. Per un'app pubblica è meglio chiedere a ogni utente il proprio
token oppure ospitare il modello su hardware proprio.

## Pubblicazione

1. Carica `app.py`, `core.py`, `requirements.txt` e questo README su GitHub.
2. Collega il repository a Streamlit Community Cloud.
3. Scegli `app.py` come file principale.
4. Decidi se chiedere il token agli utenti o configurare il tuo nei secrets.

## Limiti

- La quota ZeroGPU gratuita è giornaliera e può esserci coda.
- La foto viene inviata a Hugging Face: serve il consenso della persona.
- Il modello può modificare leggermente volto, mani, accessori o sfondo.
- Prompt in inglese e molto specifici funzionano generalmente meglio.
- Eseguire Qwen-Image-Edit-2511 in locale è possibile, ma è un modello grande
  e richiede molta più memoria video rispetto a un modello virtual try-on
  specializzato.
