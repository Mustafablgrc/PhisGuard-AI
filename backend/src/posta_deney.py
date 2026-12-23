"""E-posta modeli adayı. Yalnızca train ile çalışır, Gmail'e bağlanmaz."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from src.egitim import modeli_yukle
from src.veri import veri_yukle, PROJE_DIZINI

HEDEF = PROJE_DIZINI / "models" / "posta_aday_v3.joblib"

# Öğretim amaçlı özgün normal örnekler. Kullanıcının posta kutusundan alınmamıştır.
EK = """Haftalık kitap bülteni Yeni çıkan eserleri ve okur yorumlarını keşfedin. https://kitap.example/bulten
Yeni sezon kataloğu Üyelere özel indirimler uygulamada listelendi. Bildirim ayarlarınızı profilinizden yönetebilirsiniz.
İstek listenizdeki albümün fiyatı düştü. Mağazadaki diğer indirimleri inceleyin. https://muzik.example/
Bahar kampanyası başladı. Seçili ürünlerde ikinci ürüne yüzde 20 indirim. Kampanya koşulları mağazamızda.
Etkinlik özeti Bu hafta öğrenci üyeler için ücretsiz gösterimler var. https://sinema.example/program
Sezon sonu fırsatları Üyelere özel ücretsiz teslimat kampanyamız pazar gününe kadar sürüyor.
Hesabınızda yeni oturum açıldı. Bu işlem size aitse başka bir işlem yapmanız gerekmez.
Hesap ayarlarınız güncellendi. Güvenlik geçmişini uygulamanın ayarlar bölümünden inceleyebilirsiniz.
Kurtarma e-posta adresiniz değiştirildi. Bu bildirim hesap güvenliğiniz için gönderildi.
Cihaz bildirimi Telefonunuzdan giriş yaptınız. Tanıdığınız cihazları profilinizde yönetebilirsiniz.
Hesap güvenliği özeti Bu ay iki farklı cihazda oturum açtınız. Şifrenizi kimseyle paylaşmayın.
Bir yakınınız sizi kurtarma kişisi olarak eklemek istiyor. Bu isteği hesap ayarlarınızdan yönetebilirsiniz.
Ödeme makbuzu Aboneliğiniz yenilendi. Faturanızı sipariş geçmişinizden indirebilirsiniz.
Aylık işlem özeti Kartınızla yapılan alışverişleri mobil uygulamada görüntüleyebilirsiniz.
Otomatik ödeme talimatınız kapsamında faturanız ödendi. Bu ileti bilgi amaçlıdır.
Teslimat güncellemesi Siparişiniz teslim edildi. Deneyiminizi değerlendirebilirsiniz.
Paketinizin kullanım süresi yarın sona eriyor. Kalan haklarınızı uygulamada görebilirsiniz.
Abonelik tercihleri Kampanya e-postalarını almak istemiyorsanız ayarlarınızı güncelleyin. https://posta.example/tercihler
Your weekly order summary is ready. View purchase history in the app.
New device notification. No action is needed if this was you.
Your monthly subscription was renewed. You can find your receipt in billing settings.
Product updates Read our latest release notes and documentation. https://docs.example/news
Weekly newsletter New courses are available in your library.
A security setting was changed. Review recent activity in your account settings.""".splitlines()


def egit(taban, x, y, ekle):
    if ekle:
        x = list(x) + EK
        y = list(y) + [0] * len(EK)
    return clone(taban).fit(x, y)


def calistir():
    df = veri_yukle("train").reset_index(drop=True)
    x, y = df.text, df.label_id.astype(int).to_numpy()
    posta = df.channel.str.lower().eq("email").to_numpy()
    if set(y[posta]) != {0, 1}:
        raise ValueError("E-posta alt kümesinde iki sınıf gerekli.")
    taban = modeli_yukle()
    tahmin = np.zeros((2, len(df)), dtype=int)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    for tur, (tr, va) in enumerate(cv.split(x, y, df.template_id), 1):
        print(f"Tur {tur}/5", flush=True)
        for i in (0, 1):
            m = egit(taban, x.iloc[tr], y[tr], i)
            tahmin[i, va] = m.predict(x.iloc[va])
    satirlar = []
    for i, ad in enumerate(["V2", "V3 aday"]):
        a, b = y[posta], tahmin[i, posta]
        tn, fp, fn, tp = confusion_matrix(a, b, labels=[0, 1]).ravel()
        satirlar.append(
            dict(
                Model=ad,
                FP=int(fp),
                FN=int(fn),
                FPR=round(100 * fp / (tn + fp), 2),
                Recall=round(100 * tp / (tp + fn), 2),
                MakroF1=round(100 * f1_score(a, b, average="macro"), 2),
            )
        )
    rapor = pd.DataFrame(satirlar)
    print(rapor.to_string(index=False))
    once, sonra = satirlar
    uygun = sonra["FP"] < once["FP"] and sonra["FN"] <= once["FN"]
    klasor = PROJE_DIZINI / "reports"
    klasor.mkdir(exist_ok=True)
    rapor.to_csv(klasor / "posta_v3.csv", index=False)
    # Tek paket kullanarak eski adayın yeni sonuçla karışmasını engelle.
    paket = {"model": egit(taban, x, y, True) if uygun else None, "sonuc": satirlar}
    tmp = HEDEF.with_suffix(".tmp")
    joblib.dump(paket, tmp)
    tmp.replace(HEDEF)
    print(
        "Gmail için V3 adayı seçildi."
        if uygun
        else "Ölçüt sağlanmadı. Gmail için V2 korunuyor."
    )
    print("Bunlar eğitim kümesindeki e-postaların grup doğrulama sonuçlarıdır.")


if __name__ == "__main__":
    calistir()
