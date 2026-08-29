import requests
import json

sorgu = """
[out:json][timeout:60];

(
  relation["boundary"="administrative"]["name"~"Mahmutlar", i](36.70,31.95,36.90,32.20);
  way["boundary"="administrative"]["name"~"Mahmutlar", i](36.70,31.95,36.90,32.20);
);

out tags center geom;
"""

# Birinci sunucu çalışmazsa ikinciyi deneyebilmek için
urls = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter"
]

veri = None

for url in urls:

    print("\nDeneniyor:", url)

    try:
        yanit = requests.post(
            url,
            data={"data": sorgu},
            timeout=90
        )

        print("HTTP durum kodu:", yanit.status_code)
        print("Content-Type:", yanit.headers.get("content-type"))

        # Başarısızsa cevabın ilk kısmını göster
        if yanit.status_code != 200:
            print("Sunucu cevabı:")
            print(yanit.text[:500])
            continue

        # Gerçekten JSON mu?
        try:
            veri = yanit.json()
            print("JSON başarıyla alındı.")
            break

        except Exception:
            print("Sunucu JSON döndürmedi.")
            print("Cevabın ilk 500 karakteri:")
            print(yanit.text[:500])

    except Exception as e:
        print("Bağlantı hatası:", e)


if veri is None:
    print("\nHiçbir Overpass sunucusundan geçerli JSON alınamadı.")
    raise SystemExit()


elements = veri.get("elements", [])

print("\n=========================")
print("BULUNAN ELEMAN SAYISI")
print("=========================")

print(len(elements))


print("\n=========================")
print("BULUNAN KAYITLAR")
print("=========================")

for i, eleman in enumerate(elements, start=1):

    tags = eleman.get("tags", {})

    print(f"\n--- Kayıt {i} ---")
    print("Tür:", eleman.get("type"))
    print("OSM ID:", eleman.get("id"))
    print("Ad:", tags.get("name"))
    print("Boundary:", tags.get("boundary"))
    print("Admin level:", tags.get("admin_level"))
    print("Place:", tags.get("place"))


with open(
    "mahmutlar_osm_sinir_kontrol.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        veri,
        f,
        ensure_ascii=False,
        indent=2
    )

print("\nHam veri mahmutlar_osm_sinir_kontrol.json olarak kaydedildi.")