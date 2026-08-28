import cdsapi

dataset = "cams-europe-air-quality-forecasts"

request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],
    "type": ["analysis"],

    # SİM ile aynı dönem
    "date": ["2026-08-01/2026-08-28"],

    "leadtime_hour": ["0"],

    # Günün TÜM saatleri
    "time": [
        "00:00", "01:00", "02:00", "03:00",
        "04:00", "05:00", "06:00", "07:00",
        "08:00", "09:00", "10:00", "11:00",
        "12:00", "13:00", "14:00", "15:00",
        "16:00", "17:00", "18:00", "19:00",
        "20:00", "21:00", "22:00", "23:00"
    ],

    # Muratpaşa / Antalya merkez çevresi
    "area": [37.05, 30.55, 36.75, 30.85],

    "data_format": "netcdf",
}

client = cdsapi.Client()

client.retrieve(
    dataset,
    request
).download("cams_muratpasa_agustos26_24saat.nc")

print("Muratpaşa Ağustos 2026 CAMS indirildi.")