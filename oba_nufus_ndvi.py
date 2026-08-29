import rasterio
from rasterio.warp import reproject, Resampling
import numpy as np

# ============================================================
# DOSYALAR
# ============================================================

nufus_file = "oba_nufus_grid_olceklenmis.tif"
ndvi_file = "oba_ndvi_2026_06_29.tif"

# ============================================================
# NÜFUS GRIDİNİ OKU
# ============================================================

with rasterio.open(nufus_file) as pop_src:

    population = pop_src.read(1).astype("float32")

    pop_transform = pop_src.transform
    pop_crs = pop_src.crs

    pop_height = pop_src.height
    pop_width = pop_src.width

    pop_profile = pop_src.profile.copy()

print("\nNüfus grid boyutu:")
print(population.shape)

print("Nüfus CRS:")
print(pop_crs)

# Geçersiz nüfusları temizle
population[~np.isfinite(population)] = 0
population[population < 0] = 0

# ============================================================
# NDVI'YI NÜFUS GRIDİNE UYDUR
# ============================================================

with rasterio.open(ndvi_file) as ndvi_src:

    ndvi_original = ndvi_src.read(1).astype("float32")

    if ndvi_src.nodata is not None:
        ndvi_original[
            ndvi_original == ndvi_src.nodata
        ] = np.nan

    ndvi_100m = np.full(
        (pop_height, pop_width),
        np.nan,
        dtype="float32"
    )

    reproject(
        source=ndvi_original,
        destination=ndvi_100m,

        src_transform=ndvi_src.transform,
        src_crs=ndvi_src.crs,

        dst_transform=pop_transform,
        dst_crs=pop_crs,

        # 10 m NDVI değerlerini
        # nüfus gridinin hücrelerine ortalama ile taşı
        resampling=Resampling.average,

        src_nodata=np.nan,
        dst_nodata=np.nan
    )

print("\nNDVI nüfus gridine uyarlandı.")

# ============================================================
# GEÇERLİ ORTAK HÜCRELER
# ============================================================

valid = (
    (population > 0) &
    np.isfinite(ndvi_100m) &
    (ndvi_100m >= -1) &
    (ndvi_100m <= 1)
)

pop_valid = population[valid]
ndvi_valid = ndvi_100m[valid]

print("\n=========================")
print("EŞLEŞEN GRIDLER")
print("=========================")

print(
    "Nüfus + NDVI bulunan hücre:",
    len(pop_valid)
)

print(
    "Bu hücrelerdeki toplam nüfus:",
    round(float(pop_valid.sum()), 2)
)

# ============================================================
# NÜFUS-AĞIRLIKLI NDVI
# ============================================================

population_weighted_ndvi = (
    np.sum(pop_valid * ndvi_valid)
    / np.sum(pop_valid)
)

unweighted_ndvi = np.mean(ndvi_valid)

difference = (
    population_weighted_ndvi
    - unweighted_ndvi
)

print("\n=========================")
print("NÜFUS-AĞIRLIKLI YEŞİLLİK")
print("=========================")

print(
    "Nüfus-ağırlıklı ortalama NDVI:",
    round(float(population_weighted_ndvi), 4)
)

print(
    "Aynı hücrelerin ağırlıksız ortalama NDVI:",
    round(float(unweighted_ndvi), 4)
)

print(
    "Fark:",
    round(float(difference), 4)
)

# ============================================================
# NÜFUSUN NDVI SINIFLARINA DAĞILIMI
# ============================================================

total_pop = pop_valid.sum()

pop_ndvi_below_02 = pop_valid[
    ndvi_valid < 0.20
].sum()

pop_ndvi_02_03 = pop_valid[
    (ndvi_valid >= 0.20) &
    (ndvi_valid < 0.30)
].sum()

pop_ndvi_03_05 = pop_valid[
    (ndvi_valid >= 0.30) &
    (ndvi_valid < 0.50)
].sum()

pop_ndvi_above_05 = pop_valid[
    ndvi_valid >= 0.50
].sum()

print("\n=========================")
print("NÜFUSUN YEŞİLLİK DAĞILIMI")
print("=========================")

print(
    "NDVI < 0.20:",
    round(float(pop_ndvi_below_02)),
    f"kişi (%{pop_ndvi_below_02 / total_pop * 100:.2f})"
)

print(
    "NDVI 0.20–0.30:",
    round(float(pop_ndvi_02_03)),
    f"kişi (%{pop_ndvi_02_03 / total_pop * 100:.2f})"
)

print(
    "NDVI 0.30–0.50:",
    round(float(pop_ndvi_03_05)),
    f"kişi (%{pop_ndvi_03_05 / total_pop * 100:.2f})"
)

print(
    "NDVI >= 0.50:",
    round(float(pop_ndvi_above_05)),
    f"kişi (%{pop_ndvi_above_05 / total_pop * 100:.2f})"
)

# ============================================================
# YÜKSEK NÜFUS + DÜŞÜK NDVI KRİTİK HÜCRELER
# ============================================================

population_threshold = np.nanpercentile(
    pop_valid,
    90
)

ndvi_threshold = 0.20

critical = (
    valid
    & (population >= population_threshold)
    & (ndvi_100m < ndvi_threshold)
)

critical_population = np.sum(
    population[critical]
)

critical_cells = np.sum(critical)

critical_ratio = (
    critical_population
    / total_pop
    * 100
)

print("\n=========================")
print("YEŞİLLİK AÇISINDAN KRİTİK ALANLAR")
print("=========================")

print(
    "Yüksek nüfus eşiği (%90):",
    round(float(population_threshold), 2),
    "kişi/grid"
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
# 100 m NDVI RASTERINI KAYDET
# ============================================================

profile = pop_profile.copy()

profile.update({
    "dtype": "float32",
    "count": 1,
    "nodata": -9999.0
})

ndvi_save = np.where(
    np.isfinite(ndvi_100m),
    ndvi_100m,
    -9999.0
).astype("float32")

with rasterio.open(
    "oba_ndvi_100m.tif",
    "w",
    **profile
) as dst:

    dst.write(ndvi_save, 1)

print("\nKaydedildi:")
print("oba_ndvi_100m.tif")