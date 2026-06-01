from src.preprocess import clean_text

ASPECT_KEYWORDS = {
    "lezzet": [
        # --- POZİTİF ---
        "lezzetli", "lezzet", "harika", "mükemmel", "nefis", "tadı", "tad",
        "yemek", "yemekler", "lezzetliydi", "güzeldi", "bayıldım", "enfes",
        "süper", "muhteşem", "inanılmaz", "efsane", "çok güzel", "fevkalade",
        "taze", "kaliteli", "doyurucu", "bol", "porsiyon",
        # yeni pozitif
        "birinci sınıf", "ağız sulandırıcı", "parmak yedirir", "mis gibi",
        "vazgeçilmez", "yeniden gelirim", "tavsiye ederim", "alkışlarım",
        "başarılı", "ustalıkla", "şef elinden", "ev yapımı", "doğal",
        "organik", "körpe", "yumuşak", "çıtır", "kremsi", "aromatik",
        "özgün", "geleneksel", "otantik tarif", "el yapımı", "içi dolu",
        "malzeme kalitesi", "taze malzeme", "iyi pişmiş", "tam kıvamında",
        "mükemmel pişmiş", "leziz", "yummy", "harikasın", "muhteşemdi",
        "damağımda kaldı", "damak zevkine hitap", "beklentimi karşıladı",
        "beklentimin üzerinde", "şaşırttı", "hayran kaldım", "etkilendim",
        "favorim oldu", "en iyi", "eşsiz", "benzersiz", "unutulmaz",
        "tatmin edici", "dolu dolu", "kabarık", "zengin içerik",
        "dengeli lezzet", "tat dengesi", "baharatlı", "aromalı",
        "özenle hazırlanmış", "özel tarif", "gizli tarif",
        # --- NEGATİF ---
        "kötü", "berbat", "tatsız", "soğuk", "bayat", "beğenmedim",
        "rezalet", "iğrenç", "pişmemiş", "yanmış", "kokmuş", "sönük",
        "az", "küçük porsiyon", "kalitesiz", "beklediğim gibi değil",
        # yeni negatif
        "çiğ", "fazla pişmiş", "kuru", "sert", "yavan", "tuzsuz",
        "fazla tuzlu", "fazla yağlı", "hamur gibi", "lastik gibi",
        "donuk", "dondurulmuş gibi", "mikrodalgadan çıkmış",
        "hazır gıda gibi", "konserve tadı", "fabrika tadı",
        "yapay", "tatlandırıcı", "katkılı", "bozuk", "küflü",
        "ekşimiş", "acı", "kimyasal tat", "plastik gibi",
        "gözüme batmadı", "yutamadım", "yiyemedim", "tabağım kaldı",
        "yüksek beklentiyi karşılamadı", "hayal kırıklığı",
        "aldatıcı", "kandırmaca", "fotoğraftaki gibi değil",
        "küçük geldi", "az geldi", "doyurmadı", "pahalısına değmedi",
        "tekrar gelmem", "tavsiye etmem", "önermem",
    ],

    "hizmet": [
        # --- POZİTİF ---
        "servis", "garson", "personel", "çalışan", "hizmet", "ilgili",
        "güler yüzlü", "kibar", "hızlı", "güleryüzlü", "nazik", "yardımsever",
        "profesyonel", "alakadar", "ilgilendiler", "gülen", "sempatik",
        # yeni pozitif
        "güler yüz", "gülümsedi", "karşıladı", "hoş karşıladı",
        "içten", "samimi", "sıcakkanlı", "cana yakın", "anlayışlı",
        "sabırlı", "dikkatli", "özenli", "titiz", "hızlı servis",
        "anında geldi", "bekletmedi", "dakik", "zamanında", "çabuk",
        "pratik", "verimli", "düzenli", "aksaksız", "sorunsuz",
        "taleplerimizi dinledi", "isteğimizi yerine getirdi",
        "önerdi", "menü bilgisi", "bilgili garson", "uzman",
        "ekip çalışması", "koordineli", "ahenkli çalışma",
        "teşekkür etti", "uğurladı", "yolcu etti",
        "geri bildirimi dinledi", "şikayeti çözdü",
        "ikram etti", "jest yaptı", "sürpriz yaptı",
        "doğum günü kutladı", "özel ilgi", "vip hizmet",
        # --- NEGATİF ---
        "yavaş", "ilgisiz", "kaba", "beklettiler", "bekledik", "gereksiz",
        "umursamaz", "soğuk davrandı", "saygısız", "patavatsız", "işe yaramaz",
        "bekleme", "geç geldi", "unuttu", "yanlış getirdi",
        # yeni negatif
        "fütursuz", "dağınık", "karmaşık", "tutarsız",
        "dalgın", "dikkatsiz", "yanımdan geçti", "görmezden geldi",
        "sormadı", "sormaya gelmedi", "masa başına uğramadı",
        "uzun bekleme", "saatler bekledi", "yarım saat bekledik",
        "siparişimizi almadı", "yanlış sipariş", "eksik geldi",
        "fazladan ücret", "hesap hatası", "kasada sorun",
        "sinirli davrandı", "asık yüzlü", "sert konuştu",
        "tartışmaya girdi", "özür dilemedi", "kabadayılık",
        "konuşmak istemedi", "telefonda meşguldü",
        "masayı toplamadı", "pislik bıraktı",
        "servisi bırakıp gitti", "ayrıldı ortalarda yok",
    ],

    "atmosfer": [
        # --- POZİTİF ---
        "ortam", "atmosfer", "dekorasyon", "mekan", "ambiyans", "manzara",
        "müzik", "sakin", "temiz", "ferah", "güzel", "harika", "romantik",
        "şık", "zarif", "hoş", "rahat", "konforlu", "bakımlı", "modern",
        "nostaljik", "otantik", "samimi",
        # yeni pozitif
        "aydınlık", "geniş", "havadar", "iç açıcı", "göz alıcı",
        "estetik", "tasarım", "dekor", "iç tasarım", "mimarisi",
        "özgün tasarım", "tematik", "konsept", "hikayesi var",
        "instagram worthy", "fotoğrafı çekilir", "büyüledi",
        "etkileyici görünüm", "tertemiz", "lekesiz", "pırıl pırıl",
        "hijyenik", "steril", "düzenli", "tertipli", "titizlikle",
        "yeşillik", "çiçekli", "bahçeli", "teras", "balkon",
        "deniz manzarası", "orman manzarası", "şehir manzarası",
        "gün batımı", "romantik ışıklandırma", "loş ışık", "mum ışığı",
        "canlı müzik", "playlist güzeldi", "ses seviyesi uygun",
        "çocuk dostu", "engelli dostu", "evcil hayvan dostu",
        "park yeri", "kolay ulaşım", "merkezi konum",
        "oturma düzeni", "rahat koltuk", "geniş masa",
        # --- NEGATİF ---
        "gürültülü", "pis", "sıkışık", "dar", "kalabalık", "kirli",
        "kokulu", "eski", "bakımsız", "soğuk", "rahatsız", "karanlık",
        "dumanlı", "sıcak", "bunaltıcı",
        # yeni negatif
        "küf kokusu", "yemek kokusu sinmiş", "sigara kokusu",
        "tuvalet kokusu", "kötü havalandırma", "havasız",
        "rutubetli", "nemli", "yıpranmış", "eskimiş", "solgun",
        "boyası dökülmüş", "hasar görmüş", "kırık",
        "çatlak", "pislik", "toz", "leke", "böcek",
        "fare", "hamamböceği", "sinek", "tahtakurusu",
        "tuvaleti pis", "lavabo kirli", "sabun yok",
        "kağıt havlu yok", "tıkalı lavabo",
        "masalar sık", "oturmak rahatsız", "sandalye kırık",
        "zemin kaygan", "dökülen yemek temizlenmedi",
        "gürültülü müzik", "rahatsız edici müzik",
        "çok kalabalık", "kuyruk beklettik",
        "park yeri yok", "ulaşmak zor",
    ],

    "fiyat": [
        # --- POZİTİF ---
        "uygun", "makul", "hesaplı", "ekonomik", "değer", "fiyat performans",
        "ucuz", "mantıklı", "bütçe dostu", "normal fiyat", "gayet uygun",
        # yeni pozitif
        "fiyatına değer", "parasını veriyor", "değerinde",
        "fiyat kalite dengesi", "fiyat kalite oranı", "mükemmel fiyat",
        "iyi fiyat", "cazip fiyat", "harika fiyat", "ideal fiyat",
        "kampanya", "indirim", "özel teklif", "happy hour",
        "öğle menüsü fiyatı", "set menü avantajı",
        "bedava", "ücretsiz", "ikram", "hediye",
        "sadakat kartı", "puan kazandım",
        "tatmin edici fiyat", "memnun fiyat",
        "abartmıyor", "müşteri odaklı fiyat",
        # --- NEGATİF ---
        "pahalı", "fahiş", "çok pahalı", "fiyatı yüksek", "kazık",
        "değmez", "abartılı fiyat", "aşırı pahalı", "cüzdanı yakıyor",
        "fiyat", "fiyatlar",
        # yeni negatif
        "çok pahalıydı", "fiyat şoku", "hesap şoku",
        "beklediğimden pahalı", "gizli ücret", "ekstra ücret",
        "servis ücreti yüksek", "kapak parası", "masa parası",
        "su parası", "ekmek parası", "çerez parası",
        "menüde yazmıyor", "fiyat yok menüde", "şeffaf değil",
        "fiyat farkı", "fatura hatalı", "fazla para aldılar",
        "pahalıya geldi", "bütçemi aştı", "paramın karşılığını alamadım",
        "lüks fiyat ama değil", "fiyatı haklı kılmıyor",
        "orantısız", "dengesiz fiyat",
    ]
}

