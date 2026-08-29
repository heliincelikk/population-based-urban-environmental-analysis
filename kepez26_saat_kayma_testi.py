import pandas as pd
import xarray as xr

# =========================
# DOSYALAR
# =========================

sim_file = "kepez26.xlsx"
cams_file = "cams_kepez_agustos26.nc"

# Kepez istasyon koordinatı
station_lat = 36.914883
station_lon = 30.700425

# Yerel karşılaştırma aralığı
start_local = pd.Timestamp("2026-08-01 00:00:00")
end_local = pd.Timestamp("2026-08-28 23:00:00")

# =========================
# SİM VERİSİ
# =========================

sim = pd.read_excel(sim_file)

date_col = sim.columns[0]
pm10_col = sim.columns[1]

sim[date_col] = pd.to_datetime(
    sim[date_col],
    errors="coerce"
)

sim[pm10_col] = (
    sim[pm10_col]
    .astype(str)
    .str.replace(",", ".", regex=False)
)

sim[pm10_col] = pd.to_numeric(
    sim[pm10_col],
    errors="coerce"
)

sim = sim[[date_col, pm10_col]].copy()
sim.columns = ["time", "sim_pm10"]

sim = sim.dropna(subset=["time"])

# 00:00:56 -> 00:00:00
sim["time"] = sim["time"].dt.floor("h")

sim = sim[
    (sim["time"] >= start_local) &
    (sim["time"] <= end_local)
].copy()

print("\n=========================")
print("SİM")
print("=========================")

print("SİM kayıt:", len(sim))
print(
    "Geçerli PM10:",
    sim["sim_pm10"].notna().sum()
)

# =========================
# CAMS
# =========================

ds = xr.open_dataset(cams_file)

cams_point = ds.sel(
    latitude=station_lat,
    longitude=station_lon,
    method="nearest"
)

print("\n=========================")
print("CAMS GRID")
print("=========================")

print(
    "Latitude:",
    float(cams_point["latitude"].values)
)

print(
    "Longitude:",
    float(cams_point["longitude"].values)
)

cams_values = (
    cams_point["pm10_conc"]
    .squeeze()
    .values
)

# CAMS request:
# 31 Temmuz 2026 00:00 UTC'den başlıyor

cams_time_utc = pd.date_range(
    start="2026-07-31 00:00:00",
    periods=len(cams_values),
    freq="h"
)

cams = pd.DataFrame({
    "time_utc": cams_time_utc,
    "cams_pm10": cams_values
})

# NORMAL dönüşüm:
# UTC + 3 = Türkiye saati
cams["time"] = (
    cams["time_utc"]
    + pd.Timedelta(hours=3)
)

cams = cams[
    (cams["time"] >= start_local - pd.Timedelta(hours=6)) &
    (cams["time"] <= end_local + pd.Timedelta(hours=6))
].copy()

print("\nCAMS UTC başlangıç:")
print(cams["time_utc"].min())

print("CAMS UTC bitiş:")
print(cams["time_utc"].max())

print("\nNormal Türkiye saati başlangıç:")
print(cams["time"].min())

print("Normal Türkiye saati bitiş:")
print(cams["time"].max())

# =========================
# SAAT KAYMASI TESTİ
# =========================

print("\n=========================")
print("SAAT KAYMASI TESTİ")
print("=========================")

results = []

for shift in range(-6, 7):

    test_cams = cams.copy()

    # Normal UTC+3 dönüşümünün üzerine
    # ek test kayması uyguluyoruz
    test_cams["shifted_time"] = (
        test_cams["time"]
        + pd.Timedelta(hours=shift)
    )

    test = pd.merge(
        sim,
        test_cams[
            ["shifted_time", "cams_pm10"]
        ],
        left_on="time",
        right_on="shifted_time",
        how="inner"
    )

    test = test.dropna(
        subset=[
            "sim_pm10",
            "cams_pm10"
        ]
    )

    if len(test) > 1:
        corr = test["sim_pm10"].corr(
            test["cams_pm10"]
        )
    else:
        corr = float("nan")

    results.append({
        "shift": shift,
        "correlation": corr,
        "matched_hours": len(test)
    })

    print(
        f"{shift:+} saat -> "
        f"r = {corr:.4f} "
        f"| eşleşen saat = {len(test)}"
    )

# =========================
# EN İYİ SAAT KAYMASI
# =========================

results_df = pd.DataFrame(results)

valid_results = results_df.dropna(
    subset=["correlation"]
)

best_row = valid_results.loc[
    valid_results["correlation"].idxmax()
]

print("\n=========================")
print("EN YÜKSEK KORELASYON")
print("=========================")

print(
    "En iyi ek saat kayması:",
    int(best_row["shift"]),
    "saat"
)

print(
    "En yüksek saatlik korelasyon:",
    best_row["correlation"]
)

print(
    "Eşleşen saat:",
    int(best_row["matched_hours"])
)

# Normal dönüşüm sonucunu ayrıca göster
normal_row = results_df[
    results_df["shift"] == 0
].iloc[0]

print("\n=========================")
print("NORMAL UTC+3 SONUCU")
print("=========================")

print(
    "0 ek kayma korelasyonu:",
    normal_row["correlation"]
)

# =========================
# EXCEL'E KAYDET
# =========================

results_df.to_excel(
    "kepez26_saat_kayma_testi.xlsx",
    index=False
)

print(
    "\nSonuçlar "
    "'kepez26_saat_kayma_testi.xlsx' "
    "dosyasına kaydedildi."
)