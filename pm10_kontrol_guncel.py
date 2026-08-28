import xarray as xr

dosya = "929f7dc1238ac50d6640537b02a8ddb2.grib"

ds = xr.open_dataset(dosya, engine="cfgrib")

print(ds)
print("\nKOORDİNATLAR:")
for coord in ds.coords:
    print(coord, ds[coord].values)