import re
import string

def clean_text(text):
    """
    Metin üzerinde temizlik yapar:
    - Küçük harfe çevirir.
    - URL'leri ve özel karakterleri kaldırır.
    - Gereksiz boşlukları temizler.
    """
    if not isinstance(text, str):
        return ""

  
    text = text.lower()
   
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    text = re.sub(r'<.*?>', '', text)
 
    text = re.sub(r'\d+', '', text)
    
    text = re.sub(r'[^\w\s]', '', text)
    
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text