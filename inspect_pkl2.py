import pickle, json

with open(r'c:\Users\gksai\Downloads\faculty_swot_results (1).pkl', 'rb') as f:
    data = pickle.load(f)

# Get a full item with all SWOT
for item in data:
    if item.get('strengths') and item.get('weaknesses'):
        print(json.dumps(item, indent=2, default=str))
        break

print("\n\n=== LOOKING FOR ITEM WITH ALL 4 SWOT ===")
for item in data:
    s = len(item.get('strengths', []))
    w = len(item.get('weaknesses', []))
    o = len(item.get('opportunities', []))
    t = len(item.get('threats', []))
    if s > 0 and w > 0 and o > 0 and t > 0:
        print(json.dumps(item, indent=2, default=str))
        break
