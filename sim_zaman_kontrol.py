import pandas as pd

sim = pd.read_excel("guncelsim.xlsx")

print("=== SÜTUNLAR ===")
print(sim.columns.tolist())

print("\n=== İLK 15 SATIR ===")
print(sim.head(15).to_string())

print("\n=== SON 15 SATIR ===")
print(sim.tail(15).to_string())

print("\n=== VERİ TİPLERİ ===")
print(sim.dtypes)

print("\n=== DOSYA BOYUTU ===")
print("Satır:", len(sim))
print("Sütun:", len(sim.columns))