# Cube Solver

Scan a scrambled Rubik's Cube with your camera and get an animated,
step-by-step solution. Built with JavaScript, Three.js, Python and Flask.

| Enter or check the colors | Follow the solution |
|---|---|
| ![The unfolded cube with every sticker color](docs/screenshots/review.png) | ![The 3D cube with playback controls](docs/screenshots/solve.png) |

## How it works

Scanning and color-matching happen in the browser (a camera can only be
read by browser JavaScript). The actual solving algorithm runs in
**Python**, using the `kociemba` two-phase solver, behind a small Flask
API. The frontend sends the scanned cube state to `/api/solve` and gets
back the move list.

```
rubik-solver-app/
├── app.py             ← Flask app: serves the frontend + /api/solve
├── test_app.py        ← tests (random scrambles are solved and checked)
├── requirements.txt
├── Procfile            ← used by most Python hosts (gunicorn)
└── public/
    └── index.html      ← the frontend (camera scan, review, 3D animation)
```

## Run it locally

```
pip install -r requirements.txt
python3 app.py
```

Then open **http://localhost:5000**. (Camera access needs `localhost` or
real https — see the note at the bottom.)

## Run the tests

```
pip install pytest
pytest
```

## Deploying somewhere other than Netlify

Netlify only hosts static files — it can't run a Flask/Python backend.
These all can, and all have a free tier:

### Render.com (recommended — simplest for a small Flask app)

1. Push this folder to a GitHub repo
2. Go to https://render.com → **New +** → **Web Service** → connect the repo
3. Render auto-detects Python. Set:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
4. Deploy — you get a live `https://your-app.onrender.com` URL

(Free tier note: the service sleeps after inactivity and takes ~30s to
wake up on the next request — fine for personal use.)

### Railway.app

1. Push to GitHub
2. https://railway.app → **New Project** → **Deploy from GitHub repo**
3. Railway detects `Procfile`/`requirements.txt` automatically and deploys
4. It gives you a live `https://your-app.up.railway.app` URL

### Fly.io

1. Install the CLI: https://fly.io/docs/flyctl/install/
2. From this folder: `fly launch` (it detects Python/Flask, generates a
   `fly.toml`) then `fly deploy`

### PythonAnywhere

Good if you want something free and permanent (no sleep), but setup is a
bit more manual — upload the files, create a new **Web app** with a
**Flask** template pointing at `app.py`, and set the working directory
to this folder.

All four give you real HTTPS automatically, which is what actually fixes
camera access on a phone (browsers require https:// or localhost for
camera permission — that's unrelated to Python vs. static hosting).
