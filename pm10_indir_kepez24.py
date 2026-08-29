import cdsapi

dataset = "cams-europe-air-quality-reanalyses"

request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],
    "type": ["validated_reanalysis"],
    "year": ["2024"],
    "month": ["08"],
    "area": [37.2, 30.4, 36.7, 31.0],
    "data_format": "netcdf"
}

client = cdsapi.Client()

client.retrieve(
    dataset,
    request
).download("cams_kepez_agustos24.nc")

print("Kepez Ağustos 2024 CAMS PM10 verisi indirildi.")