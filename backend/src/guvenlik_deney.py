"""Yerel, sentetik e-posta entegrasyon deneyi; Gmail bağlantısı kurulmaz."""
from base64 import urlsafe_b64encode
from src.egitim import modeli_yukle
from src.eposta_analiz import baslik, govde
from src.posta_risk import incele

PASS = 'mx.google.com; spf=pass; dkim=pass; dmarc=pass'
# Etiket: 0 normal, 1 sentetik dolandırıcılık senaryosu.
SENARYOLAR = [
    ('Normal toplantı', 0, 'Toplantı', 'Yarın saat 10.00 toplantımız var.', PASS, None),
    ('Normal bülten', 0, 'Haftalık bülten', 'Yeni duyurular: https://haber.example.org/bulten', PASS, None),
    ('Sentetik hesap uyarısı', 1, 'Test hesap uyarısı', 'Sentetik dolandırıcılık örneği: hesap doğrulama talebi.', PASS, None),
    ('DMARC başarısız', 1, 'Test mesajı', 'Sentetik sahte gönderici senaryosu.', 'mx.google.com; spf=fail; dkim=fail; dmarc=fail', 'Yüksek'),
    ('IP bağlantısı', 1, 'Test bağlantısı', 'Sentetik risk örneği: https://192.0.2.1/test', PASS, 'Yüksek'),
    ('Normal görünümlü risk senaryosu', 1, 'Bilgilendirme', 'Dosya hazır. https://example.org/test', PASS, None),
]

def paket(konu, metin, auth):
    return {'mimeType': 'text/plain', 'body': {'data': urlsafe_b64encode(metin.encode('utf-8')).decode('ascii')}, 'headers': [{'name': 'From', 'value': 'test@example.com'}, {'name': 'Subject', 'value': konu}, {'name': 'Authentication-Results', 'value': auth}]}

def main():
    model = modeli_yukle()
    dogru = kacirilan = dusuk_risk = kural_hatasi = 0
    for ad, etiket, konu, metin, auth, beklenen in SENARYOLAR:
        p = paket(konu, metin, auth)
        girdi = (baslik(p, 'Subject') + ' ' + ' '.join(govde(p).split())).strip()[:10000]
        skor = float(model.decision_function([girdi])[0])
        tahmin = int(skor > 0)
        seviye, _, _, _, notlar = incele(p, skor)
        dogru += int(tahmin == etiket)
        kacirilan += int(etiket == 1 and tahmin == 0)
        dusuk_risk += int(etiket == 1 and seviye == 'Düşük')
        hata = (beklenen is not None and seviye != beklenen) or (tahmin == 1 and seviye == 'Düşük')
        kural_hatasi += int(hata)
        print(f'\n{ad} | Etiket: {etiket} | Tahmin: {tahmin} | Skor: {skor:+.6f} | Öncelik: {seviye}')
        print('Model:', 'Doğru' if tahmin == etiket else 'Hatalı', '| Kural:', 'HATA' if hata else ('Geçti' if beklenen or tahmin else 'Gözlem'))
        for not_ in notlar:
            print(' -', not_)
    print(f'\nModel eşleşmesi: {dogru}/{len(SENARYOLAR)} | Kaçırılan sentetik risk: {kacirilan} | Düşük öncelikli risk: {dusuk_risk} | Kural hatası: {kural_hatasi}')
    print('Bu küçük sentetik deney genel model başarısını ölçmez. Başlık sonuçları simüle edilmiştir.')
    return int(kural_hatasi > 0)

if __name__ == '__main__':
    raise SystemExit(main())
