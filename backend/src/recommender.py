import pandas as pd
import os
from datasets import load_dataset
from src.aspect import ASPECT_KEYWORDS

SEHIRLER = ['İstanbul', 'Ankara', 'İzmir', 'Adana', 'Antalya']

OZELLIK_ETIKETLERI = {
    "lezzet": "🍽️ Lezzet",
    "hizmet": "👨‍🍳 Hizmet",
    "atmosfer": "🏠 Atmosfer",
    "fiyat": "💰 Fiyat"
}


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'merged_data.csv')

def veri_yukle():
  
    ds = load_dataset("Goktug06/restoran-sentiment-dataset", split='train')
    df1 = pd.DataFrame(ds).rename(columns={
        'Restoran Adı': 'restoran', 'Adres': 'adres', 
        'Yorum': 'yorum', 'Yıldız Sayısı': 'puan'
    })
    

    try:
        df2 = pd.read_csv(DATA_PATH, encoding='utf-8').rename(columns={
            'place_name': 'restoran', 'review_text': 'yorum', 'review_rating': 'puan'
        })
    except UnicodeDecodeError:
        df2 = pd.read_csv(DATA_PATH, encoding='latin-1').rename(columns={
            'place_name': 'restoran', 'review_text': 'yorum', 'review_rating': 'puan'
        })
    
    df2['adres'] = df2['restoran'] 
    

    df = pd.concat([df1[['restoran', 'adres', 'yorum', 'puan']], 
                    df2[['restoran', 'adres', 'yorum', 'puan']]], ignore_index=True)
    df = df.drop_duplicates(subset=['restoran', 'yorum'])
  
    df['sehir'] = None
    for sehir in SEHIRLER:
        mask = df['adres'].astype(str).str.contains(sehir, case=False, na=False)
        df.loc[mask, 'sehir'] = sehir
    
    df = df.dropna(subset=['sehir'])
    df['pos_prob'] = df['puan'].apply(lambda x: 0.9 if x >= 4 else (0.5 if x == 3 else 0.1))
        
    return df

def sehir_tespit(kullanici_girdisi):
    for sehir in SEHIRLER:
        if sehir.lower() in kullanici_girdisi.lower():
            return sehir
    return None

def aspect_skor(yorumlar_df, aspect):
    keywords = ASPECT_KEYWORDS.get(aspect, [])
    skorlar = []
    for _, row in yorumlar_df.iterrows():
        yorum = str(row['yorum']).lower()
        eslesme = sum(1 for kw in keywords if kw in yorum)
        puan = row.get('pos_prob', 0.5)
        skorlar.append(eslesme * puan)
    return sum(skorlar) / len(skorlar) if len(skorlar) > 0 else 0

def populer_ozellikler_bul(grup):
    tum_yorumlar = " ".join(grup['yorum'].astype(str).tolist()).lower()
    ozellik_skorlari = {}
    for aspect, keywords in ASPECT_KEYWORDS.items():
        eslesme = sum(tum_yorumlar.count(kw) for kw in keywords)
        pos_oran = grup['pos_prob'].mean()
        ozellik_skorlari[aspect] = eslesme * pos_oran
    
    sirali = sorted(ozellik_skorlari.items(), key=lambda x: x[1], reverse=True)
    return [aspect for aspect, skor in sirali if skor > 0][:3]

def oneri_yap(kullanici_girdisi, df, max_oneri=5):
    sehir = sehir_tespit(kullanici_girdisi)
    if not sehir:
        return None, "Lütfen bir şehir belirtin."

    sehir_df = df[df['sehir'] == sehir]
    girdi = kullanici_girdisi.lower()
    istenen_aspectler = [a for a, kws in ASPECT_KEYWORDS.items() if any(kw in girdi for kw in kws)]

    restoran_gruplari = sehir_df.groupby('restoran')
    sonuclar = []

    for restoran_adi, grup in restoran_gruplari:
        genel_puan = grup['puan'].mean()
        pos_oran = grup['pos_prob'].mean()
        aspect_skorlari = {a: aspect_skor(grup, a) for a in (istenen_aspectler or ASPECT_KEYWORDS.keys())}
        aspect_val = sum(aspect_skorlari.values()) / len(aspect_skorlari) if aspect_skorlari else 0
        toplam_skor = (genel_puan * 0.4) + (pos_oran * 0.4) + (aspect_val * 0.2)

        sonuclar.append({
            'restoran': restoran_adi,
            'ortalama_puan': round(genel_puan, 2),
            'skor': round(toplam_skor, 3),
            'populer_ozellikler': populer_ozellikler_bul(grup),
            'adres': grup['adres'].iloc[0]
        })

    sonuclar_df = pd.DataFrame(sonuclar).sort_values('skor', ascending=False)
    return sonuclar_df.head(max_oneri), sehir