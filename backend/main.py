from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import os
import sys
import torch
import random
from transformers import AutoTokenizer, AutoModelForSequenceClassification

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.preprocess import clean_text
from src.recommender import veri_yukle, oneri_yap, OZELLIK_ETIKETLERI
from src.aspect import analyze_aspects

app = FastAPI(title="LezzetRotam API", version="2.3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


print("Veri yükleniyor...")
df = veri_yukle()

BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# Baseline model (TF-IDF + Lojistik Regresyon)
try:
    model = joblib.load(os.path.join(BASE_PATH, "trained_model.pkl"))
    vectorizer = joblib.load(os.path.join(BASE_PATH, "vectorizer.pkl"))
    print("Baseline model yüklendi.")
except Exception as e:
    model = None
    vectorizer = None
    print(f"Baseline model yüklenemedi: {e}")

# BERTurk modeli
BERTURK_PATH = os.path.join(BASE_PATH, "src", "berturk_model")
try:
    bert_tokenizer = AutoTokenizer.from_pretrained(BERTURK_PATH)
    bert_model = AutoModelForSequenceClassification.from_pretrained(BERTURK_PATH)
    bert_model.eval()
    print("BERTurk yüklendi.")
except Exception as e:
    bert_tokenizer = None
    bert_model = None
    print(f"BERTurk yüklenemedi: {e}")


# --- REQUEST MODELLERİ ---
class OneriRequest(BaseModel):
    istek: str
    max_oneri: int = 5

class SentimentRequest(BaseModel):
    yorum: str

class AspectRequest(BaseModel):
    yorum: str

class YorumUretRequest(BaseModel):
    restoran: str
    ton: str = "pozitif"

class OneriAciklaRequest(BaseModel):
    restoran: str
    istek: str

class BenzerRequest(BaseModel):
    restoran: str
    sehir: str = ""



@app.get("/")
def root():
    return {"mesaj": "LezzetRotam API v2.3 — /docs adresine gidin."}


@app.get("/api/stats")
def get_stats():
    return {
        "toplam_restoran": int(df["restoran"].nunique()),
        "toplam_yorum": int(len(df)),
        "ortalama_puan": round(float(df["puan"].mean()), 2),
    }


@app.get("/api/sehir-stats")
def get_sehir_stats():
    sehir_ozet = (
        df.groupby("sehir")["puan"]
        .mean()
        .round(2)
        .sort_values(ascending=False)
        .reset_index()
    )
    return {
        "sehirler": sehir_ozet["sehir"].tolist(),
        "puanlar": sehir_ozet["puan"].tolist(),
    }


@app.post("/api/oneri")
def get_oneri(req: OneriRequest):
    oneriler, sehir_veya_hata = oneri_yap(req.istek, df, max_oneri=req.max_oneri)
    if oneriler is None:
        raise HTTPException(status_code=400, detail=sehir_veya_hata)

    sonuc = []
    for _, row in oneriler.iterrows():
        etiketler = [OZELLIK_ETIKETLERI.get(o, o) for o in (row["populer_ozellikler"] or [])]
        restoran_yorumlar = (
            df[df["restoran"] == row["restoran"]][["yorum", "puan"]]
            .dropna()
            .head(3)
            .to_dict(orient="records")
        )
        sonuc.append({
            "restoran": row["restoran"],
            "ortalama_puan": row["ortalama_puan"],
            "skor": row["skor"],
            "adres": row["adres"],
            "populer_ozellikler": etiketler,
            "yorumlar": restoran_yorumlar,
        })

    return {"sehir": sehir_veya_hata, "oneriler": sonuc}


@app.post("/api/sentiment")
def analyze_sentiment(req: SentimentRequest):
    if not model or not vectorizer:
        raise HTTPException(status_code=503, detail="Baseline model yüklenemedi.")
    if not req.yorum.strip():
        raise HTTPException(status_code=400, detail="Yorum boş olamaz.")

    temiz = clean_text(req.yorum)
    pred = model.predict(vectorizer.transform([temiz]))[0]
    proba = model.predict_proba(vectorizer.transform([temiz]))[0]

    return {
        "sonuc": "pozitif" if pred == 1 else "negatif",
        "guven": round(float(max(proba)) * 100, 1),
        "model": "TF-IDF + Lojistik Regresyon"
    }


@app.post("/api/bert-sentiment")
def bert_sentiment(req: SentimentRequest):
    if not bert_tokenizer or not bert_model:
        raise HTTPException(status_code=503, detail="BERTurk yüklenemedi.")
    if not req.yorum.strip():
        raise HTTPException(status_code=400, detail="Yorum boş olamaz.")

    inputs = bert_tokenizer(
        req.yorum,
        return_tensors="pt",
        truncation=True,
        max_length=128,
        padding=True
    )
    with torch.no_grad():
        outputs = bert_model(**inputs)

    proba = torch.softmax(outputs.logits, dim=1)[0].tolist()
    pred = int(torch.argmax(outputs.logits, dim=1))

    return {
        "sonuc": "pozitif" if pred == 1 else "negatif",
        "guven": round(max(proba) * 100, 1),
        "model": "BERTurk"
    }


@app.post("/api/aspect")
def aspect_analiz(req: AspectRequest):
    if not req.yorum.strip():
        raise HTTPException(status_code=400, detail="Yorum boş olamaz.")
    sonuc = analyze_aspects(req.yorum)
    return {"yorum": req.yorum, "analiz": sonuc}




@app.post("/api/yorum-uret")
def yorum_uret(req: YorumUretRequest):
    restoran_df = df[df["restoran"].str.lower() == req.restoran.lower()]

    if restoran_df.empty:
        restoran_df = df

    ton = req.ton.lower()

    if ton == "pozitif":
        filtre = restoran_df[restoran_df["puan"] >= 4].dropna(subset=["yorum"])
    elif ton == "eleştirel":
        filtre = restoran_df[restoran_df["puan"] <= 2].dropna(subset=["yorum"])
    else:
        filtre = restoran_df[
            (restoran_df["puan"] >= 3) & (restoran_df["puan"] <= 4)
        ].dropna(subset=["yorum"])

    if filtre.empty:
        filtre = restoran_df.dropna(subset=["yorum"])

    if filtre.empty:
        raise HTTPException(status_code=404, detail="Bu restoran için yorum bulunamadı.")

    secilen = filtre.sample(1).iloc[0]

    return {
        "yorum": str(secilen["yorum"]),
        "puan": float(secilen["puan"]),        
        "restoran": str(req.restoran),
        "ton": str(ton),
        "kaynak": "gerçek kullanıcı yorumu"
    }

@app.post("/api/oneri-acikla")
def oneri_acikla(req: OneriAciklaRequest):
    """Restoranın neden önerildiğini veriye dayalı açıkla"""
    restoran_df = df[df["restoran"].str.lower() == req.restoran.lower()]

    if restoran_df.empty:
        raise HTTPException(status_code=404, detail=f"'{req.restoran}' restoranı bulunamadı.")

    ort_puan = round(float(restoran_df["puan"].mean()), 2)
    yorum_sayisi = len(restoran_df)
    pozitif_oran = round(
        float((restoran_df["puan"] >= 4).sum() / yorum_sayisi * 100), 1
    )

    # Aspect analizi — en iyi yorumdan
    en_iyi_yorumlar = restoran_df[restoran_df["puan"] >= 4]["yorum"].dropna().head(3).tolist()
    guclu_yonler = []
    for y in en_iyi_yorumlar:
        aspekt = analyze_aspects(str(y))
        for k, v in aspekt.items():
            if v == "pozitif" and k not in guclu_yonler:
                etiket_map = {"lezzet": "lezzet", "hizmet": "hizmet", "atmosfer": "atmosfer", "fiyat": "fiyat"}
                guclu_yonler.append(etiket_map.get(k, k))

    guclu_str = ", ".join(guclu_yonler[:3]) if guclu_yonler else "genel kalite"

    aciklama = (
        f"'{req.restoran}', '{req.istek}' aramanız için önerildi çünkü "
        f"{yorum_sayisi} kullanıcı yorumuna göre ortalama {ort_puan}/5 puan almıştır. "
        f"Yorumların %{pozitif_oran}'i olumludur ve özellikle {guclu_str} konularında "
        f"müşteri memnuniyeti yüksek bulunmuştur."
    )

    return {
        "restoran": req.restoran,
        "istek": req.istek,
        "aciklama": aciklama,
        "ortalama_puan": ort_puan,
        "yorum_sayisi": yorum_sayisi,
        "pozitif_oran": pozitif_oran,
        "guclu_yonler": guclu_yonler[:3]
    }


@app.post("/api/benzer")
def benzer_bul(req: BenzerRequest):
    """Aynı şehirde benzer puanlı restoranları bul"""
    restoran_df = df[df["restoran"].str.lower() == req.restoran.lower()]

    if restoran_df.empty:
        raise HTTPException(status_code=404, detail=f"'{req.restoran}' restoranı bulunamadı.")

    hedef_puan = float(restoran_df["puan"].mean())
    hedef_sehir = restoran_df["sehir"].iloc[0] if not restoran_df.empty else ""

   
    filtre_sehir = req.sehir if req.sehir else hedef_sehir
    sehir_df = df[df["sehir"].str.lower() == filtre_sehir.lower()] if filtre_sehir else df

    
    sehir_df = sehir_df[sehir_df["restoran"].str.lower() != req.restoran.lower()]

    if sehir_df.empty:
        raise HTTPException(status_code=404, detail="Bu şehirde başka restoran bulunamadı.")

    
    ozet = (
        sehir_df.groupby(["restoran", "adres", "sehir"])["puan"]
        .mean()
        .round(2)
        .reset_index()
        .rename(columns={"puan": "ortalama_puan"})
    )

    
    ozet["fark"] = (ozet["ortalama_puan"] - hedef_puan).abs()
    benzerler = ozet.sort_values("fark").head(3)

    sonuc = []
    for _, row in benzerler.iterrows():
        sonuc.append({
            "restoran": row["restoran"],
            "adres": row["adres"],
            "sehir": row["sehir"],
            "ortalama_puan": float(row["ortalama_puan"]),
            "neden": f"Benzer puan ortalaması ({row['ortalama_puan']}/5) ve aynı şehirde hizmet veriyor."
        })

    return {
        "aranan": req.restoran,
        "sehir": filtre_sehir,
        "benzerler": sonuc
    }