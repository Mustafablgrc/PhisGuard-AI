"""V2 karar eşiği deneyi; aktif modeli değiştirmez."""
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from src.egitim import modeli_yukle
from src.veri import veri_yukle, PROJE_DIZINI


def calistir():
    df = veri_yukle('train').reset_index(drop=True)
    x = df.text
    y = df.label_id.astype(int).to_numpy()
    posta = df.channel.str.lower().eq('email').to_numpy()
    if set(y[posta]) != {0, 1}:
        raise ValueError('E-posta alt kümesinde iki sınıf gerekli.')
    taban = modeli_yukle()
    skor = np.full(len(df), np.nan)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    for tur, (tr, va) in enumerate(cv.split(x, y, df.template_id), 1):
        print(f'Tur {tur}/5', flush=True)
        if set(df.template_id.iloc[tr]) & set(df.template_id.iloc[va]):
            raise ValueError('Şablon sızıntısı.')
        m = clone(taban).fit(x.iloc[tr], y[tr])
        if list(m.classes_) != [0, 1]:
            raise ValueError('Beklenmeyen sınıf sırası.')
        skor[va] = m.decision_function(x.iloc[va])
    if not np.isfinite(skor).all():
        raise ValueError('Eksik veya geçersiz skor.')
    a = y[posta]
    satirlar = []
    for esik in np.arange(51) / 100:
        b = (skor[posta] > esik).astype(int)
        tn, fp, fn, tp = confusion_matrix(a, b, labels=[0, 1]).ravel()
        satirlar.append(dict(Esik=esik, FP=fp, FN=fn,
            FPR=100*fp/(tn+fp), Recall=100*tp/(tp+fn),
            MakroF1=100*f1_score(a,b,average='macro')))
    rapor = pd.DataFrame(satirlar)
    print(rapor.round(4).to_string(index=False))
    klasor = PROJE_DIZINI / 'reports'
    klasor.mkdir(exist_ok=True)
    rapor.to_csv(klasor / 'esik_deney.csv', index=False, encoding='utf-8-sig')
    temel = rapor.iloc[0]
    uygun = rapor[(rapor.FP < temel.FP) & (rapor.FN <= temel.FN)]
    if uygun.empty:
        print('Uygun aday yok. Sıfır eşiği korunuyor.')
    else:
        aday = uygun.sort_values(['FP','MakroF1','Esik'], ascending=[True,False,True]).iloc[0]
        print('\nBağımsız doğrulama gerektiren aday:')
        print(aday.to_string())
    print('Eğitim kümesinde grup doğrulaması; bağımsız test sonucu değildir.')
    print('Aktif model ve karar eşiği değiştirilmedi.')


if __name__ == '__main__':
    calistir()
