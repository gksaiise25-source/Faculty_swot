"""
Faculty SWOT Analysis - Flask Backend API
Loads the pickle data and serves it via REST endpoints.
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import pickle
import os

app = Flask(__name__)
CORS(app)

# ── Load data ──────────────────────────────────────────────────────────────────
PKL_PATH = r"c:\Users\gksai\Downloads\faculty_swot_results (1).pkl"

with open(PKL_PATH, "rb") as f:
    SWOT_DATA = pickle.load(f)          # list of dicts
print(f"[OK] Loaded {len(SWOT_DATA)} faculty SWOT records.")

# Build a lookup dict:  faculty_id → record
SWOT_DICT = {rec["faculty_id"]: rec for rec in SWOT_DATA}


# ── Helper ─────────────────────────────────────────────────────────────────────
def _serialize(obj):
    """Make non-JSON-serialisable objects safe."""
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return str(obj)


def _safe(obj):
    import json
    return json.loads(json.dumps(obj, default=_serialize))


# ── Routes ──────────────────────────────────────────────────────────────────────

@app.route("/api/faculties", methods=["GET"])
def list_faculties():
    """Return list of all faculty IDs."""
    ids = [rec["faculty_id"] for rec in SWOT_DATA]
    return jsonify({"total": len(ids), "faculty_ids": ids})


@app.route("/api/stats", methods=["GET"])
def stats():
    """Return summary statistics across all records."""
    total = len(SWOT_DATA)
    with_strengths    = sum(1 for r in SWOT_DATA if r.get("strengths"))
    with_weaknesses   = sum(1 for r in SWOT_DATA if r.get("weaknesses"))
    with_opportunities= sum(1 for r in SWOT_DATA if r.get("opportunities"))
    with_threats      = sum(1 for r in SWOT_DATA if r.get("threats"))
    all_four          = sum(1 for r in SWOT_DATA
                            if r.get("strengths") and r.get("weaknesses")
                            and r.get("opportunities") and r.get("threats"))
    return jsonify({
        "total_faculties"      : total,
        "with_strengths"       : with_strengths,
        "with_weaknesses"      : with_weaknesses,
        "with_opportunities"   : with_opportunities,
        "with_threats"         : with_threats,
        "complete_swot"        : all_four,
    })


@app.route("/api/swot/<faculty_id>", methods=["GET"])
def get_swot(faculty_id):
    """Return full SWOT record for a specific faculty."""
    rec = SWOT_DICT.get(faculty_id)
    if not rec:
        return jsonify({"error": f"Faculty '{faculty_id}' not found"}), 404
    return jsonify(_safe(rec))


@app.route("/api/search", methods=["GET"])
def search():
    """
    Search faculty by ID prefix or return a page of results.
    Query params: q (prefix), page (1-based), page_size (default 20)
    """
    q         = request.args.get("q", "").strip().lower()
    page      = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 20))

    if q:
        results = [r for r in SWOT_DATA if q in r["faculty_id"].lower()]
    else:
        results = SWOT_DATA

    total   = len(results)
    start   = (page - 1) * page_size
    end     = start + page_size
    page_data = results[start:end]

    return jsonify({
        "total"    : total,
        "page"     : page,
        "page_size": page_size,
        "results"  : _safe([{
            "faculty_id"   : r["faculty_id"],
            "generated_at" : _serialize(r.get("generated_at", "")),
            "strengths"    : len(r.get("strengths", [])),
            "weaknesses"   : len(r.get("weaknesses", [])),
            "opportunities": len(r.get("opportunities", [])),
            "threats"      : len(r.get("threats", [])),
            "has_warnings" : bool(r.get("data_quality_warnings")),
        } for r in page_data])
    })


@app.route("/api/all", methods=["GET"])
def get_all():
    """Return all SWOT records (paginated)."""
    page      = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 50))
    start     = (page - 1) * page_size
    return jsonify(_safe({
        "total": len(SWOT_DATA),
        "page" : page,
        "data" : SWOT_DATA[start: start + page_size]
    }))


if __name__ == "__main__":
    print("Starting Faculty SWOT API on http://localhost:5000")
    app.run(debug=True, port=5000)
