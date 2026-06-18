"""
server.py — TripCraft Prompt Engineering Lab
Run: python server.py
Then open: http://localhost:5000
"""
import importlib
import importlib.util
import sys
import os
import json
import time
import threading
from pathlib import Path
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static")
CORS(app)

EXERCISES_DIR = Path(__file__).parent / "exercises"

# ── LLM setup ────────────────────────────────────────────────────────────────
import sys
sys.path.insert(0, str(Path(__file__).parent))
from llm_config import get_llm
llm = get_llm()

# ── Cache: stores last result per exercise ────────────────────────────────────
results_cache = {}
running_jobs = set()

def load_exercise_module(ex_file: Path):
    """Dynamically load an exercise module from file path."""
    spec = importlib.util.spec_from_file_location(ex_file.stem, ex_file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def run_exercise(ex_id: int):
    """Run a single exercise and cache the result."""
    ex_files = sorted(EXERCISES_DIR.glob("ex*.py"))
    target = None
    for f in ex_files:
        mod = load_exercise_module(f)
        if hasattr(mod, "EXERCISE_META") and mod.EXERCISE_META["id"] == ex_id:
            target = (f, mod)
            break

    if not target:
        return {"error": f"Exercise {ex_id} not found"}

    f, mod = target
    running_jobs.add(ex_id)
    results_cache[ex_id] = {"status": "running", "meta": mod.EXERCISE_META}

    try:
        # Reload module fresh (picks up any edits)
        mod = load_exercise_module(f)
        result = mod.run(llm)

        # Run exercise-specific evaluator if defined — once for yours, once for broken
        if hasattr(mod, "evaluate"):
            try:
                result["eval"] = mod.evaluate(llm, result)
            except Exception as eval_err:
                result["eval"] = {"error": str(eval_err), "type": "error"}

            try:
                # Evaluate the broken prompt by swapping it into the "yours" slot
                broken_as_yours = {**result, "yours": result["broken"]}
                result["eval_broken"] = mod.evaluate(llm, broken_as_yours)
            except Exception as eval_err:
                result["eval_broken"] = {"error": str(eval_err), "type": "error"}

        results_cache[ex_id] = {
            "status": "done",
            "meta": mod.EXERCISE_META,
            "result": result,
            "timestamp": time.time(),
        }
    except Exception as e:
        results_cache[ex_id] = {
            "status": "error",
            "meta": mod.EXERCISE_META if hasattr(mod, "EXERCISE_META") else {},
            "error": str(e),
        }
    finally:
        running_jobs.discard(ex_id)

    return results_cache[ex_id]

def get_all_meta():
    """Get metadata for all exercises without running them."""
    meta_list = []
    for f in sorted(EXERCISES_DIR.glob("ex*.py")):
        try:
            mod = load_exercise_module(f)
            if hasattr(mod, "EXERCISE_META"):
                meta_list.append(mod.EXERCISE_META)
        except Exception:
            pass
    return meta_list

# ── File watcher: auto-invalidate cache on save ───────────────────────────────
class ExerciseChangeHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith(".py") and "exercises" in event.src_path:
            fname = Path(event.src_path).stem
            # Find which exercise id this file belongs to
            try:
                mod = load_exercise_module(Path(event.src_path))
                if hasattr(mod, "EXERCISE_META"):
                    ex_id = mod.EXERCISE_META["id"]
                    if ex_id in results_cache:
                        results_cache[ex_id]["status"] = "stale"
                        print(f"[watcher] Exercise {ex_id} marked stale — saved {fname}.py")
            except Exception:
                pass

observer = Observer()
observer.schedule(ExerciseChangeHandler(), str(EXERCISES_DIR), recursive=False)
observer.start()

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/exercises")
def list_exercises():
    """Return metadata + cached status for all exercises."""
    all_meta = get_all_meta()
    response = []
    for meta in all_meta:
        ex_id = meta["id"]
        cached = results_cache.get(ex_id, {})
        response.append({
            "meta": meta,
            "status": cached.get("status", "idle"),
            "has_result": cached.get("status") == "done",
        })
    return jsonify(response)

@app.route("/api/run/<int:ex_id>", methods=["POST"])
def run_single(ex_id):
    """Run one exercise and return results."""
    if ex_id in running_jobs:
        return jsonify({"status": "running"}), 202

    # Run in background thread, return immediately
    def _run():
        run_exercise(ex_id)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return jsonify({"status": "started"}), 202

@app.route("/api/result/<int:ex_id>")
def get_result(ex_id):
    """Poll for result of a running exercise."""
    cached = results_cache.get(ex_id)
    if not cached:
        return jsonify({"status": "idle"})
    return jsonify(cached)

@app.route("/api/run-all", methods=["POST"])
def run_all():
    """Queue all exercises."""
    all_meta = get_all_meta()
    def _run_all():
        for meta in all_meta:
            run_exercise(meta["id"])
    t = threading.Thread(target=_run_all, daemon=True)
    t.start()
    return jsonify({"status": "started", "count": len(all_meta)}), 202

if __name__ == "__main__":
    print("\n🌍  TripCraft Prompt Engineering Lab")
    print("━" * 40)
    print("   Open → http://localhost:5000")
    print("   Edit prompts in exercises/*.py")
    print("   Hit Run in the UI to see results\n")
    app.run(debug=False, port=5000, threaded=True)
