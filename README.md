# Campus Cortex AI

Campus Cortex AI is a FastAPI backend that powers a WhatsApp-based school assistant.
It receives incoming WhatsApp messages from Twilio, identifies user intent with Gemini (or fallback logic), fetches data from PostgreSQL, and sends a reply back over WhatsApp.

## Features

- FastAPI webhook endpoint for Twilio WhatsApp messages
- LangGraph workflow for message processing
- Role-aware access for `student` and `parent`
- Intent support:
  - `ATTENDANCE`
  - `RESULT`
  - `SUPPORT`
  - `PDF_REQUEST`
- PostgreSQL-backed data and message logs

## Tech Stack

- Python
- FastAPI + Uvicorn
- SQLAlchemy + PostgreSQL
- Twilio SDK
- Google Gemini API (`google-generativeai`)
- LangGraph

## Project Structure

```text
app/
  main.py                # FastAPI app entrypoint
  api/webhook.py         # POST /webhook endpoint
  ai/agent.py            # LangGraph flow and execution
  ai/llm.py              # Intent + reply generation
  services/              # Auth, tools, WhatsApp sender
  database/              # DB connection, models, logging
requirements.txt
seed.sql                 # Database schema + sample data
```

## Prerequisites

- Python 3.10+
- PostgreSQL 14+
- A Twilio account with WhatsApp sandbox (or WhatsApp sender)
- (Optional) Google Gemini API key

## 1. Clone and Install

```bash
git clone https://github.com/Hrushikesh569/Campus_Cortex_AI.git
cd Campus_Cortex_AI
python -m venv .venv
```

### Activate virtual environment

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows (CMD):

```bat
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://postgres:Admin@localhost:5432/whatsapp_db
GEMINI_API_KEY=your_gemini_api_key
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

Notes:

- If `GEMINI_API_KEY` is missing, the app uses fallback intent/reply logic.
- If Twilio credentials are missing, replies are logged but not sent to WhatsApp.

## 3. Setup PostgreSQL

1. Create a database (example: `whatsapp_db`).
2. Run the seed script:

```bash
psql -U postgres -d whatsapp_db -f seed.sql
```

This script creates tables and inserts sample parent/student data.

## 4. Run the API

From the project root:

```bash
uvicorn app.main:app --reload
```

Server default URL:

- `http://127.0.0.1:8000`

Health check:

- `GET /` -> `{"status": "ok", "message": "Campus Cortex API is running."}`

## 5. Configure Twilio Webhook

Set your Twilio WhatsApp incoming webhook URL to:

```text
https://<your-public-url>/webhook
```

For local development, you can expose your local server with a tunnel tool (for example, ngrok) and use the public URL.

Example with ngrok:

```bash
ngrok http 8000
```

Then use:

```text
https://<ngrok-id>.ngrok.io/webhook
```

## 6. Test Quickly

You can simulate Twilio form data with cURL:

```bash
curl -X POST http://127.0.0.1:8000/webhook \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "From=whatsapp:+916300875092" \
  -d "Body=attendance today"
```

Sample phone numbers from `seed.sql`:

- `6300875092` (parent1)
- `9876543210` (parent2)
- `9000000001` (student aarav)
- `9000000002` (student diya)

## Common Issues

- `psycopg2` install errors:
  - Ensure PostgreSQL client/build tools are available, or use a compatible Python/Postgres setup.
- Database connection errors:
  - Recheck `DATABASE_URL`, DB name, user, password, and PostgreSQL service status.
- Twilio replies not arriving:
  - Verify webhook URL, SID/token, and WhatsApp sender number format (`whatsapp:+...`).

## License

Add a license file if you plan to open-source this project publicly.
