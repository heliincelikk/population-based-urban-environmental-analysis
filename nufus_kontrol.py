import pandas as pd

file_path = "mahmutlar.csv"

print("\n=========================")
print("HAM DOSYA İLK SATIRLARI")
print("=========================")

with open(file_path, "r", encoding="utf-8-sig") as f:
    for i in range(15):
        line = f.readline()

        if not line:
            break

        print(f"{i}: {repr(line)}")


print("\n=========================")
print("CSV'Yİ | İLE OKUMA")
print("=========================")

df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    sep="|",
    engine="python",
    header=None
)

print("\nİlk 20 satır:")
print(df.head(20).to_string())

print("\nSütun sayısı:")
print(len(df.columns))

print("\nSütun indeksleri:")
print(df.columns.tolist())


print("\n=========================")
print("MAHMUTLAR GEÇEN SATIRLAR")
print("=========================")

# Her satırı metne çevirip "Mahmutlar" geçenleri bul
mask = df.apply(
    lambda row: row.astype(str)
                   .str.contains(
                       "Mahmutlar",
                       case=False,
                       na=False
                   )
                   .any(),
    axis=1
)

mahmutlar_rows = df[mask]

if mahmutlar_rows.empty:
    print("Mahmutlar geçen satır bulunamadı.")
else:
    print(mahmutlar_rows.to_string(index=False))


print("\n=========================")
print("2025 GEÇEN SATIRLAR")
print("=========================")

mask_2025 = df.apply(
    lambda row: row.astype(str)
                   .str.contains(
                       "2025",
                       case=False,
                       na=False
                   )
                   .any(),
    axis=1
)

rows_2025 = df[mask_2025]

if rows_2025.empty:
    print("2025 geçen satır bulunamadı.")
else:
    print(rows_2025.to_string(index=False))