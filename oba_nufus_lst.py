import rasterio
import numpy as np
from rasterio.warp import reproject, Resampling

# ============================================================
# DOSYALAR
# ============================================================

nufus_file = "oba_nufus_grid_olceklenmis.tif"
lst_file = "oba_lst_2026_06_27.tif"

# ============================================================
# NÜFUS GRIDİNİ OKU
# ============================================================

with rasterio.open(nufus_file) as pop_src:

    population = pop_src.read(1).astype("float32")

    pop_transform = pop_src.transform
    pop_crs = pop_src.crs

    pop_height = pop_src.height
    pop_width = pop_src.width

    profile = pop_src.profile.copy()

population[~np.isfinite(population)] = 0
population[population < 0] = 0

# ============================================================
# LST'Yİ NÜFUS GRIDİNE UYDUR
# ============================================================

with rasterio.open(lst_file) as lst_src:

    lst_original = lst_src.read(1).astype("float32")

    if lst_src.nodata is not None:
        lst_original[
            lst_original == lst_src.nodata
        ] = np.nan

    lst_100m = np.full(
        (pop_height, pop_width),
        np.nan,
        dtype="float32"
    )

    reproject(
        source=lst_original,
        destination=lst_100m,

        src_transform=lst_src.transform,
        src_crs=lst_src.crs,

        dst_transform=pop_transform,
        dst_crs=pop_crs,

        resampling=Resampling.average,

        src_nodata=np.nan,
        dst_nodata=np.nan
    )

print("\nLST nüfus gridine uyarlandı.")

# ============================================================
# GEÇERLİ HÜCRELER
# ============================================================

valid = (
    (population > 0) &
    np.isfinite(lst_100m) &
    (lst_100m > -20) &
    (lst_100m < 70)
)

pop_valid = population[valid]
lst_valid = lst_100m[valid]

print("\n==============================")
print("EŞLEŞEN NÜFUS + LST")
print("==============================")

print(
    "Eşleşen hücre:",
    len(pop_valid)
)

print(
    "Bu hücrelerdeki toplam nüfus:",
    round(float(np.sum(pop_valid)), 2)
)

# ============================================================
# NÜFUS-AĞIRLIKLI LST
# ============================================================

weighted_lst = (
    np.sum(pop_valid * lst_valid)
    / np.sum(pop_valid)
)

unweighted_lst = np.mean(lst_valid)

difference = weighted_lst - unweighted_lst

print("\n==============================")
print("NÜFUS-AĞIRLIKLI TERMAL MARUZİYET")
print("==============================")

print(
    "Nüfus-ağırlıklı ortalama LST:",
    round(float(weighted_lst), 2),
    "°C"
)

print(
    "Ağırlıksız ortalama LST:",
    round(float(unweighted_lst), 2),
    "°C"
)

print(
    "Fark:",
    round(float(difference), 2),
    "°C"
)

# ============================================================
# PİLOT KRİTİK EŞİKLER
# ============================================================

heat_threshold = np.nanpercentile(
    lst_valid,
    90
)

population_threshold = np.nanpercentile(
    pop_valid,
    90
)

print("\n==============================")
print("PİLOT KRİTİK EŞİKLER")
print("==============================")

print(
    "Yüksek sıcaklık eşiği (%90):",
    round(float(heat_threshold), 2),
    "°C"
)

print(
    "Yüksek nüfus eşiği (%90):",
    round(float(population_threshold), 2),
    "kişi/grid"
)

# ============================================================
# YÜKSEK NÜFUS + YÜKSEK SICAKLIK
# ============================================================

critical = (
    valid
    & (population >= population_threshold)
    & (lst_100m >= heat_threshold)
)

critical_cells = np.sum(critical)

critical_population = np.sum(
    population[critical]
)

total_population = np.sum(pop_valid)

critical_ratio = (
    critical_population
    / total_population
    * 100
)

print("\n==============================")
print("TERMAL KRİTİK ALANLAR")
print("==============================")

print(
    "Kritik hücre sayısı:",
    int(critical_cells)
)

print(
    "Kritik hücrelerdeki tahmini nüfus:",
    round(float(critical_population))
)

print(
    "Toplam nüfus içindeki oran:",
    f"%{critical_ratio:.2f}"
)

# ============================================================
# NÜFUSUN TERMAL DAĞILIMI
# ============================================================

q50 = np.nanpercentile(lst_valid, 50)
q75 = np.nanpercentile(lst_valid, 75)
q90 = np.nanpercentile(lst_valid, 90)

groups = [
    (
        "< Medyan",
        lst_valid < q50
    ),
    (
        "Medyan–%75",
        (lst_valid >= q50)
        & (lst_valid < q75)
    ),
    (
        "%75–%90",
        (lst_valid >= q75)
        & (lst_valid < q90)
    ),
    (
        ">= %90",
        lst_valid >= q90
    )
]

print("\n==============================")
print("NÜFUSUN TERMAL DAĞILIMI")
print("==============================")

for name, group_mask in groups:

    pop_sum = np.sum(
        pop_valid[group_mask]
    )

    ratio = (
        pop_sum
        / total_population
        * 100
    )

    print(
        name,
        ":",
        round(float(pop_sum)),
        f"kişi (%{ratio:.2f})"
    )

# ============================================================
# 100 m LST RASTERINI KAYDET
# ============================================================

profile.update({
    "dtype": "float32",
    "count": 1,
    "nodata": -9999.0
})

lst_save = np.where(
    np.isfinite(lst_100m),
    lst_100m,
    -9999.0
).astype("float32")

with rasterio.open(
    "oba_lst_100m.tif",
    "w",
    **profile
) as dst:

    dst.write(lst_save, 1)

print("\nKaydedildi:")
print("oba_lst_100m.tif")