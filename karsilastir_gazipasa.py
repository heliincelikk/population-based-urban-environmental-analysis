import xarray as xr
import pandas as pd

# --- CAMS (Gazipaşa, 2024) ---
cams = xr.open_dataset("gazipasa_2024_cams/cams.eaq.vra.ENSa.pm10.l0.2024-08.area-subset.36.4.32.45.36.15.32.15.nc")

gazipasa_lat, gazipasa_lon = 36.27, 32.31
cams_nearest = cams.sel(lat=gazipasa_lat, lon=gazipasa_lon, method="nearest")

cams_df = cams_nearest["pm10"].to_dataframe().reset_index()
cams_df = cams_df.rename(columns={"time": "Tarih", "pm10": "pm10_cams"})
cams_df = cams_df[["Tarih", "pm10_cams"]]

# --- SİM (Gazipaşa, 2024) ---
sim = pd.read_excel("gazipasa24.xlsx")
sim = sim.iloc[1:].reset_index(drop=True)
sim = sim.rename(columns={"Antalya - Gazipaşa": "pm10_sim"})
sim["pm10_sim"] = sim["pm10_sim"].astype(str).str.replace(",", ".")
sim["pm10_sim"] = pd.to_numeric(sim["pm10_sim"], errors="coerce")
sim["Tarih"] = pd.to_datetime(sim["Tarih"])

# --- Saatlik eşleştirme ---
sim["Tarih_saat"] = sim["Tarih"].dt.floor("h")
cams_df["Tarih_saat"] = cams_df["Tarih"]

birlesik = pd.merge(sim[["Tarih_saat", "pm10_sim"]], cams_df[["Tarih_saat", "pm10_cams"]], on="Tarih_saat", how="inner")

print("Eşleşen saat sayısı:", len(birlesik))
print("Saatlik korelasyon:", birlesik["pm10_sim"].corr(birlesik["pm10_cams"]))

# --- Günlük ortalama ---
birlesik["gun"] = birlesik["Tarih_saat"].dt.date
gunluk = birlesik.groupby("gun")[["pm10_sim", "pm10_cams"]].mean()
print(gunluk)
print("Günlük korelasyon:", gunluk["pm10_sim"].corr(gunluk["pm10_cams"]))

print("SİM ortalama:", sim["pm10_sim"].mean())
print("CAMS ortalama:", cams_df["pm10_cams"].mean())