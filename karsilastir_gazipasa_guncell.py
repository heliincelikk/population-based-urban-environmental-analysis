import xarray as xr
import pandas as pd

# ============================================================
# CAMS - Gazipaşa 2026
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

# PM10'u dataframe'e çevir
cams_df = cams_nearest["pm10_conc"].to_dataframe().reset_index()
cams_df = cams_df.rename(columns={"pm10_conc": "pm10_cams"})

# CAMS time = 2026-08-01'den itibaren saat
cams_df["Tarih"] = (
    pd.to_datetime("2026-08-01")
    + pd.to_timedelta(cams_df["time"], unit="h")
)

# CAMS UTC -> Türkiye saati
cams_df["Tarih"] = cams_df["Tarih"] + pd.Timedelta(hours=3)

cams_df["saat"] = cams_df["Tarih"].dt.floor("h")

cams_saatlik = cams_df[
    ["saat", "pm10_cams"]
].copy()

print("\nCAMS kayıt sayısı:", len(cams_saatlik))
print("İlk CAMS zamanı:", cams_saatlik["saat"].min())
print("Son CAMS zamanı:", cams_saatlik["saat"].max())


# ============================================================
# SİM - Gazipaşa 2026
# ============================================================

sim = pd.read_excel("gazipasaguncel26.xlsx")

print("\nSİM ilk satırlar:")
print(sim.head())

# İlk ekstra PM10 satırını kaldır
sim = sim.iloc[1:].reset_index(drop=True)

# İkinci sütunu PM10 olarak adlandır
sim = sim.rename(columns={
    sim.columns[1]: "pm10_sim"
})

# Virgüllü ondalıkları düzelt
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

# 00:00:56 gibi değerleri tam saate indir
sim["saat"] = sim["Tarih"].dt.floor("h")

sim_saatlik = sim[
    ["saat", "pm10_sim"]
].copy()

print("\nSİM kayıt sayısı:", len(sim_saatlik))
print("Geçerli SİM PM10 sayısı:", sim_saatlik["pm10_sim"].notna().sum())
print("İlk SİM zamanı:", sim_saatlik["saat"].min())
print("Son SİM zamanı:", sim_saatlik["saat"].max())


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
).copy()

print("\n====================================")
print("SAATLİK SONUÇLAR")
print("====================================")

print("Eşleşen geçerli saat:", len(saatlik_gecerli))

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
    .groupby("gun")
    .agg(
        pm10_sim=("pm10_sim", "mean"),
        pm10_cams=("pm10_cams", "mean"),
        gecerli_saat=("pm10_sim", "count")
    )
    .reset_index()
)

print("\n====================================")
print("GÜNLÜK SONUÇLAR")
print("====================================")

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
# EKSİK / ŞÜPHELİ GÜNLER
# ============================================================

print("\n====================================")
print("24 SAATTEN AZ VERİ OLAN GÜNLER")
print("====================================")

eksik_gunler = gunluk[
    gunluk["gecerli_saat"] < 24
]

print(eksik_gunler)


# ============================================================
# DOSYALARI KAYDET
# ============================================================

saatlik_gecerli.to_excel(
    "gazipasa_guncel26_saatlik.xlsx",
    index=False
)

gunluk.to_excel(
    "gazipasa_guncel26_gunluk.xlsx",
    index=False
)

print("\nExcel dosyaları oluşturuldu.")