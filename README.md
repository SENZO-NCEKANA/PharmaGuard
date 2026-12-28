# PharmaGuard

PharmaGuard is a web app that checks whether a new medicine name is easy to confuse with an existing one. Names that look or sound alike can lead to someone being given the wrong medicine.

It is a personal project. It helps a person decide, and it does not replace a pharmacist's or a regulator's review.

## What it does

- **Name check:** compares a new name with the names you enter, and gives each pair a score out of 100.
- **Packaging check:** reads the text on two packaging photos, looks for required details such as dosage and storage, and compares the two labels.
- **Products:** keeps a list of products that you can search by meaning.
- **Monitoring:** compares every product on the list with every other one, when you ask or on a schedule, and saves a report.
- **Assistant:** answers questions about the app and about medicine labels.

### How a name is scored

| Part | Weight | Method |
|---|---|---|
| Sound | 35% | Soundex and Jaro-Winkler |
| Spelling | 35% | Levenshtein ratio |
| Meaning | 30% | A small language model (all-MiniLM-L6-v2) compares the names and descriptions |

A score of 75 or more is high risk, and 45 or more is medium. The code is in [`backend/app/nlp/similarity.py`](backend/app/nlp/similarity.py).

### How a check runs

1. The page (Next.js and TypeScript) sends the names to the API (FastAPI). The API starts a job and answers at once with a job number.
2. The job scores the names and saves the result in PostgreSQL.
3. The page asks for the result until it is ready.

If a Celery worker is running, the worker does the job. If not, the server does it in a background thread. So the app also works without Redis and without a worker.

## Run it on your computer

You need:

- **Python 3.12.** Python 3.13 and later don't work, because PyTorch 2.2.2 has no build for them.
- **Node.js 20 or later.**
- **PostgreSQL 15 or later.**
- **Redis**, only if you want a separate worker.
- **Tesseract**, only if you want to read real packaging photos.

These steps were tested on an Intel Mac. The tests on GitHub run on Linux. Windows has not been tried.

### 1. Get the code

```bash
git clone https://github.com/SENZO-NCEKANA/PharmaGuard.git
cd PharmaGuard
```

### 2. Make the database

```bash
psql postgres -c "CREATE USER pharma_user WITH PASSWORD 'pharma_password'"
psql postgres -c "CREATE DATABASE pharma_db OWNER pharma_user"
```

On Linux, start each line with `sudo -u postgres`. The server makes its own tables when it starts.

### 3. Start the server

```bash
cd backend
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app
```

The API is at http://localhost:8000, and its documentation is at http://localhost:8000/docs.

Two models download the first time they are needed: a language model (about 90 MB) on the first name check, and an image model (about 350 MB) on the first packaging check. Each of those first checks takes longer while it downloads.

### 4. Start the front end

In a second terminal, from the project folder:

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open http://localhost:3000. To try it, choose **Name Analysis** and compare Panadol with Panado. Each name needs a short description, such as "paracetamol 500 mg tablets".

### 5. Optional: a worker and scheduled jobs

Start Redis. The server and the worker look for it at `redis://localhost:6379/1`. If yours is elsewhere, change `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` in `backend/.env` before you start them. Then, in a third terminal, from the project folder:

```bash
cd backend
source venv/bin/activate
celery -A app.celery_app worker --pool=threads
```

The server looks for a worker once a minute, so your first jobs may still run in the server. Keep `--pool=threads` on a Mac, where Celery's default crashes.

For the scheduled jobs, such as the nightly scan, also run this in a fourth terminal, in the same folder and environment:

```bash
celery -A app.celery_app beat
```

## Demo mode

The example settings have `DEMO_MODE=true`, so you don't need an API key. Name scores, risk levels, search and scans are real. These are samples:

- the text "read" from packaging photos
- the comments on a comparison
- the category on the Risk Assessment page
- the assistant's answers

To read real photos, install Tesseract, set `DEMO_MODE=false` in `backend/.env` and restart the server, and the worker if you run one. To use Gemini for the rest, set `GEMINI_API_KEY` as well. Names, descriptions, label text and chat messages then go to Google. The AI analysis page in the dashboard always needs a key.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

```bash
cd frontend
npm test
```

The backend tests need PostgreSQL, and they undo every change they make. The worker test runs only when `TEST_REDIS_URL` names a Redis it may use; otherwise it is skipped. GitHub runs both sets on every pull request that changes the code, along with lint, format and type checks.

## Limits

- **No login.** Anyone who can reach the server can see and change its data. Run it on your own computer only.
- **Accuracy not measured.** The weights and risk limits have not been tested against real cases of confused names.
- **No official register.** Names are compared only with the names you enter or add to the product list.
- **The label check looks for key words.** The word "tablet", for example, counts as dosage instructions.
- **The photo score is not shown.** The server also works out how alike two packages look. The API returns this as `visual_similarity`, but the page doesn't show it yet.
- **Deleted products stay in search** until you choose **Rebuild Index** on the dashboard.

## Where things are

| Folder | What is in it |
|---|---|
| `frontend/src/app` | The pages |
| `frontend/src/lib/api.ts` | The front end's client for the API |
| `backend/app/api` | The API routes |
| `backend/app/nlp`, `backend/app/vision` | Comparing names and photos |
| `backend/app/tasks` | Background and scheduled jobs |
| `backend/app/models` | The database tables |
| `backend/app/agents`, `backend/app/rag` | The Gemini agents and the notes they can look up |
| `docs/planning` | Plans from before the build. Much of what they describe was never built |
