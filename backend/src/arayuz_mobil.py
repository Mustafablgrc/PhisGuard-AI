"""PhisGuard AI • Streamlit arayüzü. Proje kökünden çalıştırın."""

import altair as alt
from src.posta_risk import incele
from datetime import datetime
from html import escape
import re

import pandas as pd
import streamlit as st
from src.egitim import modeli_yukle
from src.tahmin import mesaj_analiz_et
from src.aciklama import tahmini_acikla
from src.veri import PROJE_DIZINI, veri_yukle

st.set_page_config(page_title="PhisGuard AI", page_icon="🛡️", layout="wide")
YESIL, KIRMIZI = "#36D6B0", "#FF788B"
RAPOR = PROJE_DIZINI / "reports"
SAYFALAR = {
    "Ana Panel": "dashboard",
    "Mesaj Analizi": "search",
    "E-posta Analizi": "mail",
    "Mobil Mesajlar": "smartphone",
    "Model Performansı": "monitoring",
    "Veri Analizi": "bar_chart",
    "Proje Hakkında": "info",
}
S = st.session_state


def tasarimi_yukle():
    st.markdown(
        """
<style>
.stApp {background:#090f1c;color:#edf4ff}
[data-testid="stSidebar"] {background:#0e1728;border-right:1px solid #223248}
[data-testid="stSidebar"] button {justify-content:flex-start;border-radius:11px;padding:.65rem 1rem}
[data-testid="stSidebar"] button[kind="secondary"] {background:transparent;border-color:transparent}
[data-testid="stSidebar"] button:hover {border-color:#28d1b5}
[data-testid="stSidebar"] button[kind="primary"] {background:#133934;color:#65efd1;border-color:#246159}
[data-testid="stAppDeployButton"],.stAppDeployButton {display:none}
.block-container {max-width:1280px;padding-top:4.5rem}
h1,h2,h3 {letter-spacing:-.025em}
.brand {display:flex;align-items:center;gap:12px;font-size:1.65rem;font-weight:750;margin:0 0 1.5rem}
.brand b,.mint {color:#36d6b0}
.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,185px),1fr));gap:14px;margin:10px 0 22px}
.tile,.result {padding:20px;border:1px solid #273951;border-radius:16px;background:#111d30}
.tile span,.muted {color:#a8bbd1;font-size:.94rem}
.tile strong {display:block;font-size:1.85rem;line-height:1.3;margin-top:6px;font-variant-numeric:tabular-nums}
.ring {width:184px;height:184px;border-radius:50%;display:grid;place-items:center;margin:15px auto}
.ring div {background:#101a2c;border-radius:50%;width:78%;height:78%;display:grid;place-content:center;text-align:center}
.row {display:flex;gap:12px;justify-content:space-between;align-items:center;margin:12px 0;overflow-wrap:anywhere}
.row b {font-variant-numeric:tabular-nums;white-space:nowrap}
.track {height:7px;background:#26374d;border-radius:8px;overflow:hidden;margin-bottom:16px}
.track div {height:100%;border-radius:8px}
.result {border-color:var(--tone);background:linear-gradient(110deg,var(--wash),#101b2c);margin-top:10px}
.result strong {font-size:1.45rem;color:var(--tone)}
.axis {height:9px;margin:18px 0 8px;background:linear-gradient(90deg,#36d6b0,#435169,#ff788b);position:relative;border-radius:8px}
.axis:before,.axis i {position:absolute;top:-5px;left:50%;height:19px;width:2px;background:white}
.axis:before {content:'';opacity:.6}
.axis i {width:7px;border-radius:6px;box-shadow:0 0 0 2px #0c1422;transform:translateX(-50%)}
</style>""",
        unsafe_allow_html=True,
    )


def html(icerik):
    # Bu yardımcıya yalnız sabit veya HTML için kaçış uygulanmış değerler verilir.
    st.markdown(icerik, unsafe_allow_html=True)


def sayi(x):
    return f"{x:,}".replace(",", ".")


def yuzde(x):
    return f"%{x:.2f}".replace(".", ",")


def kartlar(*kart):
    html(
        '<div class="cards">'
        + "".join(
            f'<div class="tile"><span>{escape(ad)}</span><strong style="color:{renk}">{escape(deger)}</strong></div>'
            for ad, deger, renk in kart
        )
        + "</div>"
    )


@st.cache_resource
def model_getir():
    return modeli_yukle()


def oturumu_baslat():
    for anahtar, deger in dict(
        sayfa="Ana Panel",
        gecmis=[],
        posta_cache={},
        posta_son=None,
        posta_hata="",
        sonuc=None,
        aciklama=None,
    ).items():
        S.setdefault(anahtar, deger)


def sayfa_basligi(baslik, aciklama):
    st.title(baslik)
    st.caption(aciklama)


def git(ad):
    S.sayfa = ad


def yan_menu():
    with st.sidebar:
        html("""<div class="brand"><svg width="42" height="46" viewBox="0 0 42 46">
<path d="M21 2L39 9V21Q38 36 21 44Q4 36 3 21V9Z" fill="#103e46" stroke="#36d6b0" stroke-width="2"/>
<path d="M14 32V13H23A6 6 0 0 1 23 25H14" fill="none" stroke="#efffff" stroke-width="4"/>
<path d="M21 31L25 35L34 24" fill="none" stroke="#36d6b0" stroke-width="3"/>
</svg><div>PhisGuard <b>AI</b></div></div>""")
        for i, (ad, simge) in enumerate(SAYFALAR.items()):
            if i in (0, 4):
                st.caption("GENEL" if i == 0 else "RAPORLAR VE BİLGİ")
            st.button(
                ad,
                icon=f":material/{simge}:",
                width="stretch",
                type="primary" if S.sayfa == ad else "secondary",
                on_click=git,
                args=(ad,),
            )
        st.divider()
        html('<span class="mint">● Model aktif</span>')
        st.write("**Linear SVM** · Hibrit TF-IDF")
        st.caption("PhisGuard AI V3 · Mustafa Bulğurcu")
    return S.sayfa


