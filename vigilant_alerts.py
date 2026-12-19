import json
from datetime import datetime

# Membaca data terbaru yang baru ditarik oleh update_500.py
with open("vigilant_feed.json", "r") as f:
    data_terbaru = json.load(f)

alerts = []
hari_ini = datetime.now().strftime("%Y-%m-%d")

for p in data_terbaru:
    # Deteksi sinyal kritis: Laporan Kejadian Material (8-K) atau Transaksi Orang Dalam (Form 4)
    if p["laporan_terbaru"] in ["8-K", "4", "10-K", "10-Q"]:
        tingkat_urgensi = "CRITICAL ALERT" if p["laporan_terbaru"] in ["8-K", "10-K"] else "HIGH SIGNAL"
        alerts.append({
            "alert_id": f"{p['ticker']}-{p['tanggal_lapor']}-{p['laporan_terbaru']}",
            "ticker": p["ticker"],
            "nama_perusahaan": p["nama_perusahaan"],
            "sektor": p["sektor_industri"],
            "urgensi": tingkat_urgensi,
            "jenis_sinyal": f"Rilis Dokumen Resmi Form {p['laporan_terbaru']}",
            "tanggal_kejadian": p["tanggal_lapor"],
            "kompetitor_terdampak": p["kompetitor_sejenis"][:5],
            "aksi_rekomendasi": "Tinjau dampak harga & posisi SKU pada sektor terkait",
            "bukti_sec": p["link_resmi_sec"],
            "waktu_deteksi": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

output_alerts = {
    "sistem": "VigilantAI Early-Warning Radar",
    "total_alert_aktif": len(alerts),
    "waktu_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "daftar_peringatan": alerts[:50]
}

with open("vigilant_alerts.json", "w") as f_out:
    json.dump(output_alerts, f_out, indent=2)

print(f"SELESAI! {len(alerts[:50])} sinyal peringatan dini tersimpan di 'vigilant_alerts.json'.")
