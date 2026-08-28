import xarray as xr
import pandas as pd

# ============================================================
# CAMS - Gazipaşa 2026
# 1-27 Ağustos, 24 saatlik operational analysis
# ============================================================

cams = xr.open_dataset("cams_gazipasa_2026_agustos_24saat.nc")

gazipasa_lat = 36.27
gazipasa_lon = 32.31

# Gazipaşa'ya en yakın CAMS grid noktası
cams_nearest = cams.sel(
    latitude=gazipasa_lat,
    longitude=gazipasa_lon,
    method="nearest"
)

print("Seçilen CAMS grid noktası:")
print("Latitude:", float(cams_nearest.latitude.values))
print("Longitude:", float(cams_nearest.longitude.values))

# PM10 verisini DataFrame'e çevir
cams_df = cams_nearest["pm10_conc"].to_dataframe().reset_index()
cams_df = cams_df.rename(columns={"pm10_conc": "pm10_cams"})

# CAMS time = 2026-08-01'den itibaren saat offseti
cams_df["Tarih"] = (
    pd.to_datetime("2026-08-01")
    + pd.to_timedelta(cams_df["time"], unit="h")
)

# CAMS zamanı UTC -> Türkiye saati (+3)
cams_df["Tarih"] = cams_df["Tarih"] + pd.Timedelta(hours=3)

print("\nCAMS kayıt sayısı:", len(cams_df))
print("İlk CAMS zamanı:", cams_df["Tarih"].min())
print("Son CAMS zamanı:", cams_df["Tarih"].max())

# Saatlik karşılaştırma için saatleri yuvarla
cams_df["saat"] = cams_df["Tarih"].dt.floor("h")

cams_saatlik = cams_df[
    ["saat", "pm10_cams"]
].copy()


# ============================================================
# SİM - Gazipaşa 2026
# ============================================================

sim = pd.read_excel("gazipasa26.xlsx")

# İlk ekstra PM10 başlık satırını kaldır
sim = sim.iloc[1:].reset_index(drop=True)

sim = sim.rename(columns={
    sim.columns[1]: "pm10_sim"
})

# Virgüllü ondalıkları sayıya çevir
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

# 00:00:56 gibi zamanları 00:00'a indir
sim["saat"] = sim["Tarih"].dt.floor("h")

sim_saatlik = sim[
    ["saat", "pm10_sim"]
].copy()


# ============================================================
# SAATLİK KARŞILAŞTIRMA
# ============================================================

saatlik = pd.merge(
    sim_saatlik,
    cams_saatlik,
    on="saat",
    how="inner"
)

saatlik_gecerli = saatlik.dropna(
    subset=["pm10_sim", "pm10_cams"]
)

print("\n-----------------------------")
print("SAATLİK SONUÇLAR")
print("-----------------------------")

print("Eşleşen geçerli saat:",
      len(saatlik_gecerli))

print(
    "Saatlik korelasyon:",
    saatlik_gecerli["pm10_sim"].corr(
        saatlik_gecerli["pm10_cams"]
    )
)

print(
    "SİM saatlik ortalama:",
    saatlik_gecerli["pm10_sim"].mean()
)

print(
    "CAMS saatlik ortalama:",
    saatlik_gecerli["pm10_cams"].mean()
)


# ============================================================
# GÜNLÜK KARŞILAŞTIRMA
# ============================================================

saatlik_gecerli["gun"] = (
    saatlik_gecerli["saat"].dt.date
)

gunluk = (
    saatlik_gecerli
    .groupby("gun")[["pm10_sim", "pm10_cams"]]
    .mean()
    .reset_index()
)

print("\n-----------------------------")
print("GÜNLÜK SONUÇLAR")
print("-----------------------------")

print(gunluk)

print(
    "\nGünlük korelasyon:",
    gunluk["pm10_sim"].corr(
        gunluk["pm10_cams"]
    )
)

print(
    "SİM günlük ortalama:",
    gunluk["pm10_sim"].mean()
)

print(
    "CAMS günlük ortalama:",
    gunluk["pm10_cams"].mean()
)


# ============================================================
# BIAS
# ============================================================

gunluk["bias"] = (
    gunluk["pm10_cams"]
    - gunluk["pm10_sim"]
)

print(
    "Ortalama bias (CAMS - SİM):",
    gunluk["bias"].mean()
)


# ============================================================
# DOSYALARI KAYDET
# ============================================================

saatlik_gecerli.to_excel(
    "gazipasa_2026_saatlik_karsilastirma.xlsx",
    index=False
)

gunluk.to_excel(
    "gazipasa_2026_gunluk_karsilastirma.xlsx",
    index=False
)

print("\nExcel dosyaları oluşturuldu.")