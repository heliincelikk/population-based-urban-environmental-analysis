import rasterio
from rasterio.mask import mask
import json
import numpy as np

# =========================================================
# 1. OBA SINIRINI YÜKLE
# =========================================================
with open("oba_pilot_sinir.geojson", "r", encoding="utf-8") as f:
    sinir = json.load(f)

if sinir["type"] == "FeatureCollection":
    geometri = [sinir["features"][0]["geometry"]]
elif sinir["type"] == "Feature":
    geometri = [sinir["geometry"]]
else:
    geometri = [sinir]

# =========================================================
# 2. WORLDPOP RASTERINI KES
# =========================================================
with rasterio.open("trnufus.tif") as src:
    kesilmis, transform = mask(src, geometri, crop=True, nodata=0)
    meta = src.meta.copy()

# İlk bandı al
nufus = kesilmis[0].astype("float32")

# Negatif varsa sıfırla
nufus[nufus < 0] = 0

# =========================================================
# 3. TOPLAMI HESAPLA VE TÜİK'E ÖLÇEKLE
# =========================================================
worldpop_toplam = float(nufus.sum())

tuik_resmi = 32496  # OBA 2025 nüfusu

if worldpop_toplam == 0:
    raise ValueError("WorldPop toplamı 0 çıktı. Sınır veya raster kontrol edilmeli.")

olcek_katsayisi = tuik_resmi / worldpop_toplam
olceklenmis_nufus = nufus * olcek_katsayisi

# =========================================================
# 4. İSTATİSTİKLER
# =========================================================
dolu_hucreler = olceklenmis_nufus[olceklenmis_nufus > 0]

print("\n=========================")
print("OBA NÜFUS SONUÇLARI")
print("=========================")
print(f"WorldPop ham toplam: {worldpop_toplam:.2f}")
print(f"TÜİK resmi toplam: {tuik_resmi}")
print(f"Ölçek katsayısı: {olcek_katsayisi:.4f}")
print(f"Ölçeklenmiş toplam: {olceklenmis_nufus.sum():.1f}")

print(f"\nDolu grid hücresi: {len(dolu_hucreler)}")
print(f"Ortalama kişi / dolu hücre: {np.mean(dolu_hucreler):.2f}")
print(f"Medyan kişi / dolu hücre: {np.median(dolu_hucreler):.2f}")
print(f"En yoğun hücre: {np.max(dolu_hucreler):.2f}")
print(f"%75 yüzdelik: {np.percentile(dolu_hucreler, 75):.2f}")
print(f"%90 yüzdelik: {np.percentile(dolu_hucreler, 90):.2f}")

# =========================================================
# 5. ÖLÇEKLENMİŞ RASTERİ KAYDET
# =========================================================
meta.update({
    "height": olceklenmis_nufus.shape[0],
    "width": olceklenmis_nufus.shape[1],
    "transform": transform,
    "count": 1,
    "dtype": "float32",
    "nodata": 0
})

with rasterio.open("oba_nufus_grid_olceklenmis.tif", "w", **meta) as dst:
    dst.write(olceklenmis_nufus, 1)

print("\nRaster kaydedildi: oba_nufus_grid_olceklenmis.tif")