def temizle():
    S.gecmis = []
    S.pop("son_kontrol", None)
    S.posta_cache = {}
    S.posta_son = None
    S.posta_hata = ""
    S.sonuc = S.aciklama = None
    S.pop("girdi", None)


def ana_panel():
    sayfa_basligi("Kontrol Paneli", "Bu oturumda analiz ettiğiniz mesajlar")
    aktif = mobil_guncelle()
    toplam = len(S.gecmis)
    risk = sum(k["Şüpheli"] for k in S.gecmis)
    oran = 100 * risk / toplam if toplam else 0
    kartlar(
        ("Toplam analiz", sayi(toplam), "white"),
        ("Normal", sayi(toplam - risk), YESIL),
        ("Şüpheli", sayi(risk), KIRMIZI),
        ("Şüpheli oranı", yuzde(oran) if toplam else "—", "white"),
    )
    sol, sag = st.columns(2)
    with sol.container(border=True):
        st.subheader("Analiz dağılımı")
        dolgu = f"conic-gradient({KIRMIZI} {oran}%,{YESIL} 0)" if toplam else "#26374d"
        html(
            f'<div class="ring" style="background:{dolgu}"><div><strong style="font-size:2rem">{sayi(toplam)}</strong>Analiz</div></div>'
            f'<div class="row"><b style="color:{YESIL}">● Normal · {toplam-risk}</b><b style="color:{KIRMIZI}">● Şüpheli · {risk}</b></div>'
        )
    with sag.container(border=True):
        st.subheader("Sistem durumu")
        for i, ad in enumerate(
            [
                "Yapay zekâ modeli",
                "Metin ön işleme",
                "Karar açıklaması",
                "Gmail",
                "Mobil API",
            ]
        ):
            durum = "Hazır" if i < 3 else "Bağlı değil"
            if i == 3:
                durum = (
                    "Hata"
                    if S.posta_hata
                    else (
                        "Kontrol edilmedi"
                        if not S.posta_son
                        else "Son tarama " + S.posta_son[2]
                    )
                )
            if i == 4:
                durum = "Hazır" if aktif else "Erişilemiyor"
            renk = (
                YESIL
                if (i == 4 and aktif)
                or i < 3
                or (i == 3 and S.posta_son and not S.posta_hata)
                else "#edc078"
            )
            html(f'<div class="row">{ad}<b style="color:{renk}">{durum}</b></div>')
        st.button(
            "Yeni mesaj analizi",
            type="primary",
            width="stretch",
            on_click=git,
            args=("Mesaj Analizi",),
        )
    st.subheader("Analiz geçmişi")
    st.caption(
        "Mobil API sonuçları oturuma bir kez aktarılır. Temizleme yalnızca bu oturumu etkiler. Geçmişe mesaj metni eklenmez."
    )
    if toplam:
        st.dataframe(
            pd.DataFrame(S.gecmis[::-1]).drop(columns="Şüpheli"),
            hide_index=True,
            width="stretch",
        )
        st.button("Geçmişi ve sayaçları temizle", on_click=temizle)
    else:
        st.info("İlk analizden sonra sonuçlar burada görünecek.")
    with st.expander("Model özeti"):
        st.write(
            "Hibrit TF-IDF, sözcük ve karakter örüntülerini birleştirir. Linear SVM bu özelliklerle tahmin üretir."
        )
        st.caption("Sentetik verilerle eğitilen model hatalı tahmin yapabilir.")


def sonucu_temizle():
    S.sonuc = S.aciklama = None


def katkilar(liste, renk, sinir):
    if not liste:
        st.caption("Bu yönde kelime katkısı bulunamadı.")
    for ifade, agirlik in liste:
        ad = str(ifade).replace("url_baglantisi", "Web bağlantısı")
        ad = re.sub(r"\bsayi\b", "[sayı]", ad)
        html(
            f'<div class="row"><span>{escape(ad)}</span><b style="color:{renk}">{agirlik:+.5f}</b></div>'
            f'<div class="track"><div style="width:{100*abs(agirlik)/sinir:.3f}%;background:{renk}"></div></div>'
        )


def karar_goster(sonuc, aciklama):
    risk = sonuc["tahmin"] == 1
    skor = float(aciklama["karar_skoru"])
    renk, fon = (KIRMIZI, "#381c2b") if risk else (YESIL, "#0c3432")
    baslik = "Dolandırıcılık şüphesi" if risk else "Normal mesaj tahmini"
    uyari = (
        "Göndericiyi bağımsız bir kanaldan doğrulayın."
        if risk
        else "Model şüphe tespit etmedi. Bu sonuç mesajın güvenli olduğunu garanti etmez."
    )
    html(
        f'<div class="result" style="--tone:{renk};--wash:{fon}"><strong>{baslik}</strong><p>{uyari}</p>'
        f'<div class="row">SVM karar skoru<b>{skor:+.5f}</b></div>'
        f'<div class="axis"><i style="left:{50+48*max(-1,min(1,skor))}%"></i></div>'
        '<div class="row muted"><span>Normal · −1 ve altı</span><span>0</span><span>Şüpheli · +1 ve üstü</span></div></div>'
    )
    st.caption("Sıfır karar eşiğidir. Skor olasılık veya güven yüzdesi ifade etmez.")
    st.subheader("Kararı etkileyen ifadeler")
    arti, eksi = list(aciklama["supheli_ifadeler"]), list(aciklama["normal_ifadeler"])
    sinir = max([abs(v) for _, v in arti + eksi] + [1e-12])
    for sutun, ad, liste, renk in zip(
        st.columns(2), ["Şüpheli yönde", "Normal yönde"], [arti, eksi], [KIRMIZI, YESIL]
    ):
        with sutun.container(border=True):
            st.write(f"**{ad}**")
            katkilar(liste, renk, sinir)
    st.caption(
        "Çubuklar iki sütunda aynı ölçektedir. Gösterilen ifadeler kelime katkılarının bir bölümüdür."
    )
    with st.expander("Matematiksel karar detayları"):

        a, b = st.columns(2)

        a.metric("Kelime katkısı", f"{aciklama['kelime_katkisi']:+.5f}")

        b.metric("Karakter katkısı", f"{aciklama['karakter_katkisi']:+.5f}")

        a.metric("Sabit terim", f"{aciklama['sabit_terim']:+.5f}")

        b.metric("Karar skoru", f"{aciklama['karar_skoru']:+.5f}")

        st.caption(
            "Pozitif skor şüpheli, negatif skor normal "
            "mesaj yönündeki tahmini gösterir. "
            "Karar skoru bir olasılık yüzdesi değildir."
        )


