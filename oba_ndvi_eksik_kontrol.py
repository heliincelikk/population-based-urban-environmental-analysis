import rasterio
import numpy as np
from rasterio.warp import reproject, Resampling

nufus_file = "oba_nufus_grid_olceklenmis.tif"
ndvi_file = "oba_ndvi_2026_06_29.tif"

# Nüfus
with rasterio.open(nufus_file) as pop_src:
    population = pop_src.read(1).astype("float32")
    pop_transform = pop_src.transform
    pop_crs = pop_src.crs
    pop_height = pop_src.height
    pop_width = pop_src.width

population[~np.isfinite(population)] = 0
population[population < 0] = 0

# NDVI -> nüfus gridine
with rasterio.open(ndvi_file) as ndvi_src:
    ndvi_original = ndvi_src.read(1).astype("float32")

    if ndvi_src.nodata is not None:
        ndvi_original[ndvi_original == ndvi_src.nodata] = np.nan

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
        resampling=Resampling.average,
        src_nodata=np.nan,
        dst_nodata=np.nan
    )

# Nüfus var ama NDVI yok
missing = (
    (population > 0) &
    ~np.isfinite(ndvi_100m)
)

missing_cells = np.sum(missing)
missing_population = np.sum(population[missing])

total_population = np.sum(population[population > 0])

print("\n==============================")
print("OBA NDVI EKSİK KAPSAMA KONTROLÜ")
print("==============================")

print("Toplam nüfus:", round(float(total_population), 2))
print("NDVI'sız nüfuslu hücre sayısı:", int(missing_cells))
print(
    "Bu hücrelerdeki toplam nüfus:",
    round(float(missing_population), 2)
)
print(
    "Toplam nüfusa oran:",
    f"%{missing_population / total_population * 100:.2f}"
)

# Eksik hücrelerin konum dağılımı
rows, cols = np.where(missing)

if len(rows) > 0:
    print("\nEksik hücre row aralığı:")
    print(rows.min(), "-", rows.max())

    print("Eksik hücre col aralığı:")
    print(cols.min(), "-", cols.max())

    print("\nİlk 20 eksik hücre:")
    for r, c in zip(rows[:20], cols[:20]):
        print(
            f"row={r}, col={c}, "
            f"nüfus={population[r, c]:.2f}"
        )
else:
    print("\nEksik hücre bulunmadı.")