import pickle, json

with open(r'c:\Users\gksai\Downloads\faculty_swot_results (1).pkl', 'rb') as f:
    data = pickle.load(f)

print("TYPE:", type(data))

if isinstance(data, dict):
    keys = list(data.keys())
    print("NUM KEYS:", len(keys))
    print("KEYS SAMPLE:", keys[:10])
    for k in keys[:3]:
        v = data[k]
        print("\n--- KEY:", repr(k))
        print("  VAL TYPE:", type(v))
        if isinstance(v, dict):
            print("  VAL KEYS:", list(v.keys()))
            for sk, sv in list(v.items())[:5]:
                print(f"    {repr(sk)}: {str(sv)[:200]}")
        else:
            print("  VAL:", str(v)[:400])
elif isinstance(data, list):
    print("LENGTH:", len(data))
    for i, item in enumerate(data[:2]):
        print(f"\n--- ITEM {i}: type={type(item)}")
        if isinstance(item, dict):
            print("  KEYS:", list(item.keys()))
            for k,v in list(item.items())[:5]:
                print(f"    {repr(k)}: {str(v)[:200]}")
        else:
            print("  VAL:", str(item)[:400])
else:
    print("DATA:", str(data)[:1000])
