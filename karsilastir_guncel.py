import xarray as xr
import pandas as pd

# =========================================================
# 1. CAMS 2026 VERİSİNİ AÇ
# =========================================================

cams = xr.open_dataset(
    r"cams_2026_agustos\ENS_ANALYSIS.nc"
)

print("CAMS veri seti:")
print(cams)

# NetCDF'teki time = 0...647
# CAMS saatlerini oluştur ve UTC -> Türkiye saati (+3) çevir
gercek_tarihler = pd.date_range(
    start="2026-08-01 00:00:00",
    periods=cams.sizes["time"],
    freq="h"
) + pd.Timedelta(hours=3)

cams = cams.assign_coords(time=gercek_tarihler)

print("\nİlk CAMS tarihi:", cams.time.values[0])
print("Son CAMS tarihi:", cams.time.values[-1])
print("Toplam CAMS saat:", cams.sizes["time"])


# =========================================================
# 2. ALANYA'YA EN YAKIN CAMS GRID NOKTASINI SEÇ
# =========================================================

alanya_lat = 36.54
alanya_lon = 32.00

cams_nearest = cams.sel(
    latitude=alanya_lat,
    longitude=alanya_lon,
    method="nearest"
)

cams_nearest = cams_nearest.squeeze("level", drop=True)

print(
    "\nSeçilen CAMS grid noktası:",
    float(cams_nearest.latitude),
    float(cams_nearest.longitude)
)


# =========================================================
# 3. CAMS DATAFRAME
# =========================================================

cams_df = (
    cams_nearest["pm10_conc"]
    .to_dataframe()
    .reset_index()
)

cams_df = cams_df.rename(
    columns={
        "time": "Tarih",
        "pm10_conc": "pm10_cams"
    }
)

cams_df = cams_df[["Tarih", "pm10_cams"]]

print("\nİlk CAMS kayıtları:")
print(cams_df.head())


# =========================================================
# 4. SİM 2026 VERİSİNİ AÇ
# =========================================================

sim = pd.read_excel("guncelsim.xlsx")

# İlk satırdaki PM10 başlığını kaldır
sim = sim.iloc[1:].reset_index(drop=True)

sim = sim.rename(
    columns={sim.columns[1]: "pm10_sim"}
)

sim["pm10_sim"] = (
    sim["pm10_sim"]
    .astype(str)
    .str.replace(",", ".", regex=False)
)

sim["pm10_sim"] = pd.to_numeric(
    sim["pm10_sim"],
    errors="coerce"
)

sim["Tarih"] = pd.to_datetime(
    sim["Tarih"],
    errors="coerce"
)

print("\nİlk SİM kayıtları:")
print(sim[["Tarih", "pm10_sim"]].head())


# =========================================================
# 5. SAATLİK EŞLEŞTİRME
# =========================================================

sim["Tarih_saat"] = sim["Tarih"].dt.floor("h")
cams_df["Tarih_saat"] = cams_df["Tarih"].dt.floor("h")

birlesik = pd.merge(
    sim[["Tarih_saat", "pm10_sim"]],
    cams_df[["Tarih_saat", "pm10_cams"]],
    on="Tarih_saat",
    how="inner"
)

birlesik = birlesik.dropna(
    subset=["pm10_sim", "pm10_cams"]
)

print("\n--- SAATLİK KARŞILAŞTIRMA ---")

print(birlesik.head(10))

print("\nEşleşen saat sayısı:", len(birlesik))

print(
    "Saatlik korelasyon:",
    birlesik["pm10_sim"].corr(
        birlesik["pm10_cams"]
    )
)

print(
    "SİM saatlik ortalama:",
    birlesik["pm10_sim"].mean()
)

print(
    "CAMS saatlik ortalama:",
    birlesik["pm10_cams"].mean()
)


# =========================================================
# 6. GÜNLÜK ORTALAMALAR
# =========================================================

birlesik["gun"] = birlesik["Tarih_saat"].dt.date

gunluk = (
    birlesik
    .groupby("gun")[["pm10_sim", "pm10_cams"]]
    .mean()
)

print("\n--- GÜNLÜK ORTALAMALAR ---")
print(gunluk)

print(
    "\nGünlük korelasyon:",
    gunluk["pm10_sim"].corr(
        gunluk["pm10_cams"]
    )
)

print(
    "SİM günlük genel ortalama:",
    gunluk["pm10_sim"].mean()
)

print(
    "CAMS günlük genel ortalama:",
    gunluk["pm10_cams"].mean()
)


# =========================================================
# 7. 14 AĞUSTOS HARİÇ DUYARLILIK TESTİ
# =========================================================

gun14 = pd.Timestamp("2026-08-14").date()

gunluk_14_haric = gunluk.drop(
    index=gun14,
    errors="ignore"
)

print("\n========================================")
print("14 AĞUSTOS HARİÇ DUYARLILIK TESTİ")
print("========================================")

print(
    "Günlük korelasyon:",
    gunluk_14_haric["pm10_sim"].corr(
        gunluk_14_haric["pm10_cams"]
    )
)

print(
    "SİM ortalama:",
    gunluk_14_haric["pm10_sim"].mean()
)

print(
    "CAMS ortalama:",
    gunluk_14_haric["pm10_cams"].mean()
)


# =========================================================
# 8. SONUÇLARI KAYDET
# =========================================================

birlesik.to_excel(
    "cams_sim_2026_saatlik.xlsx",
    index=False
)

gunluk.to_excel(
    "cams_sim_2026_gunluk.xlsx"
)

gunluk_14_haric.to_excel(
    "cams_sim_2026_gunluk_14_agustos_haric.xlsx"
)

print("\nDosyalar kaydedildi:")
print("cams_sim_2026_saatlik.xlsx")
print("cams_sim_2026_gunluk.xlsx")
print("cams_sim_2026_gunluk_14_agustos_haric.xlsx")