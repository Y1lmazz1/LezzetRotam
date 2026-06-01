# 🍽️ LezzetRotam — Yapay Zeka Destekli Restoran Öneri Sistemi

> Türkiye'nin 5 büyük şehrinde binlerce restoran yorumunu yapay zeka ile analiz eden, kullanıcıya kişiselleştirilmiş öneri sunan web uygulaması.

---

## 📌 Proje Hakkında

**LezzetRotam**, İstanbul, Ankara, İzmir, Adana ve Antalya'daki restoranları yapay zeka destekli olarak öneren; kullanıcı yorumlarını duygu analizi ile sınıflandıran ve 4 boyutlu aspect analizi sunan bir web uygulamasıdır.

Kullanıcı sadece doğal dilde bir istek girer (örn. *"İzmir'de deniz manzaralı balık restoranı"*) ve saniyeler içinde puanlanmış, güçlü yönleri öne çıkarılmış öneri listesi alır.

### Temel Özellikler

- 🔍 **Doğal dil tabanlı arama** — şehir ve aspect otomatik algılanır
- 🤖 **İki farklı duygu analizi modeli** — TF-IDF + Lojistik Regresyon ve BERTurk karşılaştırmalı
- 📊 **4 boyutlu aspect analizi** — lezzet, hizmet, atmosfer, fiyat
- 🗺️ **5 şehir desteği** — İstanbul, Ankara, İzmir, Adana, Antalya
- 📈 **31.389+ yorum** üzerinde eğitilmiş model

---

## 🛠️ Kullanılan Teknolojiler

| Katman | Teknoloji |
|---|---|
| Backend | Python 3.14, FastAPI v2.3 |
| ML | Scikit-learn, PyTorch, HuggingFace Transformers |
| Modeller | TF-IDF + Lojistik Regresyon, BERTurk (BERT Transformer) |
| Veri İşleme | Pandas, HuggingFace Datasets |
| Model Saklama | Joblib (.pkl), SafeTensors (.safetensors) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Sunucu | Uvicorn (ASGI) |

---



---

## ⚙️ Kurulum

### Gereksinimler

- Python 3.14+
- pip
- (Önerilen) NVIDIA GPU — BERTurk için

### 1. Repoyu Klonla

```bash
git clone https://github.com/kullanici/lezzetrotam.git
cd lezzetrotam
```

### 2. Sanal Ortam Oluştur

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Bağımlılıkları Yükle

```bash
pip install -r requirements.txt
```

`requirements.txt` içeriği:

```
fastapi
uvicorn
scikit-learn
pandas
torch
transformers
joblib
datasets
```

### 4. Veri Setlerini İndir

**HuggingFace veri seti:**

```bash
python -c "from datasets import load_dataset; load_dataset('Goktug06/restoran-sentiment-dataset')"
```

**Kaggle veri seti:**  
`merged_data.csv` dosyasını Kaggle'dan indirip proje kök dizinine koy.

### 5. Modeli Eğit

```bash
python src/model.py
```

Bu adım `trained_model.pkl` ve `vectorizer.pkl` dosyalarını oluşturur.

> ⚠️ BERTurk modeli `src/berturk_model/` klasöründe hazır olmalıdır.  
> HuggingFace'den indirmek için:
> ```bash
> python -c "from transformers import AutoModel; AutoModel.from_pretrained('dbmdz/bert-base-turkish-cased')"
> ```

---

## 🚀 Çalıştırma

### Backend'i Başlat

```bash
uvicorn main:app --reload
```

Uygulama varsayılan olarak `http://127.0.0.1:8000` adresinde çalışır.

Otomatik API dokümantasyonu için:
- Swagger UI → `http://127.0.0.1:8000/docs`
- ReDoc → `http://127.0.0.1:8000/redoc`

### Frontend'i Aç

`frontend/index.html` dosyasını doğrudan tarayıcıda açabilir ya da basit bir sunucu başlatabilirsin:

```bash
# Python ile
python -m http.server 5500 --directory frontend

# Node.js ile (npx)
npx serve frontend
```

Ardından `http://localhost:5500` adresine git.

### Hızlı Test (Opsiyonel)

API'nin çalıştığını doğrulamak için:

```bash
curl -X POST http://127.0.0.1:8000/api/sentiment \
  -H "Content-Type: application/json" \
  -d '{"text": "Yemekler nefisti, servis çok hızlıydı."}'
```

---

## 🔌 API Endpoint'leri

| Endpoint | Metod | Açıklama |
|---|---|---|
| `/api/oneri` | POST | Şehir ve istek bazlı restoran önerisi |
| `/api/sentiment` | POST | TF-IDF + Lojistik Regresyon duygu analizi |
| `/api/bert-sentiment` | POST | BERTurk duygu analizi |
| `/api/aspect` | POST | 4 boyutlu aspect analizi (lezzet/hizmet/atmosfer/fiyat) |
| `/api/yorum-uret` | POST | Ton bazlı gerçek yorum seçimi |
| `/api/oneri-acikla` | POST | Öneri gerekçesi açıklaması |
| `/api/benzer` | POST | Benzer puan/şehir restoranları |
| `/api/stats` | GET | Genel istatistikler |
| `/api/sehir-stats` | GET | Şehir bazlı puan ortalamaları |

---

## 📊 Model Performansı

| Model | Accuracy | F1-Score | Hız |
|---|---|---|---|
| TF-IDF + Lojistik Regresyon | ~%82–88 | ~0.84–0.88 | Çok hızlı |
| BERTurk (Transformer) | ~%88–93 | ~0.89–0.93 | Orta (GPU önerilir) |
| Kural Tabanlı Aspect | — | Kapsama bağımlı | Anlık |

---

## 🧩 Bilinen Sınırlılıklar

- BERTurk modeli GPU olmadan yavaş çalışabilir; production ortamında gecikme yaşanabilir.
- Kural tabanlı aspect analizi Türkçe'nin morfolojik karmaşıklığı nedeniyle bazı ifadeleri kaçırabilir.
- Şehir tespiti string eşleme tabanlıdır; büyük-küçük harf duyarlılığı kısmen çözülmüş olmakla birlikte yazım hataları sorun çıkarabilir.
- CORS politikası geliştirme ortamı için `allow_origins=["*"]` şeklinde açıktır; production'da kısıtlanmalıdır.

---

## 🔮 Planlanan İyileştirmeler

- [ ] Türkçe stemming/lemmatization entegrasyonu (zeyrek, TurkishNLP)
- [ ] Aspect analizi için ML tabanlı yaklaşım
- [ ] Harita entegrasyonu ile konum bazlı öneri
- [ ] Docker konteynerizasyonu ve bulut dağıtımı
- [ ] Gerçek zamanlı yorum çekme (Google Maps / TripAdvisor API)
- [ ] Çok dilli destek

---

## 📄 Lisans

Bu proje 2025–2026 Bahar Dönemi Yapay Zeka Dersi kapsamında geliştirilmiştir.