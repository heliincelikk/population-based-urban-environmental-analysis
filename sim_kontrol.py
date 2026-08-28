import pandas as pd

df = pd.read_excel("agustos24sım.xlsx")

df = df.iloc[1:].reset_index(drop=True)
df = df.rename(columns={"Antalya - Alanya": "pm10_sim"})

# Önce "-" gibi geçersiz değerleri boş (NaN) yap, sonra virgülü noktaya çevirip sayıya dönüştür
df["pm10_sim"] = df["pm10_sim"].astype(str).str.replace(",", ".")
df["pm10_sim"] = pd.to_numeric(df["pm10_sim"], errors="coerce")

df["Tarih"] = pd.to_datetime(df["Tarih"])

print(df.head(10))
print(df.describe())
print("Toplam satır:", len(df))
print("Eksik (kayıp) ölçüm sayısı:", df["pm10_sim"].isna().sum())