import cdsapi

dataset = "cams-europe-air-quality-reanalyses"

request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],

    # 2024 VALIDATED REANALYSIS
    "type": ["validated_reanalysis"],

    # Reanalysis'te tarih böyle seçiliyor
    "year": ["2024"],
    "month": ["08"],

    # Muratpaşa / Antalya merkez çevresi
    "area": [37.05, 30.55, 36.75, 30.85],

    "data_format": "netcdf"
}

client = cdsapi.Client()

client.retrieve(
    dataset,
    request
).download("cams_muratpasa_agustos24.nc")

print("Muratpaşa Ağustos 2024 CAMS indirildi.")