def mesaj_analizi(model):
    sayfa_basligi("Mesaj Analizi", "SMS, WhatsApp veya e-posta metnini inceleyin.")
    mesaj = st.text_area(
        "Mesaj içeriği",
        height=150,
        max_chars=10000,
        key="girdi",
        placeholder="Mesajı buraya yazın…",
        on_change=sonucu_temizle,
    )
    st.caption("Kişisel bilgilerinizi ve gerçek doğrulama kodlarınızı paylaşmayın.")
    if st.button("Mesajı analiz et", type="primary", width="stretch"):
        if not mesaj.strip():
            st.warning("Lütfen bir mesaj girin.")
            return
        with st.spinner("Mesaj inceleniyor…"):
            sonuc = mesaj_analiz_et(model, mesaj)
            aciklama = tahmini_acikla(model, mesaj)
            S.sonuc, S.aciklama = sonuc, aciklama
            risk = int(sonuc["tahmin"] == 1)
            S.gecmis.append(
                {
                    "Analiz": len(S.gecmis) + 1,
                    "Kaynak": "Manuel",
                    "Saat": datetime.now().strftime("%H:%M:%S"),
                    "Tahmin": "Şüpheli" if risk else "Normal",
                    "Şüpheli": risk,
                    "Karar skoru": f'{aciklama["karar_skoru"]:+.5f}',
                }
            )
    if S.sonuc is not None and S.sonuc["mesaj"] == mesaj:
        karar_goster(S.sonuc, S.aciklama)


def cubuklar(df, ad, olcu, grup, gruplar, renkler, oran=False):
    # Uzun etiketler için yatay çubuklar ve tam adları gösteren bilgi kutuları.
    temel = alt.Chart(df).encode(
        y=alt.Y(
            ad, type="nominal", sort=None, title=None, axis=alt.Axis(labelLimit=280)
        ),
        x=alt.X(
            olcu,
            type="quantitative",
            title=olcu,
            scale=alt.Scale(
                domain=[0, 110] if oran else [0, max(1, df[olcu].max() * 1.22)]
            ),
            axis=(
                alt.Axis(values=[0, 20, 40, 60, 80, 100])
                if oran
                else alt.Axis(tickMinStep=1)
            ),
        ),
        tooltip=[ad, grup, olcu] if ad != grup else [ad, olcu],
    )
    bar = temel.mark_bar(cornerRadiusEnd=5, size=18).encode(
        color=alt.Color(
            grup,
            type="nominal",
            scale=alt.Scale(domain=gruplar, range=renkler),
            legend=None,
        )
    )
    deger = temel.mark_text(align="left", dx=5, color="#dae7fa").encode(
        text=alt.Text(olcu, type="quantitative", format=".2f" if oran else ".0f")
    )
    grafik = (
        (bar + deger)
        .properties(height=max(110, 34 * len(df)), background="#101a2c")
        .configure_axis(
            labelColor="#cad8ed",
            titleColor="#cad8ed",
            gridColor="#273952",
            labelFontSize=12,
        )
        .configure_view(stroke=None)
    )
    st.altair_chart(grafik, theme=None, width="stretch")


def tablo(df):
    adlar = {
        "Yontem": "Yöntem",
        "Agirlik": "Sınıf ağırlığı",
        "Accuracy": "Doğruluk (%)",
        "Precision": "Kesinlik (%)",
        "Recall": "Duyarlılık (%)",
        "F1": "F1 (%)",
        "Macro F1": "Makro F1 (%)",
        "FPR": "Yanlış alarm (%)",
        "FP": "Yanlış alarm",
        "FN": "Kaçırılan",
        "Std": "Std. sapma",
    }
    df = df.copy()
    if "Agirlik" in df:
        df["Agirlik"] = (
            df["Agirlik"].fillna("Yok").replace({"None": "Yok", "balanced": "Dengeli"})
        )
    st.dataframe(df.rename(columns=adlar).round(2), hide_index=True, width="stretch")


