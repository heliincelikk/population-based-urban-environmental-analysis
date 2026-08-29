import rasterio
import numpy as np
import matplotlib.pyplot as plt

# =========================================================
# DOSYA
# =========================================================

nufus_file = "oba_nufus_grid_olceklenmis.tif"

# =========================================================
# RASTERI OKU
# =========================================================

with rasterio.open(nufus_file) as src:
    nufus = src.read(1).astype("float32")
    bounds = src.bounds

# Geçersiz / boş hücreleri NaN yap
nufus[~np.isfinite(nufus)] = np.nan
nufus[nufus <= 0] = np.nan

# =========================================================
# İSTATİSTİKLER
# =========================================================

valid = nufus[np.isfinite(nufus)]

print("\n=========================")
print("OBA NÜFUS HARİTASI")
print("=========================")

print("Dolu hücre sayısı:", len(valid))
print("Toplam nüfus:", round(float(np.nansum(valid)), 1))
print("Ortalama kişi/grid:", round(float(np.nanmean(valid)), 2))
print("Medyan kişi/grid:", round(float(np.nanmedian(valid)), 2))
print("En yoğun hücre:", round(float(np.nanmax(valid)), 2))
print("%75 yüzdelik:", round(float(np.nanpercentile(valid, 75)), 2))
print("%90 yüzdelik:", round(float(np.nanpercentile(valid, 90)), 2))

# =========================================================
# HARİTA
# =========================================================

extent = [
    bounds.left,
    bounds.right,
    bounds.bottom,
    bounds.top
]

plt.figure(figsize=(10, 8))

im = plt.imshow(
    nufus,
    extent=extent,
    origin="upper"
)

plt.title(
    "Oba Mahallesi - TÜİK'e Ölçeklenmiş WorldPop Nüfus Dağılımı"
)

plt.xlabel("Boylam")
plt.ylabel("Enlem")

cbar = plt.colorbar(im)
cbar.set_label(
    "Tahmini kişi / grid hücresi"
)

plt.tight_layout()

# =========================================================
# KAYDET
# =========================================================

output_file = "oba_nufus_yogunluk_haritasi.png"

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("\nHarita kaydedildi:")
print(output_file)

plt.show()