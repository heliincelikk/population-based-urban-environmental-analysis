import xarray as xr

ds = xr.open_dataset("cams.eaq.vra.ENSa.pm10.l0.2024-08.area-subset.36.7.32.2.36.4.31.7.nc")
print(ds)