🇬🇧 English | 🇹🇷 [Türkçe](#turkce)

# Scam Message Detector API 🛡️

A Flask API that analyzes text messages (or images containing text, via OCR) and scores them for phishing / scam risk in Turkish.

## Features

- `POST /analyze` — analyzes a plain text message
- `POST /analyze-image` — extracts text from an uploaded image (EasyOCR) and analyzes it
- Risk scoring combines a weighted suspicious-keyword scan (IBAN, "kredi kartı", "kargo ücreti", "güvenlik kodu", ...) with a trained ML classifier (TF-IDF + Naive Bayes, adds +15 when it predicts scam)
- Returns a risk level (`Güvenli` / `Şüpheli` / `Tehlikeli`), a 0–100 score, an explanation, a recommendation, and the list of matched suspicious words
- Score thresholds: **35+** is `Şüpheli`, **75+** is `Tehlikeli`
- Includes a small demo web page (text box + image upload)

## Project Structure

```
app.py              Flask API + risk-scoring logic
model/
  train_model.py    trains the TF-IDF + Naive Bayes classifier
  dataset.csv        labeled training examples (scam / safe)
  scam_model.pkl     trained model (included; re-generate with train_model.py)
templates/
  index.html         simple demo page (text + image upload)
uploads/              temporary storage for uploaded images (created at runtime, auto-cleaned)
```

## Tech Stack

- Python, Flask, flask-cors
- EasyOCR (image → text extraction)
- scikit-learn (TF-IDF + Multinomial Naive Bayes), joblib

## Getting Started

```bash
pip install -r requirements.txt
python model/train_model.py       # optional: re-trains and saves model/scam_model.pkl
python app.py                     # starts the API on http://127.0.0.1:5000
```

The first start downloads the EasyOCR language models (Turkish and English), so it needs an internet connection and may take a while.

### Example request

```bash
curl -X POST http://127.0.0.1:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"message": "Tebrikler kazandınız! Hemen IBAN gönderin ödül için tıklayın"}'
```

## Model quality

`model/train_model.py` evaluates the classifier with 5-fold stratified cross-validation (the labeled dataset is small, so a single train/test split would be unreliable):

| Metric | Value |
|---|---|
| Accuracy | 0.85 |
| Precision (scam) | 0.78 |
| Recall (scam) | 1.00 |
| F1 (scam) | 0.88 |

**Known limitation:** the training set (`model/dataset.csv`) has 52 labeled examples (28 scam, 24 safe) — enough for a portfolio demo, not for production use. The model over-predicts "scam" on some safe messages (lower precision than recall), which is an acceptable trade-off for a security tool (false alarms are safer than missed scams), but it should not be treated as a reliable classifier without a much larger, more diverse dataset. The keyword list in `app.py` catches common Turkish scam phrasing (kredi kartı, kargo ücreti, güvenlik kodu, torun dolandırıcılığı, vergi borcu, ...) but is not exhaustive.

> **Note:** this is a demo. `app.py` runs with `debug=True` and CORS enabled for all origins. Restrict both before exposing it publicly.

## License

MIT

---

<a id="turkce"></a>

# 🇹🇷 Türkçe — Dolandırıcılık Mesajı Tespit API'si 🛡️

Metin mesajlarını (veya OCR ile içinde metin bulunan görselleri) analiz edip Türkçe phishing / dolandırıcılık riskine göre puanlayan bir Flask API'si.

## Özellikler

- `POST /analyze` — düz metin mesajını analiz eder
- `POST /analyze-image` — yüklenen görseldeki metni çıkarır (EasyOCR) ve analiz eder
- Risk puanı, ağırlıklı şüpheli kelime taramasını (IBAN, "kredi kartı", "kargo ücreti", "güvenlik kodu", ...) eğitilmiş bir ML sınıflandırıcıyla (TF-IDF + Naive Bayes; dolandırıcılık tahmin ederse +15 puan ekler) birleştirir
- Risk seviyesi (`Güvenli` / `Şüpheli` / `Tehlikeli`), 0–100 arası puan, açıklama, öneri ve eşleşen şüpheli kelimelerin listesini döndürür
- Puan eşikleri: **35 ve üzeri** `Şüpheli`, **75 ve üzeri** `Tehlikeli`
- Küçük bir demo web sayfası içerir (metin kutusu + görsel yükleme)

## Proje Yapısı

```
app.py              Flask API + risk puanlama mantığı
model/
  train_model.py    TF-IDF + Naive Bayes sınıflandırıcısını eğitir
  dataset.csv        etiketli eğitim örnekleri (dolandırıcılık / güvenli)
  scam_model.pkl     eğitilmiş model (dahildir; train_model.py ile yeniden üretilebilir)
templates/
  index.html         basit demo sayfası (metin + görsel yükleme)
uploads/              yüklenen görsellerin geçici klasörü (çalışma anında oluşur, otomatik temizlenir)
```

## Kullanılan Teknolojiler

- Python, Flask, flask-cors
- EasyOCR (görselden metin çıkarma)
- scikit-learn (TF-IDF + Multinomial Naive Bayes), joblib

## Kurulum

```bash
pip install -r requirements.txt
python model/train_model.py       # isteğe bağlı: modeli yeniden eğitir ve model/scam_model.pkl dosyasını kaydeder
python app.py                     # API'yi http://127.0.0.1:5000 adresinde başlatır
```

İlk açılışta EasyOCR dil modelleri (Türkçe ve İngilizce) indirilir; bu yüzden internet bağlantısı gerekir ve biraz zaman alabilir.

### Örnek istek

```bash
curl -X POST http://127.0.0.1:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"message": "Tebrikler kazandınız! Hemen IBAN gönderin ödül için tıklayın"}'
```

## Model Kalitesi

`model/train_model.py`, sınıflandırıcıyı 5 katlı tabakalı çapraz doğrulama (stratified 5-fold cross-validation) ile değerlendirir. Etiketli veri seti küçük olduğu için tek bir eğitim/test bölmesi güvenilir olmazdı:

| Metrik | Değer |
|---|---|
| Accuracy | 0.85 |
| Precision (dolandırıcılık) | 0.78 |
| Recall (dolandırıcılık) | 1.00 |
| F1 (dolandırıcılık) | 0.88 |

**Bilinen sınırlama:** Eğitim seti (`model/dataset.csv`) 52 etiketli örnekten oluşur (28 dolandırıcılık, 24 güvenli). Bu, portfolyo demosu için yeterlidir ama gerçek kullanım için değildir. Model bazı güvenli mesajları yanlışlıkla "dolandırıcılık" olarak işaretler (precision, recall'dan düşüktür). Bir güvenlik aracı için bu kabul edilebilir bir takas olsa da (yanlış alarm, kaçırılmış dolandırıcılıktan daha güvenlidir), çok daha büyük ve çeşitli bir veri seti olmadan güvenilir bir sınıflandırıcı sayılmamalıdır. `app.py` içindeki kelime listesi yaygın Türkçe dolandırıcılık ifadelerini (kredi kartı, kargo ücreti, güvenlik kodu, torun dolandırıcılığı, vergi borcu, ...) yakalar ama kapsamlı değildir.

> **Not:** Bu bir demodur. `app.py` `debug=True` ile çalışır ve CORS tüm kaynaklara açıktır. Herkese açık yayınlamadan önce ikisini de kısıtlayın.

## Lisans

MIT
