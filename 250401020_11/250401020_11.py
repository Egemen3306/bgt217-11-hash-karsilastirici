import hashlib
import json
import os
import sys
from datetime import datetime, timezone


def dosya_ozetleri_hesapla(dosya_yolu, parca_boyutu=4116):
    md5_nesnesi = hashlib.md5()
    sha1_nesnesi = hashlib.sha1()
    sha256_nesnesi = hashlib.sha256()
    toplam_bayt = 0

    with open(dosya_yolu, "rb") as dosya:
        while True:
            parca = dosya.read(parca_boyutu)
            if not parca:
                break
            md5_nesnesi.update(parca)
            sha1_nesnesi.update(parca)
            sha256_nesnesi.update(parca)
            toplam_bayt += len(parca)

    return {
        "dosya_yolu": dosya_yolu,
        "boyut_bayt": toplam_bayt,
        "md5": md5_nesnesi.hexdigest(),
        "sha1": sha1_nesnesi.hexdigest(),
        "sha256": sha256_nesnesi.hexdigest(),
    }


def butunluk_analizi_yap(dosya1_yolu, dosya2_yolu, parca_boyutu=4116):
    bulgular = []

    for yol in (dosya1_yolu, dosya2_yolu):
        if not os.path.isfile(yol):
            bulgular.append({
                "tur": "dosya_erisimi",
                "durum": "dosya_bulunamadi",
                "hedef": yol,
                "severity": "High",
                "oneri": "Hedef dosya yolunu ve okuma izinlerini kontrol edin; dogru dosyayi izole ortamda saglayin.",
            })

    if bulgular:
        return {
            "ogrenci_no": "250401020",
            "zaman_damgasi": datetime.now(timezone.utc).isoformat(),
            "parca_boyutu": parca_boyutu,
            "genel_durum": "değişiklik tespit edildi",
            "dosya_1": None,
            "dosya_2": None,
            "bulgular": bulgular,
        }

    ozet1 = dosya_ozetleri_hesapla(dosya1_yolu, parca_boyutu)
    ozet2 = dosya_ozetleri_hesapla(dosya2_yolu, parca_boyutu)

    eslesme_md5 = ozet1["md5"] == ozet2["md5"]
    eslesme_sha1 = ozet1["sha1"] == ozet2["sha1"]
    eslesme_sha256 = ozet1["sha256"] == ozet2["sha256"]
    tum_eslesmeler = eslesme_md5 and eslesme_sha1 and eslesme_sha256

    if tum_eslesmeler:
        genel_durum = "bütünlük korunmuş"
        bulgular.append({
            "tur": "dosya_butunlugu",
            "durum": genel_durum,
            "algoritma_eslesmeleri": {
                "md5": eslesme_md5,
                "sha1": eslesme_sha1,
                "sha256": eslesme_sha256,
            },
            "severity": "Low",
            "oneri": "MD5, SHA1 ve SHA256 ozetleri birebir eslesmektedir; ek mudahale gerekmez, referans ozet kaydini saklayin.",
        })
    else:
        genel_durum = "değişiklik tespit edildi"
        farkli_algoritmalar = []
        if not eslesme_md5:
            farkli_algoritmalar.append("MD5")
        if not eslesme_sha1:
            farkli_algoritmalar.append("SHA1")
        if not eslesme_sha256:
            farkli_algoritmalar.append("SHA256")

        bulgular.append({
            "tur": "dosya_butunlugu",
            "durum": genel_durum,
            "farkli_algoritmalar": farkli_algoritmalar,
            "algoritma_eslesmeleri": {
                "md5": eslesme_md5,
                "sha1": eslesme_sha1,
                "sha256": eslesme_sha256,
            },
            "severity": "High",
            "oneri": "Dosya iceriginde degisiklik veya bozulma tespit edildi; dosyayi guvenilir yedekle karsilastirin ve yetkisiz erisim loglarini inceleyin.",
        })

    if ozet1["boyut_bayt"] == 0 or ozet2["boyut_bayt"] == 0:
        bulgular.append({
            "tur": "dosya_boyutu",
            "durum": "bos_dosya_tespiti",
            "severity": "Medium",
            "oneri": "Bos (0 bayt) dosya tespit edildi; veri kaybi veya eksik aktarim olmadigini dogrulayin.",
        })

    return {
        "ogrenci_no": "250401020",
        "zaman_damgasi": datetime.now(timezone.utc).isoformat(),
        "parca_boyutu": parca_boyutu,
        "genel_durum": genel_durum,
        "dosya_1": ozet1,
        "dosya_2": ozet2,
        "bulgular": bulgular,
    }


def rapor_kaydet(rapor_verisi, cikti_dosyasi):
    with open(cikti_dosyasi, "w", encoding="utf-8") as json_dosyasi:
        json.dump(rapor_verisi, json_dosyasi, indent=2, ensure_ascii=False)


def main():
    if len(sys.argv) < 3:
        print("Kullanim: python3 250401020_11.py <dosya1> <dosya2> [cikti.json] [parca_boyutu]")
        sys.exit(1)

    dosya1 = sys.argv[1]
    dosya2 = sys.argv[2]
    cikti_dosyasi = sys.argv[3] if len(sys.argv) >= 4 else "250401020_11_cikti.json"
    parca_boyutu = int(sys.argv[4]) if len(sys.argv) >= 5 else 4116

    rapor = butunluk_analizi_yap(dosya1, dosya2, parca_boyutu)
    rapor_kaydet(rapor, cikti_dosyasi)
    print(json.dumps(rapor, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()