def model_performansi():
    sayfa_basligi(
        "Model Performansı",
        "Eğitim kümesinde şablon bazlı 5 katlı çapraz doğrulama · Model seçimi",
    )
    try:
        opt = pd.read_csv(RAPOR / "optimizasyon_sonuclari.csv").sort_values(
            "Macro F1", ascending=False
        )
        deney = pd.read_csv(RAPOR / "v2_deney_sonuclari.csv").sort_values(
            "Macro F1", ascending=False
        )
        en = opt.iloc[0]
        st.subheader("V2 · Optimizasyon sonrası · Hibrit Linear SVM")
        st.caption(
            f"C = {en['C']:g}  ·  Sınıf ağırlığı = {en['Agirlik']}  ·  Seçim ölçütü = Makro F1"
        )
        kartlar(
            *[
                (ad, yuzde(en[k]), YESIL if k == "Macro F1" else "white")
                for ad, k in zip(
                    ["Doğruluk", "Kesinlik", "Duyarlılık", "Makro F1"],
                    ["Accuracy", "Precision", "Recall", "Macro F1"],
                )
            ]
        )
        st.write(
            f"**{int(en['FP'])} yanlış alarm**  ·  **{int(en['FN'])} kaçırılan dolandırıcılık**  ·  Yanlış alarm oranı {yuzde(en['FPR'])}"
        )
        st.caption(
            "Bu değerler bağımsız test başarısını göstermez. Makro F1 iki sınıfın F1 skorlarına eşit ağırlık verir."
        )
        st.subheader("Optimizasyon öncesi · Model karşılaştırması")
        grafik = deney.assign(Yapılandırma=deney.Yontem + " · " + deney.Model).rename(
            columns={"Macro F1": "Makro F1 (%)"}
        )
        cubuklar(
            grafik,
            "Yapılandırma",
            "Makro F1 (%)",
            "Yontem",
            ["Hibrit", "Karakter", "Kelime"],
            [YESIL, "#7daafd", "#b59df6"],
            True,
        )
        with st.expander("Deney sonuçlarını karşılaştır"):
            tablo(deney)
        with st.expander("Hiperparametre optimizasyonu"):
            tablo(opt)
        with st.expander("Ölçütler nasıl okunur?"):
            st.write(
                "Doğruluk tüm isabetlerin oranıdır. Kesinlik şüpheli tahminlerin, duyarlılık gerçek dolandırıcılık mesajlarının ne kadarının doğru tespit edildiğini gösterir. Yanlış alarm oranı normal mesajlar içinde şüpheli işaretlenenlerin payıdır."
            )
    except (
        FileNotFoundError,
        KeyError,
        IndexError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ):
        st.warning(
            "Deney veya optimizasyon raporu eksik. reports klasöründeki iki CSV dosyasını kontrol edin."
        )


@st.cache_data(show_spinner=False)
def egitim_ozeti(damga):
    df = veri_yukle("train").copy()
    df["Tür"] = df.label_id.map({0: "Normal", 1: "Dolandırıcılık"})
    df["Kanal"] = df.channel.replace(
        {"sms": "SMS", "email": "E-posta", "whatsapp": "WhatsApp"}
    )
    return df


def veri_grafigi(df, secim):
    turler = ["Normal", "Dolandırıcılık"]
    renkler = [YESIL, KIRMIZI]
    if secim == "Dolandırıcılık Senaryoları":
        veri = (
            df.loc[df.label_id == 1, "scenario"]
            .value_counts()
            .rename_axis("Senaryo")
            .reset_index(name="Mesaj")
        )
        veri["Senaryo"] = veri.Senaryo.str.replace("_", " ")
        veri["Tür"] = turler[1]
        cubuklar(veri, "Senaryo", "Mesaj", "Tür", turler, renkler)
    elif secim == "Kelime Frekansı":
        st.caption(
            "Her sınıfta en sık geçen 15 sözcük. Bağlantılar çıkarılır, en az üç harfli sözcükler sayılır."
        )
        for tur in turler:
            st.write(f"**{tur}**")
            kelime = (
                df.loc[df["Tür"] == tur, "text"]
                .str.replace(r"(?i)\S*\.\w{2,}\S*", " ", regex=True)
                .str.replace("İ", "i")
                .str.replace("I", "ı")
                .str.lower()
                .str.findall(r"[^\W\d_]{3,}")
                .explode()
            )
            veri = (
                kelime.value_counts()
                .head(15)
                .rename_axis("Kelime")
                .reset_index(name="Kullanım")
            )
            veri["Tür"] = tur
            cubuklar(veri, "Kelime", "Kullanım", "Tür", turler, renkler)
    elif secim == "Mesaj Uzunlukları":
        veri = (
            df.assign(Uzunluk=df.text.str.len())
            .groupby(["Tür", "Uzunluk"])
            .size()
            .reset_index(name="Adet")
        )
        grafik = (
            alt.Chart(veri)
            .mark_bar(opacity=0.75)
            .encode(
                x=alt.X("Uzunluk:Q", bin=alt.Bin(maxbins=30), title="Karakter sayısı"),
                y=alt.Y("sum(Adet):Q", title="Mesaj sayısı"),
                color=alt.Color("Tür:N", scale=alt.Scale(domain=turler, range=renkler)),
                tooltip=["Tür:N", "sum(Adet):Q"],
            )
            .properties(height=340)
        )
        st.altair_chart(grafik, width="stretch")
    elif secim == "URL Analizi":
        veri = (
            df.groupby("Tür")
            .has_url.mean()
            .mul(100)
            .reset_index(name="Bağlantı içeren mesaj (%)")
        )
        cubuklar(veri, "Tür", "Bağlantı içeren mesaj (%)", "Tür", turler, renkler, True)
    elif secim == "Kanal Dağılımı":
        veri = df.groupby(["Kanal", "Tür"]).size().reset_index(name="Mesaj")
        veri["Grup"] = veri.Kanal + " · " + veri["Tür"]
        cubuklar(veri, "Grup", "Mesaj", "Tür", turler, renkler)
    else:
        veri = df["Tür"].value_counts().rename_axis("Tür").reset_index(name="Mesaj")
        cubuklar(veri, "Tür", "Mesaj", "Tür", turler, renkler)


