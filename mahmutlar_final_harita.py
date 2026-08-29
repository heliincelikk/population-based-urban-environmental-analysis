import rasterio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# ============================================================
# DOSYALAR
# ============================================================

nufus_file = "mahmutlar_nufus_grid_olceklenmis.tif"
ndvi_file = "mahmutlar_ndvi_100m.tif"

# ============================================================
# NÜFUS RASTERINI OKU
# ============================================================

with rasterio.open(nufus_file) as src:
    population = src.read(1).astype("float32")
    bounds = src.bounds

population[~np.isfinite(population)] = np.nan
population[population <= 0] = np.nan

# ============================================================
# NDVI RASTERINI OKU
# ============================================================

with rasterio.open(ndvi_file) as src:
    ndvi = src.read(1).astype("float32")

    if src.nodata is not None:
        ndvi[ndvi == src.nodata] = np.nan

ndvi[(ndvi < -1) | (ndvi > 1)] = np.nan

# ============================================================
# ORTAK GEÇERLİ HÜCRELER
# ============================================================

valid = np.isfinite(population) & np.isfinite(ndvi)

pop_valid = population[valid]
ndvi_valid = ndvi[valid]

# Nüfus yoğunluğunda üst %10
pop_threshold = np.nanpercentile(pop_valid, 90)

# Pilot düşük yeşillik eşiği
ndvi_threshold = 0.20

# Kritik hücre:
# nüfus yüksek + NDVI düşük
critical = (
    valid
    & (population >= pop_threshold)
    & (ndvi < ndvi_threshold)
)

critical_population = np.nansum(
    np.where(critical, population, np.nan)
)

critical_cells = np.sum(critical)

total_population = np.nansum(pop_valid)

critical_ratio = (
    critical_population / total_population * 100
)

# ============================================================
# SONUÇLARI YAZDIR
# ============================================================

print("\n=====================================")
print("MAHMUTLAR NÜFUS + YEŞİLLİK SON ANALİZ")
print("=====================================")

print(
    "Yüksek nüfus eşiği (%90 yüzdelik):",
    round(float(pop_threshold), 2)
)

print(
    "Pilot düşük NDVI eşiği:",
    ndvi_threshold
)

print(
    "Kritik hücre sayısı:",
    int(critical_cells)
)

print(
    "Kritik hücrelerde yaşayan tahmini nüfus:",
    round(float(critical_population))
)

print(
    "Toplam nüfus içindeki oran:",
    f"%{critical_ratio:.2f}"
)

# ============================================================
# HARİTA SINIRLARI
# ============================================================

extent = [
    bounds.left,
    bounds.right,
    bounds.bottom,
    bounds.top
]

# ============================================================
# HARİTA
# ============================================================

fig, axes = plt.subplots(
    1,
    3,
    figsize=(17, 6)
)

# ------------------------------------------------------------
# 1. NÜFUS
# ------------------------------------------------------------

im1 = axes[0].imshow(
    population,
    extent=extent,
    origin="upper"
)

axes[0].set_title(
    "Mahmutlar\nTahmini Nüfus Dağılımı"
)

axes[0].set_xlabel("Boylam")
axes[0].set_ylabel("Enlem")

cbar1 = plt.colorbar(
    im1,
    ax=axes[0],
    fraction=0.046,
    pad=0.04
)

cbar1.set_label(
    "Tahmini kişi / grid hücresi"
)

# ------------------------------------------------------------
# 2. NDVI
# ------------------------------------------------------------

im2 = axes[1].imshow(
    ndvi,
    extent=extent,
    origin="upper",
    vmin=-0.2,
    vmax=0.8
)

axes[1].set_title(
    "Mahmutlar\nSentinel-2 NDVI (29 Haziran 2026)"
)

axes[1].set_xlabel("Boylam")
axes[1].set_ylabel("Enlem")

cbar2 = plt.colorbar(
    im2,
    ax=axes[1],
    fraction=0.046,
    pad=0.04
)

cbar2.set_label("NDVI")

# ------------------------------------------------------------
# 3. KRİTİK ALANLAR
# ------------------------------------------------------------

# Arka planda NDVI
axes[2].imshow(
    ndvi,
    extent=extent,
    origin="upper",
    vmin=-0.2,
    vmax=0.8,
    alpha=0.60
)

# Kritik alan maskesi
critical_map = np.where(
    critical,
    1,
    np.nan
)

cmap_critical = ListedColormap(
    ["red"]
)

axes[2].imshow(
    critical_map,
    extent=extent,
    origin="upper",
    cmap=cmap_critical,
    alpha=0.9
)

axes[2].set_title(
    "Nüfus Yoğun + Düşük NDVI\nPilot Öncelikli Alanlar"
)

axes[2].set_xlabel("Boylam")
axes[2].set_ylabel("Enlem")

# ============================================================
# GENEL BAŞLIK
# ============================================================

fig.suptitle(
    "Mahmutlar Pilot Çalışması – Nüfus Temelli Yeşillik Analizi",
    fontsize=16
)

fig.text(
    0.5,
    0.02,
    "Kritik alan tanımı (pilot): nüfus yoğunluğu üst %10 ve NDVI < 0.20",
    ha="center",
    fontsize=10
)

plt.tight_layout(
    rect=[0, 0.05, 1, 0.93]
)

# ============================================================
# KAYDET
# ============================================================

output = "mahmutlar_nufus_yesillik_final_harita.png"

plt.savefig(
    output,
    dpi=300,
    bbox_inches="tight"
)

print("\nHarita kaydedildi:")
print(output)

plt.show()