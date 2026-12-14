# BE106 Flask API

A beginner-friendly REST API built with Flask and SQLite.

## Setup

```bash
cd BE106
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The API runs at `http://127.0.0.1:5000`.

## Deploy on Render

1. Sign in to Render and connect your GitHub account.
2. Open the [BE106 Render Blueprint](https://dashboard.render.com/blueprints/new?repo=https://github.com/Badman614/BE106).
3. Follow the prompts to create the web service. Render will build it with `render.yaml`.
4. When deployment finishes, Render will show the public service URL.

The free service uses a temporary filesystem, so SQLite data can be lost when
Render restarts or redeploys the app. Use a persistent database for production.

## Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Check API status |
| GET | `/api/tasks` | List all tasks |
| POST | `/api/tasks` | Create a task |
| GET | `/api/tasks/<id>` | Get a task |
| PUT | `/api/tasks/<id>` | Update a task |
| DELETE | `/api/tasks/<id>` | Delete a task |

Example:

```bash
curl -X POST http://127.0.0.1:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Flask","completed":false}'
```

## Tests

```bash
python -m unittest discover -s tests -v
```
