from shapely.geometry import Polygon, mapping
import json

# PILOT / YAKLAŞIK MAHMUTLAR SINIRI
# Bu koordinatlar resmi idari sınır değildir.
# Yalnızca yöntemi test etmek için kullanılacaktır.

coordinates = [
    (32.070, 36.505),  # kuzeybatı
    (32.095, 36.510),  # kuzey
    (32.125, 36.505),  # kuzeydoğu
    (32.135, 36.485),  # doğu
    (32.120, 36.470),  # güneydoğu
    (32.085, 36.468),  # güneybatı
    (32.065, 36.485),  # batı
]

polygon = Polygon(coordinates)

geojson = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {
                "name": "Mahmutlar Pilot Alanı",
                "boundary_type": "approximate_pilot"
            },
            "geometry": mapping(polygon)
        }
    ]
}

with open(
    "mahmutlar_pilot_sinir.geojson",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        geojson,
        f,
        ensure_ascii=False,
        indent=2
    )

print("Mahmutlar pilot sınırı oluşturuldu.")
print("Dosya: mahmutlar_pilot_sinir.geojson")
print("Alan tipi: YAKLAŞIK / PİLOT")