def veri_analizi():

    sayfa_basligi(
        "Veri Analizi", "Türkçe mesaj veri setinin istatistiksel özellikleri."
    )

    grafik_dizini = PROJE_DIZINI / "reports" / "grafikler"

    grafikler = {
        "Sınıf Dağılımı": "sinif_dagilimi.png",
        "Mesaj Uzunlukları": "mesaj_uzunluklari.png",
        "URL Analizi": "url_analizi.png",
        "Kelime Frekansı": "kelime_frekansi.png",
        "Kanal Dağılımı": "kanal_dagilimi.png",
        "Dolandırıcılık Senaryoları": "senaryo_dagilimi.png",
    }

    secim = st.selectbox("İncelenecek grafik", list(grafikler.keys()))

    dosya = grafik_dizini / grafikler[secim]

    try:
        yol = PROJE_DIZINI / "data" / "train.parquet"
        df = egitim_ozeti(yol.stat().st_mtime_ns if yol.exists() else 0)
        kartlar(
            ("Eğitim mesajı", sayi(len(df)), "white"),
            ("Normal", sayi((df.label_id == 0).sum()), YESIL),
            ("Dolandırıcılık", sayi((df.label_id == 1).sum()), KIRMIZI),
        )
        st.subheader(secim)
        veri_grafigi(df, secim)
    except (FileNotFoundError, KeyError, ValueError, AttributeError, ImportError):
        st.warning(
            "Eğitim verisinden grafik oluşturulamadı. Veri dosyasını ve sütunlarını kontrol edin."
        )
    if dosya.exists():
        with st.expander("Keşif defterindeki özgün grafik"):
            st.image(str(dosya), width="stretch")


def proje_hakkinda():

    sayfa_basligi("PhisGuard AI", "Yapay Zekâ Destekli Dolandırıcılık Tespit Sistemi")

    st.markdown("""
    ### Projenin Amacı

    Türkçe mesajları makine öğrenmesi yöntemleriyle
    analiz ederek olası dolandırıcılık girişimlerinin
    tespit edilmesine yardımcı olmaktır.

    ### Kullanılan Teknolojiler

    - Python
    - Scikit-learn
    - Pandas ve NumPy
    - Altair, Matplotlib ve Seaborn
    - FastAPI ve Uvicorn
    - Streamlit
    - Pytest
    - Joblib

    ### Makine Öğrenmesi

    - Hibrit TF-IDF
    - Linear Support Vector Machine
    - Şablon bazlı çapraz doğrulama
    - Hiperparametre optimizasyonu
    - Açıklanabilir yapay zekâ

    ### Veri Seti

    Oltanom Turkish Phishing Synthetic Dataset

    Toplam 7.781 sentetik Türkçe mesaj.

    [Veri seti kaynağı](https://huggingface.co/datasets/Oltanom/turkish-phishing-synthetic)

    Lisans: CC BY 4.0

    ### Geliştirici

    Mustafa Bulğurcu

    İskenderun Teknik Üniversitesi  
    Bilgisayar Mühendisliği  
    Mühendislikte Bilgisayar Uygulamaları
    """)

    st.warning(
        "Bu uygulama akademik bir prototiptir. "
        "Model sentetik verilerle eğitilmiştir ve "
        "hatalı tahminlerde bulunabilir."
    )


def posta_bilgisi(ileti):
    """Gmail zamanını yerel saate çevir. Başlıkları düz metin olarak göster."""
    from email.header import decode_header, make_header
    from src.eposta_analiz import baslik

    def oku(ad, varsayilan):
        ham = baslik(ileti["payload"], ad)
        try:
            ham = str(make_header(decode_header(ham)))
        except (LookupError, UnicodeError, ValueError):
            pass
        # Yön değiştirme karakterleri adresin yanıltıcı görünmesine yol açabilir.
        return (
            " ".join(re.sub(r"[\u202a-\u202e\u2066-\u2069]", "", ham).split())
            or varsayilan
        )

    try:
        tarih = datetime.fromtimestamp(int(ileti["internalDate"]) / 1000).strftime(
            "%d.%m.%Y %H:%M"
        )
    except (KeyError, TypeError, ValueError, OSError, OverflowError):
        tarih = "—"
    return {
        "Gönderen": oku("From", "Bilinmiyor"),
        "Konu": oku("Subject", "(Konusuz)"),
        "Geliş": tarih,
    }


