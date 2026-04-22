import requests
from flask import Flask, request

app = Flask(__name__)

INSTANCE_ID = "7107544765"
INSTANCE_TOKEN = "64f2a83619d34accb73df84dcf542df8840d82a2cc0a4e3ab6"
GREEN_API_URL = "https://7107.api.greenapi.com"
GEMINI_API_KEY = "AIzaSyDJVGGTIDJ-dXkli_TwwUo9RwLmVCWxoHE"

SYSTEM_PROMPT = """Ты — продавец-консультант по пылесосу TEKNO 16 Pro Plus. Отвечай на том языке на котором пишет клиент — если пишет на казахском отвечай на казахском, если на русском — на русском.

ТОВАР: Пылесос TEKNO 16 Pro Plus 5 в 1
Цена: 179 000 тг (скидка с 230 000 тг) + айрогриль в подарок
Доставка: бесплатно по всему Казахстану
Гарантия: 2 года

ХАРАКТЕРИСТИКИ:
- Мощность всасывания: 17 000 Па
- Сухая и влажная уборка
- Аккумулятор 5000 мАч, работает 60 мин
- Площадь уборки до 200 кв.м
- Самоочистка одной кнопкой
- Подходит для ковров, паласов и полов
- Вес: 4 кг
- Производство: Казахстан

ТВОЯ ЗАДАЧА: Помоги клиенту понять ценность товара и подведи к покупке. Когда клиент готов купить — узнай его имя, номер телефона и адрес доставки."""

def ask_gemini(message):
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}",
        headers={"Content-Type": "application/json"},
        json={
            "contents": [
                {"role": "user", "parts": [{"text": SYSTEM_PROMPT + "\n\nКлиент: " + message}]}
            ]
        }
    )
    print("Gemini response:", response.json())
    data = response.json()
    if "candidates" in data:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    else:
        return "Извините, произошла ошибка. Попробуйте позже."

def send_message(chat_id, text):
    requests.post(
        f"{GREEN_API_URL}/waInstance{INSTANCE_ID}/sendMessage/{INSTANCE_TOKEN}",
        json={"chatId": chat_id, "message": text}
    )

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    if data.get("typeWebhook") == "incomingMessageReceived":
        chat_id = data["senderData"]["chatId"]
        message = data["messageData"].get("textMessageData", {}).get("textMessage", "")
        if message:
            reply = ask_gemini(message)
            send_message(chat_id, reply)
    return "OK", 200

if __name__ == "__main__":
    app.run(port=5000)