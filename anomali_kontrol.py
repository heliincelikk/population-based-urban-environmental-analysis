import pandas as pd

sim = pd.read_excel("guncelsim.xlsx")

sim = sim.iloc[1:].reset_index(drop=True)
sim = sim.rename(columns={sim.columns[1]: "pm10_sim"})

sim["pm10_sim"] = (
    sim["pm10_sim"]
    .astype(str)
    .str.replace(",", ".", regex=False)
)

sim["pm10_sim"] = pd.to_numeric(sim["pm10_sim"], errors="coerce")
sim["Tarih"] = pd.to_datetime(sim["Tarih"], errors="coerce")

gun14 = sim[
    (sim["Tarih"] >= "2026-08-14 00:00:00") &
    (sim["Tarih"] < "2026-08-15 00:00:00")
]

print("=== 14 AĞUSTOS SİM ===")
print(gun14[["Tarih", "pm10_sim"]].to_string(index=False))

print("\nMinimum:", gun14["pm10_sim"].min())
print("Maksimum:", gun14["pm10_sim"].max())
print("Ortalama:", gun14["pm10_sim"].mean())
print("Geçerli kayıt:", gun14["pm10_sim"].count())