POSITIVE_WORDS = {
    # lezzet
    "lezzetli", "harika", "mükemmel", "nefis", "enfes", "güzeldi", "bayıldım",
    "süper", "muhteşem", "inanılmaz", "efsane", "taze", "kaliteli", "doyurucu",
    "birinci sınıf", "ağız sulandırıcı", "parmak yedirir", "mis gibi",
    "vazgeçilmez", "başarılı", "doğal", "organik", "körpe", "yumuşak",
    "çıtır", "kremsi", "aromatik", "özgün", "leziz", "yummy",
    "damağımda kaldı", "etkilendim", "hayran kaldım", "favorim oldu",
    "en iyi", "eşsiz", "benzersiz", "unutulmaz", "tatmin edici",
    "dengeli lezzet", "aromalı", "özenle hazırlanmış",
    # hizmet
    "ilgili", "güler yüzlü", "kibar", "hızlı", "güleryüzlü", "nazik",
    "yardımsever", "profesyonel", "alakadar", "sempatik",
    "içten", "samimi", "sıcakkanlı", "cana yakın", "anlayışlı",
    "sabırlı", "dikkatli", "özenli", "titiz", "dakik", "zamanında",
    "çabuk", "pratik", "verimli", "düzenli", "aksaksız", "sorunsuz",
    # atmosfer
    "sakin", "temiz", "ferah", "romantik", "şık", "zarif", "hoş", "rahat",
    "konforlu", "bakımlı", "modern", "otantik", "samimi",
    "aydınlık", "geniş", "havadar", "estetik", "hijyenik",
    "tertipli", "pırıl pırıl", "bahçeli", "büyüledi",
    # fiyat
    "uygun", "makul", "hesaplı", "ekonomik", "değer", "ucuz", "mantıklı",
    "fiyatına değer", "parasını veriyor", "cazip fiyat", "iyi fiyat",
}