@st.dialog("E-posta ayrıntıları", width="large")
def detay_ac(model, kimlik):
    from src.gmail import gmail_baglan
    from src.eposta_analiz import govde, baslik

    if st.get_option("server.address") != "127.0.0.1":
        return
    try:
        with gmail_baglan() as servis:
            ileti = (
                servis.users()
                .messages()
                .get(
                    userId="me",
                    id=kimlik,
                    format="full",
                    fields="payload,threadId,internalDate",
                )
                .execute()
            )
        bilgi = posta_bilgisi(ileti)
        parca = ileti["payload"]
        icerik = " ".join(govde(parca).split())
    except Exception as hata:
        st.error(
            f"İleti açılamadı ({type(hata).__name__}). Gelen kutusunu yeniden tarayın."
        )
        return
    st.caption("Konu")
    st.text(bilgi["Konu"])
    st.caption("Gönderen · Adresin gerçekliği doğrulanmadı")
    st.text(bilgi["Gönderen"])
    st.caption("Geliş · " + bilgi["Geliş"])
    konu_id = ileti.get("threadId", "")
    if re.fullmatch(r"[0-9a-fA-F]+", konu_id):
        st.link_button(
            "Gmail’de yazışmayı aç ↗", "https://mail.google.com/mail/#all/" + konu_id
        )
        st.caption("Birden çok hesabınız varsa Gmail’de taradığınız hesabı seçin.")
    st.divider()
    if not icerik:
        st.info("Okunabilir metin bulunamadı. Ekler incelenmedi.")
        return
    st.caption("Metin önizlemesi · En fazla 800 karakter · Bağlantılar açılmaz")
    st.text(icerik[:800] + ("…" if len(icerik) > 800 else ""))
    metin = (baslik(parca, "Subject") + " " + icerik).strip()[:10000]
    st.caption(
        "Açıklama konu ve gövdenin ilk 10.000 karakterine dayanır. İfadeler modelin tahminine katkı sağlar, tek başına dolandırıcılık kanıtı sayılmaz."
    )
    try:
        sonuc = mesaj_analiz_et(model, metin)
        aciklama = tahmini_acikla(model, metin)
    except Exception as hata:
        st.error(f"Karar açıklaması oluşturulamadı ({type(hata).__name__}).")
        return
    seviye, auth, alan, hedefler, nedenler = incele(parca, float(sonuc["karar_skoru"]))
    st.subheader("E-posta güvenlik göstergeleri")
    st.write("İnceleme önceliği · **" + seviye + "**")
    st.caption(
        "Gmail başlığında bildirilen sonuçlar. Bağımsız imza kontrolü yapılmaz. PASS güvenlik garantisi vermez."
    )
    kartlar(
        *[
            (
                k.upper(),
                v.upper(),
                YESIL if v == "pass" else KIRMIZI if v == "fail" else "#edc078",
            )
            for k, v in auth.items()
        ]
    )
    for neden in nedenler:
        st.text("• " + neden)
    st.caption("Gönderen alan adı")
    st.text(alan or "Belirlenemedi")
    st.caption(
        "Metin ve HTML içindeki bağlantı hedefleri · İlk 250.000 karakter taranır. Bağlantılar ziyaret edilmez."
    )
    st.text("\n".join(hedefler[:30]) or "Hedef bulunamadı")
    if len(hedefler) > 30:
        st.caption("İlk 30 alan adı gösteriliyor.")
    st.subheader("Metin modelinin tahmini")
    karar_goster(sonuc, aciklama)


def posta_listesi(model, satirlar):
    st.subheader("Gelen kutusu")
    gizli = st.toggle("Göndereni ve konuyu gizle", value=True)
    secim = st.radio(
        "Filtre", ["Tümü", "Şüpheli", "Normal", "Atlanan"], horizontal=True
    )
    secilen = [
        k
        for k in satirlar
        if secim == "Tümü"
        or k["Tahmin"] == secim
        or (secim == "Atlanan" and k["Tahmin"].startswith("Atlandı"))
    ]
    if not secilen:
        st.info("Bu filtreye uyan ileti yok.")
        return
    tablo = []
    for k in secilen:
        alanlar = ["Sıra", "Tahmin", "Öncelik", "DMARC", "Karar skoru", "Geliş"]
        if not gizli:
            alanlar.extend(["Gönderen", "Konu"])
        tablo.append({ad: k.get(ad, "—") for ad in alanlar})
    st.dataframe(pd.DataFrame(tablo), hide_index=True, width="stretch")
    # Seçim sıra numarasına değil Gmail kimliğine bağlı kalır.
    kayitlar = {k["_id"]: k for k in secilen}

    def ad(kimlik):
        k = kayitlar[kimlik]
        return f'{k["Sıra"]}. e-posta · {k["Tahmin"]}'

    sol, sag = st.columns([2, 1], vertical_alignment="bottom")
    import hashlib

    # Liste sırası değişirse önceki seçim yeni bir iletiye aktarılmaz.
    surum = hashlib.sha256("|".join(kayitlar).encode()).hexdigest()[:16]
    secenekler = {ad(k): k for k in kayitlar}
    secili = sol.selectbox(
        "İncelenecek e-posta", list(secenekler), key="posta_" + surum
    )
    kimlik = secenekler.get(secili)
    if sag.button("Ayrıntıları aç", width="stretch") and kimlik:
        detay_ac(model, kimlik)
    st.caption(
        "Ayrıntıları açtığınızda gönderen, konu ve mesajın bir bölümü görünür. Ekran paylaşımında dikkat edin."
    )


def posta_tara(model, adet):
    # Ham mesajları ve gönderen bilgilerini oturum geçmişinde saklama.
    from src.gmail import gmail_baglan
    from src.eposta_analiz import baslik, govde

    # Başlıklar sadece son tarama ekranında tutulur. Geçmişe aktarılmaz.
    eski = {k["_id"]: k for k in S.posta_son[0]} if S.posta_son else {}
    sonuclar = []
    yeni = 0
    with gmail_baglan() as servis:
        api = servis.users().messages()
        liste = api.list(userId="me", labelIds=["INBOX"], maxResults=adet).execute()
        for sira, kayit in enumerate(liste.get("messages", []), 1):
            kimlik = kayit["id"]
            onceki = S.posta_cache.get(kimlik)
            satir = {"Sıra": sira, "_id": kimlik}
            try:
                if onceki is not None:
                    if kimlik in eski and "Gönderen" in eski[kimlik]:
                        satir.update(
                            {
                                ad: eski[kimlik][ad]
                                for ad in ("Gönderen", "Konu", "Geliş")
                            }
                        )
                    else:
                        bilgi = api.get(
                            userId="me",
                            id=kimlik,
                            format="metadata",
                            metadataHeaders=["From", "Subject"],
                            fields="payload,internalDate",
                        ).execute()
                        satir.update(posta_bilgisi(bilgi))
                    sonuclar.append({**satir, **onceki})
                    continue
                ileti = api.get(
                    userId="me", id=kimlik, format="full", fields="payload,internalDate"
                ).execute()
                parca = ileti["payload"]
                satir.update(posta_bilgisi(ileti))
                icerik = " ".join(govde(parca).split())
                if not icerik:
                    sonuclar.append({**satir, "Tahmin": "Atlandı · Metin yok"})
                    continue
                metin = (baslik(parca, "Subject") + " " + icerik).strip()
                sonuc = mesaj_analiz_et(model, metin[:10000])
                risk = int(sonuc["tahmin"] == 1)
                skor = float(sonuc["karar_skoru"])
                seviye, auth, _, _, _ = incele(parca, skor)
            except Exception as hata:
                if getattr(getattr(hata, "resp", None), "status", None) in (
                    401,
                    403,
                    429,
                ):
                    raise
                sonuclar.append({**satir, "Tahmin": f"Atlandı · {type(hata).__name__}"})
                continue
            ozet = {
                "Öncelik": seviye,
                "DMARC": auth["dmarc"],
                "Tahmin": "Şüpheli" if risk else "Normal",
                "Karar skoru": f"{skor:+.4f}",
                "Saat": datetime.now().strftime("%H:%M:%S"),
            }
            S.posta_cache[kimlik] = ozet
            S.gecmis.append(
                {
                    "Analiz": len(S.gecmis) + 1,
                    "Kaynak": "Gmail",
                    "Şüpheli": risk,
                    **ozet,
                }
            )
            yeni += 1
            sonuclar.append({**satir, **ozet})
    return sonuclar, yeni


