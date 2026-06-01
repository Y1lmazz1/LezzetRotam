import pandas as pd
import os
from datasets import load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import joblib
from src.preprocess import clean_text

def train_and_save_model():
    print("Veri seti hazırlanıyor ve model eğitiliyor...")
    
    
    ds = load_dataset("Goktug06/restoran-sentiment-dataset", split='train')
    df1 = pd.DataFrame(ds).rename(columns={'Yorum': 'yorum', 'Yıldız Sayısı': 'puan'})
    df1['etiket'] = df1['puan'].apply(lambda x: 1 if x >= 3 else 0)
    
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'merged_data.csv')
    
    try:
        
        df2 = pd.read_csv(data_path, encoding='utf-8').rename(columns={'review_text': 'yorum', 'review_rating': 'puan'})
    except UnicodeDecodeError:
        
        df2 = pd.read_csv(data_path, encoding='latin-1').rename(columns={'review_text': 'yorum', 'review_rating': 'puan'})
        
    df2['etiket'] = df2['puan'].apply(lambda x: 1 if x >= 3 else 0)
    
    #
    df = pd.concat([df1[['yorum', 'etiket']], df2[['yorum', 'etiket']]], ignore_index=True)
    df = df.dropna(subset=['yorum'])
    
    
    print(f"Toplam {len(df)} yorum ile model eğitiliyor...")
    df['clean_yorum'] = df['yorum'].astype(str).apply(clean_text)

    
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['clean_yorum'])
    y = df['etiket']

   
    model = LogisticRegression()
    model.fit(X, y)

  
    joblib.dump(model, os.path.join(os.path.dirname(__file__), 'trained_model.pkl'))
    joblib.dump(vectorizer, os.path.join(os.path.dirname(__file__), 'vectorizer.pkl'))
    
    print("Model başarıyla 'trained_model.pkl' olarak kaydedildi!")

if __name__ == "__main__":
    train_and_save_model()