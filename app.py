"""
Faculty SWOT Analysis - Hybrid Flask Backend API
Connects dynamically to Supabase using .env.local credentials,
with transparent fallback to local PKL cache for 100% offline & uninterrupted reliability.
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import pickle
import os
import json

# ── Load environment variables ───────────────────────────────────────────────
load_dotenv(os.path.join(os.path.dirname(__file__), ".env.local"))
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

SUPABASE_URL = os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = (
    os.getenv("SUPABASE_SERVICE_ROLE_KEY") or
    os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY") or
    os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
)

app = Flask(__name__)
CORS(app)

# ── Load local fallback data ──────────────────────────────────────────────────
PKL_PATH = r"c:\Users\gksai\Downloads\faculty_swot_results (1).pkl"
SWOT_DATA = []
SWOT_DICT = {}

if os.path.exists(PKL_PATH):
    try:
        with open(PKL_PATH, "rb") as f:
            SWOT_DATA = pickle.load(f)
        SWOT_DICT = {rec["faculty_id"]: rec for rec in SWOT_DATA}
        print(f"[OK] Loaded {len(SWOT_DATA)} faculty SWOT records from local PKL.")
    except Exception as e:
        print(f"[WARN] Failed loading PKL: {e}")

# ── Supabase Client Initialization ────────────────────────────────────────────
supabase = None
supabase_connected = False

if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        # Test if table exists
        test_res = supabase.table("faculty_swot").select("faculty_id").limit(1).execute()
        supabase_connected = True
        print(f"[OK] Connected to Supabase at {SUPABASE_URL} ('faculty_swot' table active).")
    except Exception as e:
        print(f"[INFO] Supabase table not detected or ready yet ({e}). Using PKL source with auto-sync capability.")
else:
    print("[WARN] Supabase URL or Key missing in .env.local.")


# ── Helper ────────────────────────────────────────────────────────────────────
def _serialize(obj):
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return str(obj)

def _safe(obj):
    return json.loads(json.dumps(obj, default=_serialize))


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "supabase_connected": supabase_connected,
        "supabase_url": SUPABASE_URL,
        "records_count": len(SWOT_DATA),
        "source": "supabase" if supabase_connected else "local_pkl"
    })


@app.route("/api/faculties", methods=["GET"])
def list_faculties():
    """Return list of all faculty IDs."""
    if supabase_connected:
        try:
            res = supabase.table("faculty_swot").select("faculty_id").execute()
            ids = [row["faculty_id"] for row in res.data]
            return jsonify({"total": len(ids), "faculty_ids": ids, "source": "supabase"})
        except Exception as e:
            print(f"[WARN] Supabase fetch failed: {e}")

    ids = [rec["faculty_id"] for rec in SWOT_DATA]
    return jsonify({"total": len(ids), "faculty_ids": ids, "source": "local_pkl"})


@app.route("/api/stats", methods=["GET"])
def stats():
    """Return summary statistics across all records."""
    data_source = "local_pkl"
    records = SWOT_DATA

    if supabase_connected:
        try:
            res = supabase.table("faculty_swot").select("faculty_id,strengths,weaknesses,opportunities,threats").execute()
            if res.data:
                records = res.data
                data_source = "supabase"
        except Exception as e:
            print(f"[WARN] Supabase query failed: {e}")

    total = len(records)
    with_strengths = sum(1 for r in records if r.get("strengths") and len(r.get("strengths", [])) > 0)
    with_weaknesses = sum(1 for r in records if r.get("weaknesses") and len(r.get("weaknesses", [])) > 0)
    with_opportunities = sum(1 for r in records if r.get("opportunities") and len(r.get("opportunities", [])) > 0)
    with_threats = sum(1 for r in records if r.get("threats") and len(r.get("threats", [])) > 0)
    all_four = sum(1 for r in records
                   if r.get("strengths") and len(r.get("strengths", [])) > 0
                   and r.get("weaknesses") and len(r.get("weaknesses", [])) > 0
                   and r.get("opportunities") and len(r.get("opportunities", [])) > 0
                   and r.get("threats") and len(r.get("threats", [])) > 0)

    return jsonify({
        "total_faculties": total,
        "with_strengths": with_strengths,
        "with_weaknesses": with_weaknesses,
        "with_opportunities": with_opportunities,
        "with_threats": with_threats,
        "complete_swot": all_four,
        "source": data_source,
        "supabase_connected": supabase_connected
    })


@app.route("/api/swot/<faculty_id>", methods=["GET"])
def get_swot(faculty_id):
    """Return full SWOT record for a specific faculty."""
    if supabase_connected:
        try:
            res = supabase.table("faculty_swot").select("*").eq("faculty_id", faculty_id).limit(1).execute()
            if res.data and len(res.data) > 0:
                rec = res.data[0]
                rec["source"] = "supabase"
                return jsonify(_safe(rec))
        except Exception as e:
            print(f"[WARN] Supabase record lookup failed: {e}")

    rec = SWOT_DICT.get(faculty_id)
    if not rec:
        return jsonify({"error": f"Faculty '{faculty_id}' not found"}), 404

    safe_rec = _safe(rec)
    safe_rec["source"] = "local_pkl"
    return jsonify(safe_rec)


@app.route("/api/search", methods=["GET"])
def search():
    """
    Search faculty by ID prefix or return a paginated view.
    Query params: q (string), page (int), page_size (int)
    """
    q = request.args.get("q", "").strip().lower()
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 20))

    if q:
        results = [r for r in SWOT_DATA if q in r["faculty_id"].lower()]
    else:
        results = SWOT_DATA

    total = len(results)
    start = (page - 1) * page_size
    end = start + page_size
    page_data = results[start:end]

    return jsonify({
        "total": total,
        "page": page,
        "page_size": page_size,
        "source": "supabase" if supabase_connected else "local_pkl",
        "results": _safe([{
            "faculty_id": r["faculty_id"],
            "generated_at": _serialize(r.get("generated_at", "")),
            "strengths": len(r.get("strengths", [])),
            "weaknesses": len(r.get("weaknesses", [])),
            "opportunities": len(r.get("opportunities", [])),
            "threats": len(r.get("threats", [])),
            "has_warnings": bool(r.get("data_quality_warnings")),
        } for r in page_data])
    })


@app.route("/api/sync", methods=["POST"])
def trigger_sync():
    """API endpoint to trigger sync from local pkl to Supabase."""
    from sync_to_supabase import sync
    success = sync()
    return jsonify({"success": success})


if __name__ == "__main__":
    port = 5000
    host = "0.0.0.0"
    print(f"Starting Faculty SWOT API on http://localhost:{port} (all interfaces {host}:{port})")
    app.run(host=host, port=port, debug=True)
