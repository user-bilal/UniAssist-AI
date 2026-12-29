# UniAssist AI
University chatbot using Streamlit, n8n, Gemini and Supabase pgvector (RAG).
**All data is demonstration data, not verified by Superior University.**

```mermaid
flowchart LR
 S[Student] --> A[Streamlit] --> N[n8n webhook] --> E[Gemini embedding] --> D[(Supabase)] --> G[Gemini answer] --> A
```

## Setup (in order)
You need Python 3.10+, a Gemini API key (Google AI Studio), a Supabase project and n8n.

1. **Supabase:** open SQL Editor and run `database/schema.sql`. Copy the project URL and a secret key (`sb_secret_...`).
2. **n8n:** import both files in `n8n/`. Create three *Header Auth* credentials:
   - Webhook nodes: name `X-Webhook-Secret`, value a long random password.
   - Embed and Generate nodes: name `x-goog-api-key`, value your Gemini key.
   - Search Supabase and Upsert nodes: name `apikey`, value the Supabase secret key.
3. Select those credentials in each node, replace `YOUR_PROJECT` in the two Supabase URLs, then publish (activate) both workflows.
4. **Local:**
   ```
   python -m venv .venv
   .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   copy .env.example .env          # macOS/Linux: cp
   ```
   Put the two **Production** webhook URLs and the password in `.env`.
5. `python scripts/ingest_knowledge_base.py`
6. `streamlit run app.py`

Model names, top-k and threshold are at the top of the chatbot's **Validate** node. Chunk size is in the ingestion **Chunk** node. The embedding model is also in both embed URLs; if you change it, re-ingest everything.

## GitHub
Create an empty repository, then:
```
git init
git add .
git status        # .env must NOT be listed
git commit -m "UniAssist AI"
git branch -M main
git remote add origin https://github.com/YOUR_NAME/UniAssist-AI.git
git push -u origin main
```

## Streamlit Community Cloud
Create app, pick the repository and `app.py`, and paste the two lines from `.streamlit/secrets.toml.example` with real values under Advanced settings > Secrets. n8n is hosted separately and must be reachable from the internet.

## Manual tests (pending until your services are connected)
| Ask or do | Expected |
|---|---|
| Admission requirements for BSCS | Eligibility, with sources |
| "How long is it?" afterwards | 4 years |
| BSCS fee | PKR 95,000 plus 8,000, marked as demo |
| Unrelated or unknown policy | "I couldn't find verified information..." |
| Empty message | Nothing is sent |
| n8n switched off, or wrong key | Error message, no invented answer |

Automated: `pip install pytest` then `python -m pytest`.

## Troubleshooting
- 403: the webhook passwords differ. 404: use the production URL and activate the workflow.
- Always "couldn't find": run ingestion, or lower `threshold`.
- Errors or rate limits: check n8n **Executions**.

## WhatsApp (future, not connected)
Add a WhatsApp Trigger that maps the phone number to `session_id` and the text to `message`, stores recent history, calls this chat webhook, and sends `answer` back.

## Limitations
Demo data; memory lasts one browser session; scanned PDFs need OCR; deleted or shortened documents leave old rows (delete them in Supabase before re-ingesting); broad "list everything" questions depend on top-k.
