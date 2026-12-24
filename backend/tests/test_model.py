
"""Makine öğrenmesi modellerinin birim testleri."""

import pandas as pd
import pytest

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from src.model import (
    tfidf_olustur,
    modelleri_olustur,
    modelleri_egit
)

from src.egitim import nihai_model_olustur
from src.tahmin import mesaj_analiz_et


@pytest.fixture(scope="module")
def ornek_veri():
    """Testler için küçük bir eğitim veri seti oluşturur."""

    return pd.DataFrame({
        "text": [
            "Yarın toplantıya katılacağım",
            "Yarın toplantı saatinde görüşelim",
            "Bugün toplantı için geleceğim",
            "Ödül kazandınız hemen başvurun",
            "Ödül almak için hemen tıklayın",
            "Ödül fırsatı hemen başvurun"
        ],
        "label_id": [0, 0, 0, 1, 1, 1]
    })


@pytest.fixture(scope="module")
def egitilmis_modeller(ornek_veri):
    """Modelleri testler için bir kez eğitir."""

    return modelleri_egit(ornek_veri)


def test_tfidf_olusturma():
    """TF-IDF nesnesini ve temel ayarlarını kontrol eder."""

    tfidf = tfidf_olustur()

    assert isinstance(tfidf, TfidfVectorizer)
    assert tfidf.ngram_range == (1, 2)
    assert tfidf.max_features == 20000
    assert tfidf.min_df == 2
    assert tfidf.sublinear_tf is True
    assert tfidf.lowercase is False


def test_model_olusturma():
    """Üç sınıflandırma algoritmasının oluşturulmasını kontrol eder."""

    modeller = modelleri_olustur()

    assert len(modeller) == 3

    assert isinstance(
        modeller["Naive Bayes"], MultinomialNB
    )

    assert isinstance(
        modeller["Logistic Regression"], LogisticRegression
    )

    assert isinstance(
        modeller["Linear SVM"], LinearSVC
    )


def test_model_egitimi(egitilmis_modeller):
    """Üç modelin de Pipeline olarak eğitilmesini kontrol eder."""

    assert len(egitilmis_modeller) == 3

    for model in egitilmis_modeller.values():

        assert isinstance(model, Pipeline)
        assert "tfidf" in model.named_steps
        assert "model" in model.named_steps
        assert hasattr(model.named_steps["model"], "classes_")


@pytest.mark.parametrize(
    "model_adi",
    [
        "Naive Bayes",
        "Logistic Regression",
        "Linear SVM"
    ]
)
def test_model_tahmini(egitilmis_modeller, model_adi):
    """Modellerin geçerli sınıf tahminleri üretmesini kontrol eder."""

    model = egitilmis_modeller[model_adi]

    tahminler = model.predict([
        "Yarın toplantı var",
        "Ödül kazandınız hemen başvurun"
    ])

    assert len(tahminler) == 2
    assert set(tahminler).issubset({0, 1})


def test_gecersiz_egitim_verisi():
    """Boş eğitim verisinin reddedilmesini kontrol eder."""

    with pytest.raises(ValueError):
        modelleri_egit(pd.DataFrame())


def test_nihai_model_olusturma():
    """Nihai modelin optimize edilmiş ayarlarını kontrol eder."""

    model = nihai_model_olustur()

    assert isinstance(model, Pipeline)

    svm = model.named_steps["model"]

    assert isinstance(svm, LinearSVC)
    assert svm.C == 0.5
    assert svm.class_weight == "balanced"
    assert svm.max_iter == 10000
    assert svm.random_state == 42


def test_mesaj_analizi(egitilmis_modeller):
    """Mesaj analiz sonucunun yapısını kontrol eder."""

    model = egitilmis_modeller["Linear SVM"]

    mesaj = "Ödül kazandınız hemen başvurun"

    sonuc = mesaj_analiz_et(model, mesaj)

    assert sonuc["mesaj"] == mesaj
    assert sonuc["tahmin"] in (0, 1)
    assert isinstance(sonuc["karar_skoru"], float)

    beklenen_etiket = (
        "Dolandırıcılık Şüphesi"
        if sonuc["tahmin"] == 1
        else "Normal Mesaj"
    )

    assert sonuc["etiket"] == beklenen_etiket


@pytest.mark.parametrize(
    "mesaj",
    ["", "   ", None, 12345]
)
def test_gecersiz_mesaj(egitilmis_modeller, mesaj):
    """Geçersiz mesajların reddedilmesini kontrol eder."""

    model = egitilmis_modeller["Linear SVM"]

    with pytest.raises(ValueError):
        mesaj_analiz_et(model, mesaj)
