import requests

URL = "https://wkbiexljraafokucttcn.supabase.co"
KEY = "sb_publishable_rvGCT-w0qD_Lctkez_0LqA_qadTQuTu"

headers = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}"
}

# In newer Supabase with publishable keys, endpoints are queried as /rest/v1/tablename?select=*
for table in ["faculty_swot", "faculty", "swot", "users", "profiles", "mentorships"]:
    r = requests.get(f"{URL}/rest/v1/{table}?select=*", headers=headers)
    print(f"Table {table}: status={r.status_code}, resp={r.text[:200]}")
