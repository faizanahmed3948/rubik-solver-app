#!/usr/bin/env python3
"""
Cube Solver — Flask backend.

Scanning and color-matching still happen in the browser (a camera can only
be read via browser JavaScript — Python running on a server has no access
to it). But the actual cube-solving algorithm runs here, in Python, using
the `kociemba` two-phase solver, via a small JSON API the frontend calls.

Endpoints:
    GET  /              -> the app (public/index.html)
    POST /api/solve     -> {"facelets": "<54-char URFDLB string>"}
                            returns {"solution": [...moves], "alreadySolved": bool}
                            or {"error": "..."} with a 400 status
"""
import os
import kociemba
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="public", static_url_path="")

FACE_ORDER = "URFDLB"
SOLVED_STRING = "".join(f * 9 for f in FACE_ORDER)
VALID_CHARS = set(FACE_ORDER)


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/solve", methods=["POST"])
def solve():
    data = request.get_json(silent=True) or {}
    facelets = data.get("facelets", "")

    if not isinstance(facelets, str) or len(facelets) != 54 or (set(facelets) - VALID_CHARS):
        return jsonify({"error": "That doesn't look like a valid cube scan (expected 54 URFDLB characters)."}), 400

    if any(facelets.count(c) != 9 for c in VALID_CHARS):
        return jsonify({"error": "Each color needs to appear exactly 9 times — check the scan."}), 400

    if facelets == SOLVED_STRING:
        return jsonify({"solution": [], "alreadySolved": True})

    try:
        solution = kociemba.solve(facelets)
    except Exception:
        return jsonify({
            "error": "That scan isn't a state a real cube can reach — most likely a face is rotated. "
                     "Try auto-fix, or rescan the face that looks off."
        }), 400

    moves = solution.strip().split()
    return jsonify({"solution": moves, "alreadySolved": False})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
