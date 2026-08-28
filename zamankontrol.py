import xarray as xr

dosya = r"cams_2026_agustos\ENS_ANALYSIS.nc"

ds = xr.open_dataset(dosya, decode_times=False)

print("=== TIME DEĞİŞKENİ ===")
print(ds["time"])

print("\n=== TIME ATTRIBUTES ===")
print(ds["time"].attrs)

print("\n=== TIME ENCODING ===")
print(ds["time"].encoding)

print("\nİlk 10 time değeri:")
print(ds["time"].values[:10])

print("\nSon 10 time değeri:")
print(ds["time"].values[-10:])

print("\n=== DATASET ATTRIBUTES ===")
for key, value in ds.attrs.items():
    print(f"{key}: {value}")