import xarray as xr
import pandas as pd

# --- CAMS verisini aç ---
cams = xr.open_dataset("cams.eaq.vra.ENSa.pm10.l0.2024-08.area-subset.36.7.32.2.36.4.31.7.nc")

# Alanya merkezine en yakın grid noktasını seç
alanya_lat, alanya_lon = 36.54, 32.00
cams_nearest = cams.sel(lat=alanya_lat, lon=alanya_lon, method="nearest")

# CAMS verisini pandas tablosuna çevir
cams_df = cams_nearest["pm10"].to_dataframe().reset_index()
cams_df = cams_df.rename(columns={"time": "Tarih", "pm10": "pm10_cams"})
cams_df = cams_df[["Tarih", "pm10_cams"]]

print("Seçilen CAMS grid noktası:", float(cams_nearest.lat), float(cams_nearest.lon))
print(cams_df.head())

# --- SİM verisini aç (aynı temizleme adımları) ---
sim = pd.read_excel("agustos24sim.xlsx")
sim = sim.iloc[1:].reset_index(drop=True)
sim = sim.rename(columns={"Antalya - Alanya": "pm10_sim"})
sim["pm10_sim"] = sim["pm10_sim"].astype(str).str.replace(",", ".")
sim["pm10_sim"] = pd.to_numeric(sim["pm10_sim"], errors="coerce")
sim["Tarih"] = pd.to_datetime(sim["Tarih"])

# --- Saatlik olarak birleştir (SİM'in dakika/saniyesini saate yuvarla) ---
sim["Tarih_saat"] = sim["Tarih"].dt.floor("h")
cams_df["Tarih_saat"] = cams_df["Tarih"].dt.floor("h")

birlesik = pd.merge(sim[["Tarih_saat", "pm10_sim"]], cams_df[["Tarih_saat", "pm10_cams"]], on="Tarih_saat", how="inner")

print(birlesik.head(10))
print("Eşleşen saat sayısı:", len(birlesik))
print("Korelasyon:", birlesik["pm10_sim"].corr(birlesik["pm10_cams"]))
# Kaydırmasız orijinal hizalama
cams_df["Tarih_saat"] = cams_df["Tarih"]
sim["Tarih_saat"] = sim["Tarih"].dt.floor("h")
birlesik = pd.merge(sim[["Tarih_saat", "pm10_sim"]], cams_df[["Tarih_saat", "pm10_cams"]], on="Tarih_saat", how="inner")

# Günlük ortalamaya indirge
birlesik["gun"] = birlesik["Tarih_saat"].dt.date
gunluk = birlesik.groupby("gun")[["pm10_sim", "pm10_cams"]].mean()

print(gunluk)
print("Günlük korelasyon:", gunluk["pm10_sim"].corr(gunluk["pm10_cams"]))