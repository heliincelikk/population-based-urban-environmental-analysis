import pandas as pd
import xarray as xr

# =========================
# DOSYA YOLLARI
# =========================

sim_file = "kepez24.xlsx"

cams_file = (
    "cams_kepez_agustos24/"
    "cams.eaq.vra.ENSa.pm10.l0.2024-08.area-subset.37.2.31.0.36.7.30.4.nc"
)

# =========================
# KEPEZ İSTASYON KOORDİNATI
# =========================

station_lat = 36.914883
station_lon = 30.700425

# =========================
# SİM VERİSİNİ OKU
# =========================

sim = pd.read_excel(sim_file)

print("\nSİM sütunları:")
print(sim.columns.tolist())

print("\nSİM ilk satırlar:")
print(sim.head())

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

# 00:00:56 gibi saatleri saat başına indir
sim["time"] = sim["time"].dt.floor("h")

print("\nSİM kayıt sayısı:", len(sim))
print(
    "SİM geçerli PM10 sayısı:",
    sim["sim_pm10"].notna().sum()
)

print(
    "SİM veri doluluk yüzdesi:",
    round(
        sim["sim_pm10"].notna().mean() * 100,
        2
    ),
    "%"
)

print("SİM başlangıç:", sim["time"].min())
print("SİM bitiş:", sim["time"].max())

# =========================
# CAMS VERİSİNİ AÇ
# =========================

ds = xr.open_dataset(cams_file)

print("\nCAMS dataset:")
print(ds)

print("\nCAMS koordinatları:")
print(ds.coords)

print("\nCAMS değişkenleri:")
print(list(ds.data_vars))

# =========================
# EN YAKIN CAMS GRIDİ
# =========================

cams_point = ds.sel(
    lat=station_lat,
    lon=station_lon,
    method="nearest"
)

print("\nSeçilen CAMS grid noktası:")
print(
    "Latitude:",
    float(cams_point["lat"].values)
)
print(
    "Longitude:",
    float(cams_point["lon"].values)
)

# =========================
# CAMS -> DATAFRAME
# =========================

cams = (
    cams_point["pm10"]
    .to_dataframe()
    .reset_index()
)

cams = cams[["time", "pm10"]].copy()
cams.columns = ["time", "cams_pm10"]

cams["time"] = pd.to_datetime(
    cams["time"]
)

print("\nCAMS kayıt sayısı:", len(cams))
print("CAMS başlangıç UTC:", cams["time"].min())
print("CAMS bitiş UTC:", cams["time"].max())

# =========================
# UTC -> TÜRKİYE SAATİ
# =========================

cams["time"] = cams["time"] + pd.Timedelta(hours=3)

print(
    "\nCAMS Türkiye saati başlangıç:",
    cams["time"].min()
)
print(
    "CAMS Türkiye saati bitiş:",
    cams["time"].max()
)

# =========================
# SAATLİK EŞLEŞTİRME
# =========================

merged = pd.merge(
    sim,
    cams,
    on="time",
    how="inner"
)

merged_valid = merged.dropna(
    subset=["sim_pm10", "cams_pm10"]
).copy()

print("\n=========================")
print("SAATLİK SONUÇLAR")
print("=========================")

print("Eşleşen toplam saat:", len(merged))
print("Geçerli eşleşen saat:", len(merged_valid))

hourly_corr = merged_valid["sim_pm10"].corr(
    merged_valid["cams_pm10"]
)

sim_hourly_mean = merged_valid["sim_pm10"].mean()
cams_hourly_mean = merged_valid["cams_pm10"].mean()

hourly_bias = (
    cams_hourly_mean
    - sim_hourly_mean
)

print("Saatlik korelasyon:", hourly_corr)
print("SİM saatlik ortalama:", sim_hourly_mean)
print("CAMS saatlik ortalama:", cams_hourly_mean)
print("Saatlik bias (CAMS - SİM):", hourly_bias)

# =========================
# GÜNLÜK SONUÇLAR
# =========================

merged_valid["date"] = merged_valid["time"].dt.date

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

daily_corr = daily["sim_pm10"].corr(
    daily["cams_pm10"]
)

sim_daily_mean = daily["sim_pm10"].mean()
cams_daily_mean = daily["cams_pm10"].mean()

daily_bias = (
    cams_daily_mean
    - sim_daily_mean
)

print("\n=========================")
print("GÜNLÜK SONUÇLAR")
print("=========================")

print("Gün sayısı:", len(daily))
print("Günlük korelasyon:", daily_corr)
print("SİM günlük ortalama:", sim_daily_mean)
print("CAMS günlük ortalama:", cams_daily_mean)
print("Günlük bias (CAMS - SİM):", daily_bias)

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
    "kepez_2024_saatlik_karsilastirma.xlsx",
    index=False
)

daily.to_excel(
    "kepez_2024_gunluk_karsilastirma.xlsx",
    index=False
)

print("\nDosyalar kaydedildi:")
print("kepez_2024_saatlik_karsilastirma.xlsx")
print("kepez_2024_gunluk_karsilastirma.xlsx")