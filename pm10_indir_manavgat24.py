import cdsapi

dataset = "cams-europe-air-quality-reanalyses"

request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],
    "type": ["validated_reanalysis"],
    "year": ["2024"],
    "month": ["08"],
    "area": [37.0, 31.2, 36.5, 31.7],
    "data_format": "netcdf"
}

client = cdsapi.Client()

client.retrieve(
    dataset,
    request
).download("cams_manavgat_agustos24_yeni.nc")

print("Manavgat Ağustos 2024 CAMS PM10 verisi doğru alanla indirildi.")