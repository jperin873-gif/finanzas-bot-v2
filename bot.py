import telebot
import json
import os
from datetime import datetime
from telebot import types

TOKEN = "8660627977:AAFvpE8jxVTfAbPeqfaVspz0L6p00yWRQ0g"
bot = telebot.TeleBot(8660627977:AAFvpE8jxVTfAbPeqfaVspz0L6p00yWRQ0g)

DATA_FILE = "datos.json"

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump({"saldo": 0, "movimientos": []}, f)

def cargar():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def guardar(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

def menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("➕ Agregar ingreso", "➖ Registrar envío")
    markup.row("📊 Ver resumen", "🧾 Ver movimientos")
    markup.row("🔄 Reiniciar saldo")
    return markup

@bot.message_handler(commands=['start'])
def inicio(m):
    bot.send_message(m.chat.id, "💰 Panel de Finanzas", reply_markup=menu())

@bot.message_handler(func=lambda m: True)
def manejar(m):
    data = cargar()

    if m.text == "➕ Agregar ingreso":
        msg = bot.send_message(m.chat.id, "Escribe el monto a ingresar:")
        bot.register_next_step_handler(msg, agregar_ingreso)

    elif m.text == "➖ Registrar envío":
        msg = bot.send_message(m.chat.id, "Escribe el monto a enviar:")
        bot.register_next_step_handler(msg, registrar_envio)

    elif m.text == "📊 Ver resumen":
        mostrar_resumen(m.chat.id)

    elif m.text == "🧾 Ver movimientos":
        mostrar_movimientos(m.chat.id)

    elif m.text == "🔄 Reiniciar saldo":
        data["saldo"] = 0
        data["movimientos"] = []
        guardar(data)
        bot.send_message(m.chat.id, "Saldo reiniciado.", reply_markup=menu())

def agregar_ingreso(m):
    try:
        monto = float(m.text)
        data = cargar()
        data["saldo"] += monto
        data["movimientos"].append({
            "tipo": "ingreso",
            "monto": monto,
            "hora": datetime.now().strftime("%H:%M"),
        })
        guardar(data)
        bot.send_message(m.chat.id, "Ingreso registrado.", reply_markup=menu())
    except:
        bot.send_message(m.chat.id, "Monto inválido.", reply_markup=menu())

def registrar_envio(m):
    try:
        monto = float(m.text)
        data = cargar()
        data["saldo"] -= monto
        data["movimientos"].append({
            "tipo": "envio",
            "monto": monto,
            "hora": datetime.now().strftime("%H:%M"),
        })
        guardar(data)
        bot.send_message(m.chat.id, "Envío registrado.", reply_markup=menu())
    except:
        bot.send_message(m.chat.id, "Monto inválido.", reply_markup=menu())

def mostrar_resumen(chat_id):
    data = cargar()
    ingresos = sum(m["monto"] for m in data["movimientos"] if m["tipo"] == "ingreso")
    envios = sum(m["monto"] for m in data["movimientos"] if m["tipo"] == "envio")

    mensaje = f"""
📊 RESUMEN

💵 Total ingresado: {ingresos:.2f}
💸 Total enviado: {envios:.2f}

🏦 Saldo actual: {data['saldo']:.2f}
"""
    bot.send_message(chat_id, mensaje, reply_markup=menu())

def mostrar_movimientos(chat_id):
    data = cargar()
    if not data["movimientos"]:
        bot.send_message(chat_id, "No hay movimientos.", reply_markup=menu())
        return

    texto = "🧾 Últimos movimientos:\n\n"
    for m in data["movimientos"][-10:]:
        signo = "+" if m["tipo"] == "ingreso" else "-"
        texto += f"{m['hora']} {signo}{m['monto']:.2f}\n"

    bot.send_message(chat_id, texto, reply_markup=menu())

bot.delete_webhook()
bot.infinity_polling(skip_pending=True)
