"""Sabit V2 modelinde önceden seçilmiş iki eşiği test eder."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score
from src.egitim import modeli_yukle
from src.veri import veri_yukle, PROJE_DIZINI


def calistir():
    df = veri_yukle('test')
    model = modeli_yukle()
    if list(model.classes_) != [0, 1]:
        raise ValueError('Beklenmeyen sinif sirasi.')
    posta = df[df['channel'].str.lower().eq('email')]
    y = posta['label_id'].astype(int).to_numpy()
    if set(y) != {0, 1}:
        raise ValueError('Test e-posta alt kumesinde iki sinif gerekli.')
    skor = np.asarray(model.decision_function(posta['text']))
    if skor.shape != y.shape or not np.isfinite(skor).all():
        raise ValueError('Gecersiz karar skorlari.')
    print(f'Toplam test mesaji: {len(df)} | E-posta: {len(posta)}')
    print(f'Normal: {(y == 0).sum()} | Riskli: {(y == 1).sum()}')
    satirlar = []
    for esik in (0.0, 0.03):
        tahmin = (skor > esik).astype(int)
        tn, fp, fn, tp = confusion_matrix(y, tahmin, labels=[0, 1]).ravel()
        satirlar.append(dict(Esik=esik, TN=tn, FP=fp, FN=fn, TP=tp,
            FPR=100*fp/(tn+fp), Recall=100*tp/(tp+fn),
            MakroF1=100*f1_score(y, tahmin, average='macro')))
    rapor = pd.DataFrame(satirlar)
    print(rapor.round(4).to_string(index=False))
    eski, aday = satirlar
    uygun = aday['FP'] < eski['FP'] and aday['FN'] <= eski['FN'] and aday['MakroF1'] >= eski['MakroF1']
    print('Aday kabul kriterlerini karsiladi.' if uygun else 'Aday kabul kriterlerini karsilamadi.')
    klasor = PROJE_DIZINI / 'reports'
    klasor.mkdir(exist_ok=True)
    rapor.to_csv(klasor / 'esik_dogrulama.csv', index=False, encoding='utf-8-sig')
    print('Aktif model ve karar esigi degistirilmedi.')
    print('Test sonuclarina gore yeni esik aranmaz.')


if __name__ == '__main__':
    calistir()