NEGATIVE_WORDS = {
    # lezzet
    "kötü", "berbat", "tatsız", "soğuk", "bayat", "beğenmedim", "rezalet",
    "iğrenç", "pişmemiş", "yanmış", "kokmuş", "kalitesiz",
    "çiğ", "kuru", "sert", "yavan", "tuzsuz", "donuk",
    "yapay", "bozuk", "küflü", "ekşimiş", "yiyemedim",
    "hayal kırıklığı", "doyurmadı", "tavsiye etmem",
    # hizmet
    "yavaş", "ilgisiz", "kaba", "beklettiler", "bekledik", "umursamaz",
    "saygısız", "işe yaramaz",
    "dalgın", "dikkatsiz", "görmezden geldi", "sinirli davrandı",
    "asık yüzlü", "sert konuştu", "özür dilemedi",
    # atmosfer
    "gürültülü", "pis", "sıkışık", "kirli", "bakımsız", "bunaltıcı",
    "rutubetli", "yıpranmış", "çatlak", "pislik", "böcek",
    "tuvaleti pis", "zemini kaygan",
    # fiyat
    "pahalı", "fahiş", "kazık", "değmez", "abartılı",
    "fiyat şoku", "hesap şoku", "gizli ücret", "orantısız",
    "paramın karşılığını alamadım",
}

NEGATION_TRIGGERS = {
    "değil", "değildi", "değilmiş", "yok", "yoktu", "hiç", "hiçbir",
    "olmadı", "olmayan", "beğenmedim", "beklediğim gibi değil",
    "hiç de", "pek değil", "asla", "kesinlikle değil",
    "maalesef", "ne yazık ki", "beklentimi karşılamadı",
}


def _token_window(tokens, idx, window=3):
    """idx'ten önceki window kadar tokena bak, negasyon var mı?"""
    start = max(0, idx - window)
    preceding = tokens[start:idx]
    return any(t in NEGATION_TRIGGERS for t in preceding)


def analyze_aspects(text: str) -> dict:
    """
    Her aspect için 'pozitif' / 'negatif' / 'karışık' / 'belirsiz' döner.
    Negasyon farkındalığı: 'lezzetli değildi' → negatif olarak işlenir.
    """
    cleaned = clean_text(text)
    tokens = cleaned.split()

    results = {}

    for aspect, keywords in ASPECT_KEYWORDS.items():
        pos_score = 0
        neg_score = 0

        for kw in keywords:
            if kw not in cleaned:
                continue

            kw_tokens = kw.split()
            for i, token in enumerate(tokens):
                if token == kw_tokens[0] and tokens[i:i+len(kw_tokens)] == kw_tokens:
                    negated = _token_window(tokens, i)

                    if kw in POSITIVE_WORDS:
                        if negated:
                            neg_score += 1
                        else:
                            pos_score += 1
                    elif kw in NEGATIVE_WORDS:
                        if negated:
                            pos_score += 1
                        else:
                            neg_score += 1

        if pos_score == 0 and neg_score == 0:
            results[aspect] = "belirsiz"
        elif pos_score > neg_score:
            results[aspect] = "pozitif"
        elif neg_score > pos_score:
            results[aspect] = "negatif"
        else:
            results[aspect] = "karışık"

    return results


