from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import easyocr
import joblib
import os
import uuid

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model", "scam_model.pkl")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

# OCR okuyucu
reader = easyocr.Reader(['tr', 'en'])

# ML modeli
model = joblib.load(MODEL_PATH)


def analyze_message(message):

    message_lower = message.lower()

    suspicious_keywords = {
        "iban": 25,
        "para gönder": 35,
        "para iste": 25,
        "havale": 25,
        "eft": 25,
        "şifre": 40,
        "güvenlik kod": 35,
        "tc kimlik": 40,
        "kart bilgi": 45,
        "kredi kart": 30,
        "kredi onay": 25,
        "kredi başvuru": 20,
        "ödeme": 15,
        "hesap": 10,
        "link": 20,
        "tıkla": 20,
        "ödül": 20,
        "kazandınız": 30,
        "kazand": 20,
        "acil": 15,
        "hemen": 10,
        "banka": 20,
        "doğrulama": 20,
        "doğrula": 20,
        "kargo ücret": 25,
        "kurye": 15,
        "vergi borc": 25,
        "el konul": 25,
        "yatırım fırsat": 20,
        "büyük kazanç": 20,
        "torun": 15
    }

    found_words = []

    risk_score = 0

    # Kelime bazlı analiz
    for word, score in suspicious_keywords.items():

        if word in message_lower:
            found_words.append(word)
            risk_score += score

    # ML model tahmini
    try:

        prediction = model.predict([message])[0]

        if prediction == 1:
            risk_score += 15

    except:
        pass

    # Güvenli kısa mesajlar
    safe_messages = [
        "naber",
        "selam",
        "merhaba",
        "iyi misin",
        "napıyorsun",
        "günaydın",
        "iyi geceler"
    ]

    if message_lower.strip() in safe_messages:
        risk_score = 0

    # Çok kısa mesajlar
    if len(message_lower.split()) <= 2 and len(found_words) == 0:
        risk_score = 5

    # Risk limiti
    if risk_score > 100:
        risk_score = 100

    # Risk kategorisi
    if risk_score >= 75:
        risk = "Tehlikeli"

    elif risk_score >= 35:
        risk = "Şüpheli"

    else:
        risk = "Güvenli"

    # Açıklamalar
    if risk == "Tehlikeli":

        explanation = (
            "Bu mesaj yüksek riskli olarak değerlendirildi. "
            "Mesaj içerisinde para transferi, banka bilgileri veya kullanıcıyı yönlendirmeye yönelik "
            "dolandırıcılık şüphesi taşıyan ifadeler tespit edildi. "
            "Bu tür mesajlar phishing ve sosyal mühendislik saldırılarında sık kullanılmaktadır."
        )

        recommendation = (
            "Göndericinin kimliğini doğrulamadan işlem yapmayın. "
            "IBAN, şifre, kart bilgisi veya kişisel verilerinizi paylaşmayın. "
            "Şüpheli bağlantılara tıklamayın."
        )

    elif risk == "Şüpheli":

        explanation = (
            "Mesaj içerisinde dikkat edilmesi gereken bazı ifadeler bulundu. "
            "Mesaj doğrudan zararlı görünmese de kullanıcıyı işlem yapmaya yönlendiren kelimeler içeriyor olabilir. "
            "Bu nedenle dikkatli olunması önerilir."
        )

        recommendation = (
            "Göndericinin kimliğini doğrulayın. "
            "Bilinmeyen bağlantılara tıklamayın ve para transferi yapmadan önce dikkatli olun."
        )

    else:

        explanation = (
            "Mesaj güvenli görünüyor. "
            "Dolandırıcılık, phishing veya zararlı içerik şüphesi oluşturacak önemli bir ifade tespit edilmedi."
        )

        recommendation = (
            "Yine de bilinmeyen kişilerden gelen bağlantılara karşı dikkatli olun."
        )

    return {
        "risk": risk,
        "score": risk_score,
        "explanation": explanation,
        "recommendation": recommendation,
        "suspicious_words": found_words,
        "extracted_text": message
    }


# ANA SAYFA (Demo Arayüzü)
@app.route("/")
def home():
    return render_template("index.html")


# MESAJ ANALİZİ
@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.json

    if not data or "message" not in data:

        return jsonify({
            "risk": "Güvenli",
            "score": 0,
            "explanation": "Mesaj bulunamadı.",
            "recommendation": "Lütfen bir mesaj girin.",
            "suspicious_words": [],
            "extracted_text": ""
        })

    message = data["message"]

    result = analyze_message(message)

    return jsonify(result)


# GÖRSEL ANALİZİ
@app.route("/analyze-image", methods=["POST"])
def analyze_image():

    if "image" not in request.files:

        return jsonify({
            "risk": "Güvenli",
            "score": 0,
            "explanation": "Görsel bulunamadı.",
            "recommendation": "Lütfen bir görsel yükleyin.",
            "suspicious_words": [],
            "extracted_text": ""
        })

    image = request.files["image"]

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    image_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.jpg")

    image.save(image_path)

    # OCR ile metin çıkar
    results = reader.readtext(image_path)

    extracted_text = " ".join([text[1] for text in results])

    # Analiz yap
    analysis = analyze_message(extracted_text)

    analysis["extracted_text"] = extracted_text

    # Geçici dosyayı sil
    if os.path.exists(image_path):
        os.remove(image_path)

    return jsonify(analysis)


if __name__ == "__main__":
    app.run(debug=True)