def posta_paneli(model, adet, otomatik):
    from time import monotonic

    # Filtre ve seçim değişiklikleri yeni bir API taraması başlatmasın.
    zaman = monotonic()
    periyodik = otomatik and zaman - S.get("son_kontrol", -1000) >= 58
    if st.button("Şimdi tara", type="primary", width="stretch") or periyodik:
        S.son_kontrol = zaman
        try:
            with st.spinner("Gelen kutusu kontrol ediliyor…"):
                satirlar, yeni = posta_tara(model, adet)
            S.posta_son = (satirlar, yeni, datetime.now().strftime("%H:%M:%S"))
            S.posta_hata = ""
        except Exception as hata:
            S.posta_hata = type(hata).__name__
            if otomatik:
                S.durdur = True
                st.rerun()
    if S.posta_hata:
        st.error(
            f"Tarama tamamlanamadı ({S.posta_hata}). Terminalde python -m src.gmail ile bağlantıyı kontrol edin."
        )
    if S.posta_son is None:
        st.info("İlk kontrol için Şimdi tara düğmesini kullanın.")
        return
    satirlar, yeni, saat = S.posta_son
    normal = sum(k["Tahmin"] == "Normal" for k in satirlar)
    risk = sum(k["Tahmin"] == "Şüpheli" for k in satirlar)
    st.caption(
        f"Son tamamlanan tarama · {saat}   |   Geçmişe eklenen yeni analiz · {yeni}"
    )
    kartlar(
        ("Listelenen", str(len(satirlar)), "white"),
        ("Normal", str(normal), YESIL),
        ("Şüpheli", str(risk), KIRMIZI),
        ("Atlanan", str(len(satirlar) - normal - risk), "#edc078"),
    )
    if risk:
        st.warning(
            f"Model {risk} e-postayı şüpheli işaretledi. Göndericiyi bağımsız bir kanaldan doğrulayın."
        )
    yuksek = sum(k.get("Öncelik") == "Yüksek" for k in satirlar)
    if yuksek:
        st.warning(f"{yuksek} iletide öncelikli inceleme gerektiren teknik bulgu var.")
    st.caption(
        "Tahmin yalnızca metne dayanır. Deneysel inceleme önceliği, başlık ve bağlantı bulgularını da içerir. Düşük öncelik güvenlik garantisi vermez."
    )
    if satirlar:
        posta_listesi(model, satirlar)
    else:
        st.info("Gelen kutusunda mesaj bulunamadı.")
    st.caption(
        "Sıra yalnızca bu liste için geçerlidir. Skor olasılık değildir. Model yanlış alarm verebilir veya dolandırıcılığı kaçırabilir."
    )


def eposta_sayfasi(model):
    sayfa_basligi("E-posta Analizi", "Gmail · Salt okunur erişim · Yerel model")
    if st.get_option("server.address") != "127.0.0.1":
        st.warning("Gmail taraması için uygulamayı yalnızca bu bilgisayarda başlatın.")
        st.code(
            "python -m streamlit run src/arayuz_v3.py --server.address 127.0.0.1",
            language="powershell",
        )
        return
    st.write(
        "Konu ve gövdenin ilk 10.000 karakteri incelenir. Ekler analiz edilmez. Gönderen ve konu yalnızca son tarama için oturum belleğinde tutulur. Geçmişe mesaj metni eklenmez."
    )
    if "v3_paket" not in S:
        from src.posta_deney import HEDEF
        import joblib

        try:
            S.v3_paket = joblib.load(HEDEF) if HEDEF.exists() else {}
        except Exception:
            st.warning("Aday yüklenemedi. V2 kullanılacak.")
            S.v3_paket = {}
    paket = S.v3_paket
    if paket.get("model") is not None:
        model = paket["model"]
        st.success("Gmail metin modeli · V3 adayı")
    else:
        st.info("Gmail metin modeli · V2 korunuyor")
    if paket:
        with st.expander("V2 ve V3 karşılaştırması"):
            st.dataframe(pd.DataFrame(paket["sonuc"]), hide_index=True, width="stretch")
            st.caption(
                "5 katlı şablon bazlı doğrulama · Sadece eğitim kümesinin e-postaları. FP yanlış alarm, FN kaçırılan dolandırıcılık. FPR, Recall ve MakroF1 yüzde cinsindedir. Gerçek Gmail başarısı ayrıca ölçülmelidir."
            )
    else:
        st.caption(
            "Karşılaştırma için terminalde python -m src.posta_deney çalıştırın ve sayfayı yenileyin."
        )
    adet = st.selectbox(
        "Her kontrolde listelenecek en fazla e-posta", [5, 10, 20, 50], index=1
    )
    if S.pop("durdur", False):
        S.otomatik = False
    oto = st.toggle("Her 60 saniyede kontrol et", key="otomatik")
    st.caption(
        "Otomatik kontrol bu sayfa açıkken çalışır. Aynı oturumda analiz edilmiş e-postalar tekrar sayılmaz. İki kontrol arasında sınırdan fazla ileti gelirse bazıları taranmayabilir."
    )
    st.fragment(run_every=60 if oto else None)(posta_paneli)(model, adet, oto)


