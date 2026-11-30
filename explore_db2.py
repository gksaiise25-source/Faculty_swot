"""
Deep explore: use Supabase REST introspection + try to discover any existing tables,
then push pickle data into Supabase if needed.
"""
import requests, json, pickle

URL = "https://wkbiexljraafokucttcn.supabase.co"
KEY = "sb_publishable_rvGCT-w0qD_Lctkez_0LqA_qadTQuTu"
HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
}

# 1. Try PostgREST introspection
print("=== REST root ===")
r = requests.get(f"{URL}/rest/v1/", headers=HEADERS)
print("Status:", r.status_code)
try:
    data = r.json()
    if isinstance(data, dict):
        print("Paths:", list(data.get("paths", {}).keys())[:30])
    else:
        print("Response:", str(data)[:500])
except:
    print("Raw:", r.text[:500])

# 2. OpenAPI schema to list all tables
print("\n=== OpenAPI spec ===")
r2 = requests.get(f"{URL}/rest/v1/", headers={**HEADERS, "Accept": "application/openapi+json"})
print("Status:", r2.status_code)
try:
    spec = r2.json()
    paths = list(spec.get("paths", {}).keys())
    print("Available paths:", paths[:30])
    defs = list(spec.get("definitions", spec.get("components", {}).get("schemas", {})).keys())
    print("Definitions:", defs[:30])
except Exception as e:
    print("Error:", e)
    print("Raw:", r2.text[:300])
