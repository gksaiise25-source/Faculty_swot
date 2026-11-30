import requests

URL = "https://wkbiexljraafokucttcn.supabase.co"
KEY = "sb_publishable_rvGCT-w0qD_Lctkez_0LqA_qadTQuTu"

r = requests.get(f"{URL}/rest/v1/", headers={"apikey": KEY, "Authorization": f"Bearer {KEY}"})
print("Direct:", r.status_code, r.text)

r2 = requests.get(f"{URL}/auth/v1/health", headers={"apikey": KEY})
print("Auth health:", r2.status_code, r2.text)
