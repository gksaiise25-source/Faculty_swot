"""
Script to upload the 362 SWOT records from the PKL into Supabase table 'faculty_swot'.
"""
import os, pickle, json
from dotenv import load_dotenv
from supabase import create_client

load_dotenv(".env.local")
load_dotenv(".env")

SUPABASE_URL = os.getenv("NEXT_PUBLIC_SUPABASE_URL", "https://wkbiexljraafokucttcn.supabase.co")
SUPABASE_KEY = (
    os.getenv("SUPABASE_SERVICE_ROLE_KEY") or
    os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY") or
    os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
)

PKL_PATH = r"c:\Users\gksai\Downloads\faculty_swot_results (1).pkl"

def sync():
    if not os.path.exists(PKL_PATH):
        print(f"[ERROR] PKL file not found at {PKL_PATH}")
        return

    with open(PKL_PATH, "rb") as f:
        data = pickle.load(f)
    print(f"Loaded {len(data)} records from PKL.")

    sb = create_client(SUPABASE_URL, SUPABASE_KEY)

    # Test if table exists
    try:
        sb.table("faculty_swot").select("faculty_id").limit(1).execute()
    except Exception as e:
        print("[NOTICE] 'faculty_swot' table does not exist in Supabase yet!")
        print("Please run 'schema.sql' in your Supabase SQL editor:")
        print("https://supabase.com/dashboard/project/wkbiexljraafokucttcn/sql\n")
        print(f"Details: {e}")
        return False

    records_to_upsert = []
    for r in data:
        row = {
            "faculty_id": r.get("faculty_id"),
            "contract_version": r.get("contract_version"),
            "generated_at": str(r.get("generated_at")),
            "strengths": r.get("strengths", []),
            "weaknesses": r.get("weaknesses", []),
            "opportunities": r.get("opportunities", []),
            "threats": r.get("threats", []),
            "evidence": r.get("evidence", []),
            "data_quality_warnings": r.get("data_quality_warnings", []),
            "analysis_note": r.get("analysis_note", "")
        }
        records_to_upsert.append(row)

    print(f"Upserting {len(records_to_upsert)} records in batches...")
    batch_size = 50
    for i in range(0, len(records_to_upsert), batch_size):
        batch = records_to_upsert[i:i + batch_size]
        res = sb.table("faculty_swot").upsert(batch, on_conflict="faculty_id").execute()
        print(f"  Synced records {i+1} to {min(i+batch_size, len(records_to_upsert))}")

    print("✅ All records successfully synchronized with Supabase database!")
    return True

if __name__ == "__main__":
    sync()
