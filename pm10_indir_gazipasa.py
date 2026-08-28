import cdsapi

dataset = "cams-europe-air-quality-reanalyses"
request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],
    "type": ["validated_reanalysis"],
    "year": ["2024"],
    "month": ["08"],
    "area": [36.4, 32.15, 36.15, 32.45],
}

client = cdsapi.Client()
client.retrieve(dataset, request).download()