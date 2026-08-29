import pandas as pd
import xarray as xr

# =========================
# DOSYA YOLLARI
# =========================

sim_file = "manavgat26.xlsx"
cams_file = "cams_manavgat_agustos26.nc"

station_lat = 36.789721
station_lon = 31.452668

# Yerel karşılaştırma aralığı
start_local = pd.Timestamp("2026-08-01 00:00:00")
end_local = pd.Timestamp("2026-08-28 23:00:00")

# =========================
# SİM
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

print("SİM kayıt sayısı:", len(sim))
print(
    "SİM geçerli PM10:",
    sim["sim_pm10"].notna().sum()
)

print(
    "SİM veri doluluk:",
    round(
        sim["sim_pm10"].notna().mean() * 100,
        2
    ),
    "%"
)

print("Başlangıç:", sim["time"].min())
print("Bitiş:", sim["time"].max())

# =========================
# CAMS
# =========================

ds = xr.open_dataset(cams_file)

print("\n=========================")
print("CAMS")
print("=========================")

print(ds)

lat_name = "latitude"
lon_name = "longitude"
pm10_name = "pm10_conc"

cams_point = ds.sel(
    latitude=station_lat,
    longitude=station_lon,
    method="nearest"
)

print("\nSeçilen grid:")
print(
    "Latitude:",
    float(cams_point[lat_name].values)
)
print(
    "Longitude:",
    float(cams_point[lon_name].values)
)

# PM10 değerlerini al
cams_values = (
    cams_point[pm10_name]
    .squeeze()
    .values
)

print("CAMS kayıt sayısı:", len(cams_values))

# =========================
# CAMS ZAMAN EKSENİNİ ELLE OLUŞTUR
# =========================

# Dosya attribute'unda:
# 20260731-20260827 + [0H_23H]
# yani ilk kayıt:
# 31 Temmuz 2026 00:00 UTC

cams_time_utc = pd.date_range(
    start="2026-07-31 00:00:00",
    periods=len(cams_values),
    freq="h"
)

cams = pd.DataFrame({
    "time_utc": cams_time_utc,
    "cams_pm10": cams_values
})

print("\nCAMS UTC başlangıç:")
print(cams["time_utc"].min())

print("CAMS UTC bitiş:")
print(cams["time_utc"].max())

# =========================
# UTC -> TÜRKİYE SAATİ
# =========================

cams["time"] = (
    cams["time_utc"]
    + pd.Timedelta(hours=3)
)

print("\nCAMS Türkiye saati başlangıç:")
print(cams["time"].min())

print("CAMS Türkiye saati bitiş:")
print(cams["time"].max())

# İstenen yerel pencere
cams = cams[
    (cams["time"] >= start_local) &
    (cams["time"] <= end_local)
].copy()

print(
    "\nYerel pencere sonrası CAMS kayıt:",
    len(cams)
)

print(
    "Yerel başlangıç:",
    cams["time"].min()
)

print(
    "Yerel bitiş:",
    cams["time"].max()
)

# =========================
# EŞLEŞTİRME
# =========================

merged = pd.merge(
    sim,
    cams[["time", "cams_pm10"]],
    on="time",
    how="inner"
)

merged_valid = merged.dropna(
    subset=["sim_pm10", "cams_pm10"]
).copy()

# =========================
# SAATLİK
# =========================

print("\n=========================")
print("SAATLİK SONUÇLAR")
print("=========================")

print(
    "Eşleşen toplam saat:",
    len(merged)
)

print(
    "Geçerli eşleşen saat:",
    len(merged_valid)
)

hourly_corr = (
    merged_valid["sim_pm10"]
    .corr(merged_valid["cams_pm10"])
)

sim_hourly_mean = (
    merged_valid["sim_pm10"].mean()
)

cams_hourly_mean = (
    merged_valid["cams_pm10"].mean()
)

hourly_bias = (
    cams_hourly_mean
    - sim_hourly_mean
)

print(
    "Saatlik korelasyon:",
    hourly_corr
)

print(
    "SİM saatlik ortalama:",
    sim_hourly_mean
)

print(
    "CAMS saatlik ortalama:",
    cams_hourly_mean
)

print(
    "Saatlik bias (CAMS - SİM):",
    hourly_bias
)

# =========================
# GÜNLÜK
# =========================

merged_valid["date"] = (
    merged_valid["time"].dt.date
)

daily = (
    merged_valid
    .groupby("date")
    .agg(
        sim_pm10=("sim_pm10", "mean"),
        cams_pm10=("cams_pm10", "mean"),
        matched_hours=("sim_pm10", "count")
    )
    .reset_index()
)

daily_corr = (
    daily["sim_pm10"]
    .corr(daily["cams_pm10"])
)

sim_daily_mean = (
    daily["sim_pm10"].mean()
)

cams_daily_mean = (
    daily["cams_pm10"].mean()
)

daily_bias = (
    cams_daily_mean
    - sim_daily_mean
)

print("\n=========================")
print("GÜNLÜK SONUÇLAR")
print("=========================")

print(
    "Gün sayısı:",
    len(daily)
)

print(
    "Günlük korelasyon:",
    daily_corr
)

print(
    "SİM günlük ortalama:",
    sim_daily_mean
)

print(
    "CAMS günlük ortalama:",
    cams_daily_mean
)

print(
    "Günlük bias (CAMS - SİM):",
    daily_bias
)

# =========================
# EKSİK GÜNLER
# =========================

incomplete_days = daily[
    daily["matched_hours"] < 24
]

print("\n24 saatten az eşleşen günler:")

if len(incomplete_days) == 0:
    print("Yok.")
else:
    print(
        incomplete_days[
            ["date", "matched_hours"]
        ]
    )

# =========================
# KAYDET
# =========================

merged_valid.to_excel(
    "manavgat_2026_saatlik_karsilastirma.xlsx",
    index=False
)

daily.to_excel(
    "manavgat_2026_gunluk_karsilastirma.xlsx",
    index=False
)

print("\nDosyalar kaydedildi.")