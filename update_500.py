import requests
import json
import csv
import time
from datetime import datetime

headers = {
    "User-Agent": "VigilantAI_System admin@vigilantai.com"
}

with open("sec_companies.json", "r") as f:
    semua_data = json.load(f)

# Otomatis mengambil 500 korporasi terbesar teratas (indeks 0 sampai 499)
daftar_pantau = []
for i in range(500):
    p = semua_data[str(i)]
    p["cik_10_digit"] = str(p["cik_str"]).zfill(10)
    daftar_pantau.append(p)

sub = "data."
dom = "sec.gov"
domain_api = "https://" + sub + dom

database_website = []
kelompok_kompetitor = {}

for idx, p in enumerate(daftar_pantau, 1):
    cik = p["cik_10_digit"]
    url_detail = f"{domain_api}/submissions/CIK{cik}.json"
    
    try:
        response = requests.get(url_detail, headers=headers, timeout=10)
        if response.status_code == 200:
            detail = response.json()
            sic_code = detail.get("sic", "0000")
            sektor = detail.get("sicDescription", "Umum")
            kota = detail.get("addresses", {}).get("business", {}).get("city", "-")
            negara_bagian = detail.get("addresses", {}).get("business", {}).get("stateOrCountry", "-")
            
            recent = detail["filings"]["recent"]
            form_terbaru = recent["form"][0]
            tanggal_lapor = recent["filingDate"][0]
            no_akses = recent["accessionNumber"][0].replace("-", "")
            dokumen_utama = recent["primaryDocument"][0]
            
            cik_angka = str(int(cik))
            arsip_path = "/Archives/edgar/data/"
            link_dokumen = f"https://www.{dom}{arsip_path}{cik_angka}/{no_akses}/{dokumen_utama}"
            
            if sic_code not in kelompok_kompetitor:
                kelompok_kompetitor[sic_code] = []
            kelompok_kompetitor[sic_code].append(p["ticker"])
            
            database_website.append({
                "ticker": p["ticker"],
                "nama_perusahaan": p["title"],
                "cik": cik,
                "sic_code": sic_code,
                "sektor_industri": sektor,
                "lokasi": f"{kota}, {negara_bagian}",
                "laporan_terbaru": form_terbaru,
                "tanggal_lapor": tanggal_lapor,
                "link_resmi_sec": link_dokumen,
                "waktu_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            print(f"[{idx}/500] OK: {p['ticker']}")
    except Exception:
        print(f"[{idx}/500] Lewati {p['ticker']}")
        
    time.sleep(0.2)

for item in database_website:
    kode = item["sic_code"]
    kompetitor = [t for t in kelompok_kompetitor.get(kode, []) if t != item["ticker"]]
    item["kompetitor_sejenis"] = kompetitor if kompetitor else ["Belum ada di daftar"]

with open("vigilant_feed.json", "w") as f_json:
    json.dump(database_website, f_json, indent=2)

if database_website:
    with open("vigilant_feed.csv", "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=database_website[0].keys())
        writer.writeheader()
        writer.writerows(database_website)

print("SELESAI! 500 korporasi berhasil diperbarui.")
