import rasterio
from rasterio.mask import mask
import json
import numpy as np
import matplotlib.pyplot as plt

# =========================
# DOSYALAR
# =========================

raster_file = "trnufus.tif"
sinir_file = "mahmutlar_pilot_sinir.geojson"

tuik_nufus = 51222

# =========================
# SINIRI OKU
# =========================

with open(sinir_file, "r", encoding="utf-8") as f:
    sinir = json.load(f)

if sinir["type"] == "FeatureCollection":
    geometriler = [
        feature["geometry"]
        for feature in sinir["features"]
    ]
elif sinir["type"] == "Feature":
    geometriler = [sinir["geometry"]]
else:
    geometriler = [sinir]

# =========================
# WORLDPOP'U KES
# =========================

with rasterio.open(raster_file) as src:

    kesilmis, transform = mask(
        src,
        geometriler,
        crop=True,
        nodata=0
    )

    profil = src.profile.copy()

grid = kesilmis[0].astype(float)

# Geçersiz değerleri temizle
grid[~np.isfinite(grid)] = 0
grid[grid < 0] = 0

# =========================
# TÜİK'E ÖLÇEKLE
# =========================

worldpop_toplam = grid.sum()

if worldpop_toplam <= 0:
    raise ValueError("Pilot alan içinde nüfus bulunamadı.")

olcek = tuik_nufus / worldpop_toplam

grid_olcekli = grid * olcek

print("\n=========================")
print("NÜFUS SONUÇLARI")
print("=========================")

print("WorldPop ham toplam:", round(worldpop_toplam, 2))
print("TÜİK resmi toplam:", tuik_nufus)
print("Ölçek katsayısı:", round(olcek, 4))
print("Ölçeklenmiş toplam:", round(grid_olcekli.sum(), 2))

# =========================
# YOĞUNLUK ÖZETİ
# =========================

pozitif = grid_olcekli[grid_olcekli > 0]

print("\nDolu grid hücresi:", len(pozitif))
print("Ortalama kişi / dolu hücre:", round(pozitif.mean(), 2))
print("Medyan kişi / dolu hücre:", round(np.median(pozitif), 2))
print("En yoğun hücre:", round(pozitif.max(), 2))
print("%75 yüzdelik:", round(np.percentile(pozitif, 75), 2))
print("%90 yüzdelik:", round(np.percentile(pozitif, 90), 2))

# =========================
# RASTERI KAYDET
# =========================

profil.update({
    "height": grid_olcekli.shape[0],
    "width": grid_olcekli.shape[1],
    "transform": transform,
    "count": 1,
    "dtype": "float32",
    "nodata": 0
})

output_tif = "mahmutlar_nufus_grid_olceklenmis.tif"

with rasterio.open(
    output_tif,
    "w",
    **profil
) as dst:

    dst.write(
        grid_olcekli.astype("float32"),
        1
    )

print("\nRaster kaydedildi:", output_tif)

# =========================
# HARİTA
# =========================

plt.figure(figsize=(9, 7))

masked_grid = np.ma.masked_where(
    grid_olcekli <= 0,
    grid_olcekli
)

plt.imshow(masked_grid)

plt.colorbar(
    label="Tahmini kişi sayısı / grid hücresi"
)

plt.title(
    "Mahmutlar Pilot Alanı\n"
    "TÜİK 2025 Toplamına Ölçeklenmiş Nüfus Dağılımı"
)

plt.xlabel("Grid X")
plt.ylabel("Grid Y")

plt.tight_layout()

plt.savefig(
    "mahmutlar_nufus_yogunluk_haritasi.png",
    dpi=200
)

plt.show()

print(
    "Harita kaydedildi: "
    "mahmutlar_nufus_yogunluk_haritasi.png"
)