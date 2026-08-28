import xarray as xr
import pandas as pd

# ============================================================
# CAMS - Muratpaşa Ağustos 2024
# VALIDATED REANALYSIS
# ============================================================

cams = xr.open_dataset(
    r"cams_muratpasa_agustos24\cams.eaq.vra.ENSa.pm10.l0.2024-08.area-subset.37.05.30.85.36.75.30.55.nc"
)

# Muratpaşa yaklaşık koordinatı
muratpasa_lat = 36.88
muratpasa_lon = 30.70

# En yakın CAMS grid noktası
cams_nearest = cams.sel(
    lat=muratpasa_lat,
    lon=muratpasa_lon,
    method="nearest"
)

print("Seçilen CAMS grid noktası:")
print("Latitude:", float(cams_nearest.lat.values))
print("Longitude:", float(cams_nearest.lon.values))

# PM10 verisini dataframe'e çevir
cams_df = cams_nearest["pm10"].to_dataframe().reset_index()
cams_df = cams_df.rename(columns={"pm10": "pm10_cams"})


# ============================================================
# CAMS ZAMAN KONTROLÜ
# ============================================================

print("\nCAMS ham sütunları:")
print(cams_df.columns)

print("\nCAMS ilk satırlar:")
print(cams_df.head())

print("\nCAMS kayıt sayısı:", len(cams_df))

# Reanalysis time sütunu datetime ise direkt kullan
if pd.api.types.is_datetime64_any_dtype(cams_df["time"]):

    cams_df["Tarih"] = pd.to_datetime(cams_df["time"])

else:

    # Eğer saat offseti olarak geldiyse
    cams_df["Tarih"] = (
        pd.to_datetime("2024-08-01")
        + pd.to_timedelta(cams_df["time"], unit="h")
    )

# CAMS UTC -> Türkiye saati (+3)
cams_df["Tarih"] = cams_df["Tarih"] + pd.Timedelta(hours=3)

# Saatleri tam saate indir
cams_df["saat"] = cams_df["Tarih"].dt.floor("h")

cams_saatlik = cams_df[
    ["saat", "pm10_cams"]
].copy()

print("\nİlk CAMS zamanı:", cams_saatlik["saat"].min())
print("Son CAMS zamanı:", cams_saatlik["saat"].max())


# ============================================================
# SİM - Muratpaşa Ağustos 2024
# ============================================================

sim = pd.read_excel("muratpasa24.xlsx")

print("\nSİM ilk satırlar:")
print(sim.head())

# İlk ekstra PM10 başlık satırını kaldır
sim = sim.iloc[1:].reset_index(drop=True)

# İkinci sütunu PM10 olarak adlandır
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

# Tarih sütununu datetime'a çevir
sim["Tarih"] = pd.to_datetime(
    sim["Tarih"],
    errors="coerce"
)

# 00:00:56 gibi zamanları tam saate indir
sim["saat"] = sim["Tarih"].dt.floor("h")

sim_saatlik = sim[
    ["saat", "pm10_sim"]
].copy()

print("\nSİM kayıt sayısı:", len(sim_saatlik))

print(
    "Geçerli SİM PM10 sayısı:",
    sim_saatlik["pm10_sim"].notna().sum()
)

print(
    "Eksik SİM PM10 sayısı:",
    sim_saatlik["pm10_sim"].isna().sum()
)

print(
    "SİM doluluk yüzdesi:",
    round(
        sim_saatlik["pm10_sim"].notna().mean() * 100,
        2
    ),
    "%"
)

print(
    "İlk SİM zamanı:",
    sim_saatlik["saat"].min()
)

print(
    "Son SİM zamanı:",
    sim_saatlik["saat"].max()
)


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

print(
    "Eşleşen geçerli saat:",
    len(saatlik_gecerli)
)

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
# 24 SAATTEN AZ VERİ OLAN GÜNLER
# ============================================================

print("\n====================================")
print("24 SAATTEN AZ VERİ OLAN GÜNLER")
print("====================================")

eksik_gunler = gunluk[
    gunluk["gecerli_saat"] < 24
]

print(eksik_gunler)


# ============================================================
# EXCEL ÇIKTILARI
# ============================================================

saatlik_gecerli.to_excel(
    "muratpasa24_saatlik_karsilastirma.xlsx",
    index=False
)

gunluk.to_excel(
    "muratpasa24_gunluk_karsilastirma.xlsx",
    index=False
)

print("\nExcel dosyaları oluşturuldu.")