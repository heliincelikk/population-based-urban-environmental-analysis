import pandas as pd

sim = pd.read_excel("temmuzsim.xlsx")

sim = sim.iloc[1:].reset_index(drop=True)
sim = sim.rename(columns={sim.columns[1]: "pm10_sim"})

sim["pm10_sim"] = (
    sim["pm10_sim"]
    .astype(str)
    .str.replace(",", ".", regex=False)
)

sim["pm10_sim"] = pd.to_numeric(
    sim["pm10_sim"],
    errors="coerce"
)

print("Toplam saat:", len(sim))
print("Geçerli PM10:", sim["pm10_sim"].notna().sum())
print("Eksik PM10:", sim["pm10_sim"].isna().sum())
print(
    "Doluluk yüzdesi:",
    round(sim["pm10_sim"].notna().mean() * 100, 2),
    "%"
)