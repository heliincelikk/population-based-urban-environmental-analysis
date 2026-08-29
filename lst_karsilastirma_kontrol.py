import rasterio
import numpy as np

veriler = {
    "Mahmutlar": {
        "nufus": "mahmutlar_nufus_grid_olceklenmis.tif",
        "lst": "mahmutlar_lst_100m.tif"
    },
    "Oba": {
        "nufus": "oba_nufus_grid_olceklenmis.tif",
        "lst": "oba_lst_100m.tif"
    }
}

for mahalle, files in veriler.items():

    # ========================================================
    # NÜFUS
    # ========================================================

    with rasterio.open(files["nufus"]) as src:
        population = src.read(1).astype("float32")

    population[~np.isfinite(population)] = 0
    population[population < 0] = 0

    # ========================================================
    # LST
    # ========================================================

    with rasterio.open(files["lst"]) as src:
        lst = src.read(1).astype("float32")

        if src.nodata is not None:
            lst[lst == src.nodata] = np.nan

    # ========================================================
    # SADECE NÜFUS BULUNAN + GEÇERLİ LST HÜCRELERİ
    # ========================================================

    valid = (
        (population > 0) &
        np.isfinite(lst) &
        (lst > -20) &
        (lst < 70)
    )

    pop_valid = population[valid]
    lst_valid = lst[valid]

    # ========================================================
    # NÜFUS-AĞIRLIKLI LST
    # ========================================================

    weighted_lst = (
        np.sum(pop_valid * lst_valid)
        / np.sum(pop_valid)
    )

    print("\n==============================")
    print(mahalle.upper())
    print("==============================")

    print(
        "Nüfus + LST eşleşen hücre:",
        len(lst_valid)
    )

    print(
        "Eşleşen toplam nüfus:",
        round(float(pop_valid.sum()), 2)
    )

    print(
        "Ağırlıksız ortalama:",
        round(float(np.mean(lst_valid)), 2),
        "°C"
    )

    print(
        "Nüfus-ağırlıklı ortalama:",
        round(float(weighted_lst), 2),
        "°C"
    )

    print(
        "Medyan:",
        round(float(np.median(lst_valid)), 2),
        "°C"
    )

    print(
        "%25:",
        round(float(np.percentile(lst_valid, 25)), 2),
        "°C"
    )

    print(
        "%75:",
        round(float(np.percentile(lst_valid, 75)), 2),
        "°C"
    )

    print(
        "%90:",
        round(float(np.percentile(lst_valid, 90)), 2),
        "°C"
    )

    print(
        "Minimum:",
        round(float(np.min(lst_valid)), 2),
        "°C"
    )

    print(
        "Maksimum:",
        round(float(np.max(lst_valid)), 2),
        "°C"
    )