# Ana uygulama akışı
def mobil_istek(yol, mesaj=None):
    import json
    from urllib.request import Request, ProxyHandler, build_opener

    veri = None if mesaj is None else json.dumps({"mesaj": mesaj}).encode()
    istek = Request(
        "http://127.0.0.1:8000/" + yol,
        data=veri,
        headers={"Content-Type": "application/json"},
    )
    with build_opener(ProxyHandler({})).open(istek, timeout=2) as yanit:
        return json.load(yanit)


def mobil_guncelle():
    try:
        paket = mobil_istek("ozet")
        kimlik = paket["oturum"]
        son = S.get("mobil_son", {}).get(kimlik, 0)
        for kayit in paket["kayitlar"]:
            if kayit["no"] <= son:
                continue
            risk = kayit["tahmin"]
            S.gecmis.append(
                {
                    "Analiz": len(S.gecmis) + 1,
                    "Kaynak": "Mobil API",
                    "Saat": kayit["saat"],
                    "Tahmin": "Şüpheli" if risk else "Normal",
                    "Şüpheli": risk,
                    "Karar skoru": f'{kayit["karar_skoru"]:+.4f}',
                }
            )
            son = kayit["no"]
            S.mobil_son = {kimlik: son}
        return True
    except (OSError, ValueError, TypeError, KeyError):
        return False


@st.fragment(run_every=3)
def mobil_liste():
    if mobil_guncelle():
        st.success(
            "Yerel API hazır · Son kontrol " + datetime.now().strftime("%H:%M:%S")
        )
    else:
        st.warning(
            "Mobil API’ye ulaşılamadı. mobil_api_panel sunucusunu kontrol edin. Önceki sonuçlar korunuyor."
        )
    satirlar = [k for k in reversed(S.gecmis) if k["Kaynak"] == "Mobil API"]
    adet = len(satirlar)
    risk = sum(k["Şüpheli"] for k in satirlar)
    kartlar(
        ("Toplam analiz", sayi(adet), "white"),
        ("Normal", sayi(adet - risk), YESIL),
        ("Şüpheli", sayi(risk), KIRMIZI),
        ("Şüpheli oranı", yuzde(100 * risk / adet) if adet else "—", "white"),
    )
    st.subheader("Analiz geçmişi")
    if not adet:
        st.info("İlk sonucu görmek için yukarıdaki örneklerden birini deneyin.")
        return
    secim = st.radio(
        "Filtre", ["Tümü", "Şüpheli", "Normal"], horizontal=True, key="mobil_filtre"
    )
    df = pd.DataFrame(satirlar).drop(columns="Şüpheli")
    if secim != "Tümü":
        df = df[df["Tahmin"] == secim]
    st.dataframe(df, hide_index=True, width="stretch")
    st.caption(
        "Karar skoru olasılık değildir. Model yanlış alarm verebilir veya riskli mesajları kaçırabilir."
    )


def mobil_sayfa():
    sayfa_basligi(
        "Mobil Mesajlar",
        "Yerel API’ye gönderilen test ve uygulama mesajları. Bu ekran telefon bağlantısını doğrulamaz.",
    )
    with st.container(border=True):
        st.subheader("Örnek mesajla dene")
        st.caption("Her tıklama modele bir örnek gönderir. Gerçek SMS gönderilmez.")
        a, b = st.columns(2)
        ornek = None
        if a.button("Ders mesajını analiz et", width="stretch"):
            ornek = "Mustafa bugün saat 17.00 de derse gelecek misin?"
        if b.button("Banka mesajını analiz et", width="stretch"):
            ornek = "Banka hesabınız askıya alınmıştır. Hesabınızı tekrar aktif etmek için hemen bilgilerinizi doğrulayınız. https://example.com"
        if ornek:
            try:
                sonuc = mobil_istek("analiz", ornek)
                st.write(
                    f"Model tahmini · {sonuc['etiket']}  ·  {sonuc['karar_skoru']:+.4f}"
                )
            except (OSError, ValueError, KeyError, TypeError):
                st.error(
                    "Yanıt alınamadı. Yeniden denemeden önce geçmişi kontrol edin."
                )
    st.caption(
        "Liste 3 saniyede bir yenilenir. API bellekte son 100 sonucu tutar. Yeni tarayıcı oturumları bu sonuçları yeniden alabilir. Mesaj metni geçmişe eklenmez."
    )
    mobil_liste()


def main():

    tasarimi_yukle()
    oturumu_baslat()

    try:
        model = model_getir()

    except FileNotFoundError:

        st.error("Eğitilmiş model dosyası bulunamadı.")
        st.stop()

    sayfa = yan_menu()

    if "Ana Panel" in sayfa:
        ana_panel()

    elif "Mesaj Analizi" in sayfa:
        mesaj_analizi(model)

    elif "E-posta Analizi" in sayfa:

        eposta_sayfasi(model)

    elif "Mobil Mesajlar" in sayfa:

        mobil_sayfa()

    elif "Model Performansı" in sayfa:
        model_performansi()

    elif "Veri Analizi" in sayfa:
        veri_analizi()

    elif "Proje Hakkında" in sayfa:
        proje_hakkinda()


if __name__ == "__main__":
    main()
