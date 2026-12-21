# Cube Solver

**Scramble a Rubik's Cube, show it to your camera, and follow along until it's solved.**

<p align="center">
  <img src="docs/solving.gif" width="420" alt="A scrambled 3D cube solving itself one move at a time, with the name of each move above it">
</p>

Scan a scrambled Rubik's Cube with your camera and get an animated,
step-by-step solution. Built with JavaScript, Three.js, Python and Flask.

| Enter or check the colors | Follow the solution |
|---|---|
| ![The unfolded cube with every sticker color](docs/screenshots/review.png) | ![The 3D cube with playback controls](docs/screenshots/solve.png) |

> **Did you know?** However badly a cube is scrambled, it can always be solved in 20 moves or fewer. The solver here doesn't always find the very shortest answer, but it gets close in a moment.

## How it works

```mermaid
flowchart LR
    A["Your cube"] -->|camera| B["Browser reads<br>54 sticker colors"]
    B --> C["You check<br>the colors"]
    C -->|54 letters| D["Python finds<br>the moves"]
    D -->|list of moves| E["3D cube shows<br>each step"]
```

Scanning and color-matching happen in the browser (a camera can only be
read by browser JavaScript). The actual solving algorithm runs in
**Python**, using the `kociemba` two-phase solver, behind a small Flask
API. The frontend sends the scanned cube state to `/api/solve` and gets
back the move list.

## Clever little things inside

- **It learns your cube's colors.** Orange under a warm lamp can look red. Instead of comparing with fixed colors, the app compares every sticker with the six centers of *your* cube, in your light.
- **It can spot a sideways scan.** If one face was scanned at the wrong angle, **Try auto-fix** turns each face until the cube is one that can really exist.
- **It knows an impossible cube.** Flip a single edge piece and no amount of turning will ever solve it. The app says so instead of guessing.
- **Your pictures stay with you.** Camera images never leave your device. Only the 54 colors are sent.
- **No camera? No problem.** You can tap in the colors by hand.

## What's in the folder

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

The tests scramble a virtual cube 25 different ways, ask the app to solve
each one, then play the moves back to check that the cube really ends up
solved.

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
