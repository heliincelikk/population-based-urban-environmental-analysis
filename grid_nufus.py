import rasterio
from rasterio.mask import mask
import json

# Mahmutlar pilot sınırını yükle
with open("mahmutlar_pilot_sinir.geojson") as f:
    sinir = json.load(f)

if sinir["type"] == "FeatureCollection":
    geometri = [sinir["features"][0]["geometry"]]
elif sinir["type"] == "Feature":
    geometri = [sinir["geometry"]]
else:
    geometri = [sinir]

with rasterio.open("trnufus.tif") as src:
    kesilmis, transform = mask(src, geometri, crop=True, nodata=0)
    worldpop_toplam = kesilmis.sum()

    tuik_resmi = 51222
    olcek_katsayisi = tuik_resmi / worldpop_toplam

    print(f"WorldPop ham toplam: {worldpop_toplam:.0f}")
    print(f"Ölçek katsayısı: {olcek_katsayisi:.3f}")

    olceklenmis_grid = kesilmis * olcek_katsayisi
    print(f"Ölçeklenmiş toplam (kontrol, 51222 olmalı): {olceklenmis_grid.sum():.0f}")
    