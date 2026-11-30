"""Discover all tables and their columns in the Supabase project."""
from supabase import create_client

URL = "https://wkbiexljraafokucttcn.supabase.co"
KEY = "sb_publishable_rvGCT-w0qD_Lctkez_0LqA_qadTQuTu"

sb = create_client(URL, KEY)

# Try common faculty-related table names
tables_to_try = [
    "faculty", "faculties", "faculty_swot", "swot", "swot_analysis",
    "faculty_analysis", "profiles", "users", "faculty_data",
    "faculty_profile", "mentorships", "student_feedback", "courses"
]

found = []
for t in tables_to_try:
    try:
        r = sb.table(t).select("*").limit(1).execute()
        print(f"[FOUND] {t}: {r.data}")
        found.append(t)
    except Exception as e:
        print(f"[MISS]  {t}: {str(e)[:60]}")

print("\n=== FOUND TABLES:", found)
