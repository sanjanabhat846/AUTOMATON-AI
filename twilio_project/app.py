from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
import re
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather

app = Flask(__name__)

# ================= CONFIG =================
import os

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = "+17407205195"

# IMPORTANT: MUST BE STRING
BASE_URL = "https://much-childless-mural.ngrok-free.dev"


# ================= DATABASE =================
def get_all_orders():
    conn = sqlite3.connect("orders.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders")
    data = cursor.fetchall()
    conn.close()
    return data


# ================= LOGIN =================
@app.route("/")
def login_page():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    if request.form.get("username") == "admin" and request.form.get("password") == "1234":
        return redirect("/dashboard")
    return "Invalid login"


# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    orders = get_all_orders()
    return render_template("index.html", orders=orders)


# ================= HELP =================
@app.route("/help")
def help_page():
    return render_template("help.html")
@app.route("/add_order", methods=["POST"])
def add_order():
    data = request.get_json()

    name = data.get("name")
    price = data.get("price")

    conn = sqlite3.connect("orders.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            status TEXT
        )
    """)

    cursor.execute(
        "INSERT INTO orders (name, price, status) VALUES (?, ?, ?)",
        (name, price, "placed")
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "added"})


# ================= SMARTCALL PAGE =================
@app.route("/smartcall")
def smartcall():
    return render_template("smartcall.html")


# ================= CALL API =================
@app.route("/call_user", methods=["POST"])
def call_user():
    try:
        data = request.get_json()
        phone = data.get("phone")

        print("📞 Calling:", phone)

        client = Client(account_sid, auth_token)

        # ✅ FIXED LINE (NO https outside quotes)
        client.calls.create(
            to=phone,
            from_=twilio_number,
            url=f"{BASE_URL}/voice"
        )

        return jsonify({"status": "success"})

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"status": "error"}), 500


# ================= LANGUAGE MAP =================
lang_map = {
    "1": ("en", "You selected English."),
    "2": ("hi", "आपने हिंदी चुनी।"),
    "3": ("ta", "நீங்கள் தமிழ் தேர்ந்தெடுத்தீர்கள்"),
    "4": ("te", "మీరు తెలుగు ఎంచుకున్నారు"),
    "5": ("kn", "ನೀವು ಕನ್ನಡ ಆಯ್ಕೆ ಮಾಡಿದ್ದೀರಿ"),
    "6": ("ml", "നിങ്ങൾ മലയാളം തിരഞ്ഞെടുത്തു")
}


@app.route("/voice", methods=["GET", "POST"])
def voice():
    resp = VoiceResponse()

    step = request.values.get("step")
    speech = request.values.get("SpeechResult")

    # STEP 1: ASK ORDER ID
    if not step:
        gather = Gather(
            input="speech",
            action="/voice?step=order",
            speechTimeout="auto"
        )
        gather.say("Please tell your order number.")
        resp.append(gather)
        return str(resp)

    # STEP 2: GET ORDER ID
    if step == "order":
        text = speech.lower() if speech else ""

        numbers = re.findall(r'\d+', text)
        order_id = numbers[0] if numbers else None

        if not order_id:
            resp.say("Invalid order number. Try again.")
            resp.redirect("/voice")
            return str(resp)

        # 🔥 CHECK IF ORDER EXISTS
        conn = sqlite3.connect("orders.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM orders WHERE order_id=?", (order_id,))
        order = cursor.fetchone()

        conn.close()

        if not order:
            resp.say(f"Order {order_id} not found.")
            resp.redirect("/voice")
            return str(resp)

        # Ask next step
        gather = Gather(
            input="speech",
            action=f"/voice?step=action&order_id={order_id}",
            speechTimeout="auto"
        )

        gather.say(f"Order {order_id} found. Say cancel, track, refund, or return.")

        resp.append(gather)
        return str(resp)

    # STEP 3: ACTION
    if step == "action":
        order_id = request.values.get("order_id")
        text = speech.lower() if speech else ""

        if "cancel" in text:
            status = "cancelled"
        elif "refund" in text:
            status = "refund initiated"
        elif "return" in text:
            status = "return requested"
        elif "track" in text:
            status = "out for delivery"
        else:
            resp.say("Sorry, I did not understand.")
            return str(resp)

        # 🔥 UPDATE DATABASE
        conn = sqlite3.connect("orders.db")
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE orders SET status=? WHERE order_id=?",
            (status, order_id)
        )

        conn.commit()
        conn.close()

        resp.say(f"Your order {order_id} is now {status}")
        return str(resp)

    return str(resp)
# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)