import requests
import json
import time
from datetime import datetime

# Endpoint resmi GLEIF API dipisah agar tidak terpotong saat disalin
sub = "api."
dom = "gleif.org"
url_api = "https://" + sub + dom + "/api/v1/lei-records"

target_global = [
    "TOYOTA MOTOR CORPORATION",
    "SAMSUNG ELECTRONICS",
    "SHELL PLC",
    "NESTLE S.A.",
    "SIEMENS AKTIENGESELLSCHAFT",
    "ALIBABA GROUP HOLDING",
    "UNILEVER PLC",
    "SONY GROUP CORPORATION",
    "ASML HOLDING",
    "NOVO NORDISK"
]

database_global = []
print("Menarik data legalitas korporasi global real-time dari GLEIF...\n")

for nama in target_global:
    params = {
        "filter[entity.legalName]": nama,
        "page[size]": 1
    }
    try:
        res = requests.get(url_api, params=params, timeout=10)
        if res.status_code == 200:
            hasil = res.json().get("data", [])
            if hasil:
                item = hasil[0]
                attr = item["attributes"]
                entity = attr["entity"]
                alamat = entity["headquartersAddress"]
                
                database_global.append({
                    "lei_code": attr["lei"],
                    "nama_legal": entity["legalName"]["name"],
                    "status_hukum": entity["status"],
                    "negara": alamat.get("country", "-"),
                    "kota": alamat.get("city", "-"),
                    "kategori_entitas": entity.get("category", "GENERAL"),
                    "update_terakhir_gleif": attr["registration"]["lastUpdateDate"],
                    "waktu_tarik_sistem": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                print(f"[OK] {entity['legalName']['name']} ({alamat.get('country')})")
    except Exception as e:
        print(f"[Lewati] {nama}: {e}")
        
    time.sleep(1.1)

with open("vigilant_global.json", "w") as f:
    json.dump(database_global, f, indent=2)

print(f"\nSELESAI! {len(database_global)} korporasi global tersimpan di 'vigilant_global.json'.")
