import cdsapi

dataset = "cams-europe-air-quality-forecasts"

request = {
    "variable": ["particulate_matter_10um"],
    "model": ["ensemble"],
    "level": ["0"],
    "type": ["analysis"],

    "date": ["2026-06-01/2026-06-30"],

    "leadtime_hour": ["0"],

    "time": [
        "00:00", "01:00", "02:00", "03:00",
        "04:00", "05:00", "06:00", "07:00",
        "08:00", "09:00", "10:00", "11:00",
        "12:00", "13:00", "14:00", "15:00",
        "16:00", "17:00", "18:00", "19:00",
        "20:00", "21:00", "22:00", "23:00"
    ],

    "area": [36.4, 32.15, 36.15, 32.45],

    "data_format": "netcdf",
}

client = cdsapi.Client()

client.retrieve(
    dataset,
    request
).download("cams_gazipasa_haziran26_24saat.nc")

print("Gazipaşa Haziran 2026 CAMS indirildi.")