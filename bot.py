
import os
import time
import uuid
from datetime import datetime
import telebot
from telebot import types

# ==============================================================================
# 1. НАСТРОЙКИ БОТА (ВПИШИ СВОЙ ТОКЕН, ID И ЮЗЕРНЕЙМ БОТА НИЖЕ)
# ==============================================================================
BOT_TOKEN = "9148226037:AAEZyl0ZAjdy0Sl1HM3txhrkh3y3DuqvBkg"
ADMIN_ID = 5284604419  # Твой цифровой ID (узнать в @userinfobot)
BOT_USERNAME = "FafajahahwBot"  # Например: GarantNftStars_bot
SERVICE_FEE_PERCENT = 5.0  # Комиссия гаранта (%)

IMAGES = {
    "main_menu": "blue_cards/main_menu.png",
    "profile": "blue_cards/profile.png",
    "create_deal": "blue_cards/create_deal.png",
    "active_deal": "blue_cards/active_deal.png",
    "rules": "blue_cards/rules.png",
    "dispute": "blue_cards/dispute.png",
}

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

users_db = {}
deals_db = {}
user_drafts = {}

def ensure_user(user):
    uid = user.id
    if uid not in users_db:
        users_db[uid] = {
            "user_id": uid,
            "username": user.username or "Без_юзернейма",
            "full_name": user.full_name or "Пользователь",
            "balance_rub": 0.0,
            "balance_usdt": 0.0,
            "balance_ton": 0.0,
            "card_details": "Не привязана",
            "usdt_wallet": "Не привязан",
            "ton_wallet": "Не привязан",
            "deals_count": 0,
            "reg_date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        }
    elif user.username:
        users_db[uid]["username"] = user.username
    return users_db[uid]

def send_screen(chat_id: int, section_key: str, text: str, markup=None):
    photo = IMAGES.get(section_key, "").strip()
    if photo:
        try:
            if os.path.exists(photo):
                with open(photo, "rb") as ph:
                    bot.send_photo(chat_id, photo=ph, caption=text, reply_markup=markup)
                    return
            bot.send_photo(chat_id, photo=photo, caption=text, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup, disable_web_page_preview=True)

def notify_admin(text: str):
    try:
        bot.send_message(ADMIN_ID, f"🩵 <b>ЛОГ GARANT BOT</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\n{text}")
    except Exception:
        pass

def bottom_reply_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton("💠 Создать сделку"),
        types.KeyboardButton("💎 Мои сделки"),
    )
    kb.add(
        types.KeyboardButton("🩵 Личный кабинет"),
        types.KeyboardButton("❄️ Мои реквизиты"),
    )
    kb.add(
        types.KeyboardButton("🫧 Как пользоваться"),
        types.KeyboardButton("🕊️ Поддержка / Спор"),
    )
    return kb

def back_home_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🩵 В главное меню", callback_data="back_main"))
    return kb



def main_inline_kb():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("💠 Создать сделку", callback_data="nav_create"),
        types.InlineKeyboardButton("💎 Мои сделки", callback_data="nav_deals"),
    )
    kb.add(
        types.InlineKeyboardButton("🩵 Личный кабинет", callback_data="nav_profile"),
        types.InlineKeyboardButton("❄️ Мои реквизиты", callback_data="menu_requisites"),
    )
    kb.add(
        types.InlineKeyboardButton("🫧 Как пользоваться", callback_data="nav_rules"),
        types.InlineKeyboardButton("🕊️ Поддержка / Спор", callback_data="nav_support"),
    )
    return kb

@bot.callback_query_handler(func=lambda call: call.data.startswith("nav_"))
def cb_nav_inline(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    action = call.data.replace("nav_", "")
    if action == "create":
        start_create_deal(call.message.chat.id, call.from_user)
    elif action == "deals":
        show_my_deals(call.message.chat.id, call.from_user)
    elif action == "profile":
        show_profile(call.message.chat.id, call.from_user)
    elif action == "rules":
        show_rules(call.message.chat.id)
    elif action == "support":
        msg = bot.send_message(call.message.chat.id, "🕊️ <b>ПОДДЕРЖКА</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\n✍️ Напишите ваш вопрос или номер сделки:")
        bot.register_next_step_handler(msg, process_support_msg)

@bot.message_handler(commands=["start"])
def cmd_start(message: types.Message):
    ensure_user(message.from_user)
    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith("deal_"):
        deal_id = parts[1].replace("deal_", "").strip()
        open_deal_card(message.chat.id, message.from_user, deal_id)
        return

    text = (
        f"🩵 <b>GARANT BOT — Безопасные сделки</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"Покупайте и продавайте NFT, Stars и товары без риска.\n"
        f"Деньги замораживаются до подтверждения получения.\n\n"
        f"👇 <b>Выберите нужный раздел внизу:</b>"
    )
    bot.send_message(message.chat.id, "🩵", reply_markup=bottom_reply_kb())
    send_screen(message.chat.id, "main_menu", text, main_inline_kb())

@bot.callback_query_handler(func=lambda call: call.data == "back_main")
def cb_back_main(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    ensure_user(call.from_user)
    text = (
        f"🩵 <b>ГЛАВНОЕ МЕНЮ</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"Выберите нужное действие на клавиатуре ниже:"
    )
    send_screen(call.message.chat.id, "main_menu", text, main_inline_kb())

@bot.message_handler(func=lambda m: m.text in [
    "💠 Создать сделку", "💎 Мои сделки", "🩵 Личный кабинет",
    "❄️ Мои реквизиты", "🫧 Как пользоваться", "🕊️ Поддержка / Спор"
])
def handle_bottom_keyboard(message: types.Message):
    ensure_user(message.from_user)
    t = message.text
    if t == "💠 Создать сделку":
        start_create_deal(message.chat.id, message.from_user)
    elif t == "💎 Мои сделки":
        show_my_deals(message.chat.id, message.from_user)
    elif t == "🩵 Личный кабинет":
        show_profile(message.chat.id, message.from_user)
    elif t == "❄️ Мои реквизиты":
        show_requisites(message.chat.id, message.from_user)
    elif t == "🫧 Как пользоваться":
        show_rules(message.chat.id)
    elif t == "🕊️ Поддержка / Спор":
        msg = bot.send_message(message.chat.id, "🕊️ <b>ПОДДЕРЖКА</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\n✍️ Напишите ваш вопрос или номер сделки:")
        bot.register_next_step_handler(msg, process_support_msg)

def show_rules(chat_id: int):
    text = (
        f"🫧 <b>КАК ПРОХОДИТ СДЕЛКА</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"1️⃣ Покупатель создаёт сделку и кидает ссылку продавцу.\n"
        f"2️⃣ Продавец принимает условия.\n"
        f"3️⃣ Покупатель оплачивает (средства замораживаются).\n"
        f"4️⃣ Продавец передаёт товар и жмёт <i>«Я передал товар»</i>.\n"
        f"5️⃣ Покупатель проверяет и жмёт <i>«Подтвердить получение»</i>."
    )
    send_screen(chat_id, "rules", text, back_home_kb())


def show_profile(chat_id: int, user):
    u = ensure_user(user)
    text = (
        f"🩵 <b>ЛИЧНЫЙ КАБИНЕТ</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"🆔 ID: <code>{u['user_id']}</code> | @{u['username']}\n"
        f"🤝 Сделок завершено: <b>{u['deals_count']}</b>\n\n"
        f"💰 <b>ВАШ БАЛАНС:</b>\n"
        f"• 🇷🇺 RUB: <code>{u['balance_rub']:.2f} ₽</code>\n"
        f"• 💵 USDT: <code>{u['balance_usdt']:.2f} USDT</code>\n"
        f"• 💎 TON: <code>{u['balance_ton']:.2f} TON</code>"
    )
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("➕ Пополнить баланс", callback_data="topup_start"),
        types.InlineKeyboardButton("📤 Вывести средства", callback_data="withdraw_start"),
        types.InlineKeyboardButton("❄️ Мои реквизиты", callback_data="menu_requisites"),
    )
    send_screen(chat_id, "profile", text, kb)

def show_requisites(chat_id: int, user):
    u = ensure_user(user)
    text = (
        f"❄️ <b>МОИ РЕКВИЗИТЫ</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"🏦 <b>Карта РФ / СБП:</b> <code>{u['card_details']}</code>\n"
        f"💵 <b>USDT кошелёк:</b> <code>{u['usdt_wallet']}</code>\n"
        f"💎 <b>TON кошелёк:</b> <code>{u['ton_wallet']}</code>"
    )
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("🏦 Привязать Карту РФ / СБП", callback_data="bind_card"),
        types.InlineKeyboardButton("💵 Привязать USDT кошелёк", callback_data="bind_usdt"),
        types.InlineKeyboardButton("💎 Привязать TON кошелёк", callback_data="bind_ton"),
        types.InlineKeyboardButton("➕ Заявка на пополнение баланса", callback_data="topup_start"),
    )
    send_screen(chat_id, "profile", text, kb)

@bot.callback_query_handler(func=lambda call: call.data == "menu_requisites")
def cb_requisites(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    show_requisites(call.message.chat.id, call.from_user)

@bot.callback_query_handler(func=lambda call: call.data.startswith("bind_"))
def cb_bind_req(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    req_type = call.data.replace("bind_", "")
    prompts = {
        "card": "🏦 Введите номер карты РФ / СБП и банк:",
        "usdt": "💵 Введите адрес USDT кошелька и сеть:",
        "ton": "💎 Введите адрес TON кошелька:",
    }
    msg = bot.send_message(call.message.chat.id, prompts[req_type])
    bot.register_next_step_handler(msg, save_requisite, req_type)

def save_requisite(message: types.Message, req_type: str):
    u = ensure_user(message.from_user)
    col_map = {"card": "card_details", "usdt": "usdt_wallet", "ton": "ton_wallet"}
    u[col_map[req_type]] = message.text.strip()
    notify_admin(f"❄️ @{u['username']} (<code>{u['user_id']}</code>) обновил реквизит ({req_type}): <code>{message.text.strip()}</code>")
    bot.send_message(message.chat.id, "✅ <b>Реквизиты сохранены!</b>", reply_markup=bottom_reply_kb())

@bot.callback_query_handler(func=lambda call: call.data == "topup_start")
def cb_topup_start(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    kb = types.InlineKeyboardMarkup(row_width=3)
    kb.add(
        types.InlineKeyboardButton("🇷🇺 RUB", callback_data="topup_cur_RUB"),
        types.InlineKeyboardButton("💵 USDT", callback_data="topup_cur_USDT"),
        types.InlineKeyboardButton("💎 TON", callback_data="topup_cur_TON"),
    )
    bot.send_message(call.message.chat.id, "➕ <b>ПОПОЛНЕНИЕ БАЛАНСА</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\nВыберите валюту:", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("topup_cur_"))
def cb_topup_currency(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    cur = call.data.replace("topup_cur_", "")
    msg = bot.send_message(call.message.chat.id, f"✍️ Введите сумму пополнения в <b>{cur}</b> (например: <code>1000</code>):")
    bot.register_next_step_handler(msg, process_topup_amount, cur)

def process_topup_amount(message: types.Message, currency: str):
    try:
        amount = float(message.text.replace(",", ".").strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        bot.send_message(message.chat.id, "❌ Введите корректное число.", reply_markup=bottom_reply_kb())
        return

    u = ensure_user(message.from_user)
    admin_kb = types.InlineKeyboardMarkup()
    admin_kb.add(types.InlineKeyboardButton(f"✅ Зачислить {amount} {currency}", callback_data=f"adm_addbal_{u['user_id']}_{currency}_{amount}"))
    try:
        bot.send_message(
            ADMIN_ID,
            f"💰 <b>ЗАЯВКА НА ПОПОЛНЕНИЕ</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\n👤 @{u['username']} (<code>{u['user_id']}</code>)\n💵 Сумма: <b>{amount} {currency}</b>",
            reply_markup=admin_kb,
        )
    except Exception:
        pass
    bot.send_message(message.chat.id, f"✅ <b>Заявка на {amount} {currency} отправлена администратору!</b>", reply_markup=bottom_reply_kb())

@bot.callback_query_handler(func=lambda call: call.data.startswith("adm_addbal_"))
def cb_admin_add_balance(call: types.CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        return
    _, _, uid_str, currency, amount_str = call.data.split("_")
    uid, amount = int(uid_str), float(amount_str)
    if uid not in users_db:
        users_db[uid] = {"user_id": uid, "username": "User", "full_name": "User", "balance_rub": 0.0, "balance_usdt": 0.0, "balance_ton": 0.0, "card_details": "Не привязана", "usdt_wallet": "Не привязан", "ton_wallet": "Не привязан", "deals_count": 0, "reg_date": "-"}
    col = {"RUB": "balance_rub", "USDT": "balance_usdt", "TON": "balance_ton"}[currency]
    users_db[uid][col] = round(users_db[uid][col] + amount, 2)
    bot.answer_callback_query(call.id, "✅ Зачислено!")
    bot.edit_message_text(f"✅ Зачислено <b>{amount} {currency}</b> пользователю <code>{uid}</code>.", call.message.chat.id, call.message.message_id)
    try:
        bot.send_message(uid, f"🩵 <b>Баланс пополнен на +{amount} {currency}!</b>", reply_markup=bottom_reply_kb())
    except Exception:
        pass

@bot.callback_query_handler(func=lambda call: call.data == "withdraw_start")
def cb_withdraw_start(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    u = ensure_user(call.from_user)
    notify_admin(f"📤 <b>ЗАЯВКА НА ВЫВОД</b> от @{u['username']} (<code>{u['user_id']}</code>)\nБаланс: RUB={u['balance_rub']} | USDT={u['balance_usdt']} | TON={u['balance_ton']}\nРеквизиты: {u['card_details']} | {u['usdt_wallet']} | {u['ton_wallet']}")
    bot.send_message(call.message.chat.id, "📤 <b>Заявка на вывод отправлена администратору!</b>", reply_markup=bottom_reply_kb())

@bot.message_handler(commands=["money"])
def cmd_admin_money(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) < 3:
        bot.send_message(message.chat.id, "🩵 Формат: <code>/money @username 1000 RUB</code> или <code>/money 123456789 50 USDT</code>")
        return
    target = parts[1].strip()
    try:
        amount = float(parts[2].replace(",", "."))
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма должна быть числом.")
        return
    currency = parts[3].upper() if len(parts) >= 4 else "RUB"
    if currency not in ("RUB", "USDT", "TON"):
        bot.send_message(message.chat.id, "❌ Валюты: RUB, USDT, TON.")
        return

    found_user = None
    if target.lstrip("-").isdigit():
        uid = int(target)
        if uid not in users_db:
            users_db[uid] = {"user_id": uid, "username": "User", "full_name": "User", "balance_rub": 0.0, "balance_usdt": 0.0, "balance_ton": 0.0, "card_details": "Не привязана", "usdt_wallet": "Не привязан", "ton_wallet": "Не привязан", "deals_count": 0, "reg_date": "-"}
        found_user = users_db[uid]
    else:
        nick = target.lstrip("@").lower()
        for u in users_db.values():
            if u["username"].lower() == nick:
                found_user = u
                break

    if not found_user:
        bot.send_message(message.chat.id, f"❌ Пользователь <b>{target}</b> не найден (пусть нажмёт /start или пополните по ID).")
        return

    col = {"RUB": "balance_rub", "USDT": "balance_usdt", "TON": "balance_ton"}[currency]
    found_user[col] = round(found_user[col] + amount, 2)
    bot.send_message(message.chat.id, f"✅ @{found_user['username']} (<code>{found_user['user_id']}</code>): <b>{amount:+} {currency}</b>\nБаланс: <code>{found_user[col]:.2f} {currency}</code>")
    try:
        bot.send_message(found_user["user_id"], f"🩵 <b>Баланс пополнен на +{amount} {currency}!</b>", reply_markup=bottom_reply_kb())
    except Exception:
        pass

def start_create_deal(chat_id: int, user):
    u = ensure_user(user)
    user_drafts[u["user_id"]] = {}
    kb = types.InlineKeyboardMarkup(row_width=3)
    kb.add(
        types.InlineKeyboardButton("🇷🇺 RUB", callback_data="deal_cur_RUB"),
        types.InlineKeyboardButton("💵 USDT", callback_data="deal_cur_USDT"),
        types.InlineKeyboardButton("💎 TON", callback_data="deal_cur_TON"),
    )
    send_screen(chat_id, "create_deal", "💠 <b>СОЗДАНИЕ СДЕЛКИ (1/5)</b>\n〰️〰️〰️〰️〰️〰️〰️〰️〰️\nВыберите валюту расчёта:", kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("deal_cur_"))
def cb_deal_currency(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    cur = call.data.replace("deal_cur_", "")
    user_drafts.setdefault(uid, {})["currency"] = cur
    msg = bot.send_message(call.message.chat.id, f"💰 <b>ШАГ 2/5:</b> Введите сумму товара в <b>{cur}</b>:")
    bot.register_next_step_handler(msg, step_deal_amount)

def step_deal_amount(message: types.Message):
    uid = message.from_user.id
    if uid not in user_drafts:
        return
    try:
        amount = float(message.text.replace(",", ".").strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        msg = bot.send_message(message.chat.id, "❌ Введите число больше нуля:")
        bot.register_next_step_handler(msg, step_deal_amount)
        return

    draft = user_drafts[uid]
    draft["amount"] = round(amount, 2)
    draft["fee_amount"] = round(amount * (SERVICE_FEE_PERCENT / 100.0), 2)
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("💳 Комиссию платит Покупатель", callback_data="deal_fee_buyer"),
        types.InlineKeyboardButton("📦 Комиссию платит Продавец", callback_data="deal_fee_seller"),
        types.InlineKeyboardButton("⚖️ Комиссия 50/50", callback_data="deal_fee_split"),
    )
    bot.send_message(message.chat.id, f"📊 <b>ШАГ 3/5:</b> Комиссия сервиса {SERVICE_FEE_PERCENT}% ({draft['fee_amount']} {draft['currency']}). Кто оплачивает?", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("deal_fee_"))
def cb_deal_fee_payer(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    uid = call.from_user.id
    if uid not in user_drafts:
        return
    payer = call.data.replace("deal_fee_", "")
    draft = user_drafts[uid]
    amount, fee = draft["amount"], draft["fee_amount"]
    if payer == "buyer":
        draft["total_to_pay"], draft["seller_payout"] = round(amount + fee, 2), round(amount, 2)
    elif payer == "seller":
        draft["total_to_pay"], draft["seller_payout"] = round(amount, 2), round(max(0.0, amount - fee), 2)
    else:
        half = round(fee / 2.0, 2)
        draft["total_to_pay"], draft["seller_payout"] = round(amount + half, 2), round(max(0.0, amount - half), 2)

    msg = bot.send_message(call.message.chat.id, "👤 <b>ШАГ 4/5:</b> Укажите <b>@username</b> или ID продавца:")
    bot.register_next_step_handler(msg, step_deal_seller)

def step_deal_seller(message: types.Message):
    uid = message.from_user.id
    if uid not in user_drafts:
        return
    user_drafts[uid]["seller_target"] = message.text.strip()
    msg = bot.send_message(message.chat.id, "📝 <b>ШАГ 5/5:</b> Укажите ссылку на NFT/товар и короткие условия сделки:")
    bot.register_next_step_handler(msg, step_deal_finish)

def step_deal_finish(message: types.Message):
    uid = message.from_user.id
    if uid not in user_drafts:
        return
    u = ensure_user(message.from_user)
    draft = user_drafts.pop(uid)
    deal_id = uuid.uuid4().hex[:8].upper()

    deals_db[deal_id] = {
        "deal_id": deal_id,
        "buyer_id": uid,
        "buyer_username": u["username"],
        "seller_id": None,
        "seller_username": draft["seller_target"],
        "currency": draft["currency"],
        "amount": draft["amount"],
        "total_to_pay": draft["total_to_pay"],
        "seller_payout": draft["seller_payout"],
        "description": message.text.strip(),
        "status": "waiting_seller",
    }

    invite_link = f"https://t.me/{BOT_USERNAME}?start=deal_{deal_id}"
    notify_admin(
        f"🆕 <b>СОЗДАНА СДЕЛКА #{deal_id}</b>\n"
        f"🛒 Покупатель: @{u['username']} (<code>{uid}</code>)\n"
        f"📦 Продавец: {draft['seller_target']}\n"
        f"💰 Сумма: <b>{draft['amount']} {draft['currency']}</b> (оплата: {draft['total_to_pay']})\n"
        f"📝 Условия: {message.text.strip()}"
    )

    text = (
        f"✅ <b>СДЕЛКА #{deal_id} СОЗДАНА!</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"• Сумма: <code>{draft['amount']} {draft['currency']}</code>\n"
        f"• К оплате: <code>{draft['total_to_pay']} {draft['currency']}</code>\n\n"
        f"🔗 <b>Отправьте эту ссылку продавцу:</b>\n"
        f"<code>{invite_link}</code>"
    )
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📂 Открыть карточку сделки", callback_data=f"deal_view_{deal_id}"))
    send_screen(message.chat.id, "active_deal", text, kb)

STATUS_LABELS = {
    "waiting_seller": "⏳ Ожидает продавца",
    "waiting_payment": "💳 Ожидает оплаты",
    "paid": "🔒 Оплачено (передайте товар)",
    "delivered": "📦 Товар передан (проверка)",
    "completed": "🎉 Завершена",
    "disputed": "⚖️ Открыт спор",
    "cancelled": "❌ Отменена",
}

def show_my_deals(chat_id: int, user):
    uid = user.id
    my_list = [d for d in deals_db.values() if d["buyer_id"] == uid or d["seller_id"] == uid]
    if not my_list:
        bot.send_message(chat_id, "💎 <b>У вас пока нет сделок.</b>", reply_markup=bottom_reply_kb())
        return
    kb = types.InlineKeyboardMarkup(row_width=1)
    for d in reversed(my_list):
        kb.add(types.InlineKeyboardButton(f"#{d['deal_id']} | {d['amount']} {d['currency']} — {STATUS_LABELS[d['status']]}", callback_data=f"deal_view_{d['deal_id']}"))
    bot.send_message(chat_id, "💎 <b>ВАШИ СДЕЛКИ:</b>", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("deal_view_"))
def cb_deal_view(call: types.CallbackQuery):
    bot.answer_callback_query(call.id)
    open_deal_card(call.message.chat.id, call.from_user, call.data.replace("deal_view_", ""))

def open_deal_card(chat_id: int, user, deal_id: str):
    ensure_user(user)
    d = deals_db.get(deal_id)
    if not d:
        bot.send_message(chat_id, "❌ Сделка не найдена.", reply_markup=bottom_reply_kb())
        return
    uid = user.id
    text = (
        f"📄 <b>СДЕЛКА #{d['deal_id']}</b>\n"
        f"〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
        f"📊 <b>Статус:</b> {STATUS_LABELS[d['status']]}\n"
        f"🛒 <b>Покупатель:</b> @{d['buyer_username']}\n"
        f"📦 <b>Продавец:</b> {d['seller_username']}\n"
        f"💰 <b>К оплате:</b> <code>{d['total_to_pay']} {d['currency']}</code>\n"
        f"💸 <b>Выплата продавцу:</b> <code>{d['seller_payout']} {d['currency']}</code>\n"
        f"📝 <b>Условия:</b> {d['description']}"
    )
    kb = types.InlineKeyboardMarkup(row_width=1)
    if d["status"] == "waiting_seller" and uid != d["buyer_id"] and d["seller_id"] is None:
        kb.add(types.InlineKeyboardButton("✅ Принять сделку (Я Продавец)", callback_data=f"act_accept_{deal_id}"))
    if d["status"] == "waiting_payment" and uid == d["buyer_id"]:
        kb.add(types.InlineKeyboardButton(f"💳 Оплатить ({d['total_to_pay']} {d['currency']})", callback_data=f"act_pay_{deal_id}"))
    if d["status"] == "paid" and uid == d["seller_id"]:
        kb.add(types.InlineKeyboardButton("📦 Я передал товар", callback_data=f"act_deliver_{deal_id}"))
    if d["status"] == "delivered" and uid == d["buyer_id"]:
        kb.add(types.InlineKeyboardButton("🎉 Подтвердить получение", callback_data=f"act_confirm_{deal_id}"))
    if d["status"] in ("paid", "delivered") and uid in (d["buyer_id"], d["seller_id"]):
        kb.add(types.InlineKeyboardButton("⚖️ Открыть спор", callback_data=f"act_dispute_{deal_id}"))
    kb.add(types.InlineKeyboardButton("🔄 Обновить", callback_data=f"deal_view_{deal_id}"))
    send_screen(chat_id, "active_deal", text, kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith("act_accept_"))
def cb_act_accept(call: types.CallbackQuery):
    deal_id = call.data.replace("act_accept_", "")
    d = deals_db.get(deal_id)
    if not d or d["status"] != "waiting_seller":
        return
    u = ensure_user(call.from_user)
    d["seller_id"], d["seller_username"], d["status"] = u["user_id"], f"@{u['username']}", "waiting_payment"
    bot.answer_callback_query(call.id, "✅ Принято!")
    try:
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("💳 Оплатить сделку", callback_data=f"deal_view_{deal_id}"))
        bot.send_message(d["buyer_id"], f"✅ Продавец принял сделку <b>#{deal_id}</b>! Можете оплачивать:", reply_markup=kb)
    except Exception:
        pass
    open_deal_card(call.message.chat.id, call.from_user, deal_id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("act_pay_"))
def cb_act_pay(call: types.CallbackQuery):
    deal_id = call.data.replace("act_pay_", "")
    d = deals_db.get(deal_id)
    if not d or d["status"] != "waiting_payment" or call.from_user.id != d["buyer_id"]:
        return
    u = ensure_user(call.from_user)
    col = {"RUB": "balance_rub", "USDT": "balance_usdt", "TON": "balance_ton"}[d["currency"]]
    if u[col] < d["total_to_pay"]:
        bot.answer_callback_query(call.id, f"❌ Недостаточно средств! Баланс: {u[col]} {d['currency']}", show_alert=True)
        return
    u[col] = round(u[col] - d["total_to_pay"], 2)
    d["status"] = "paid"
    bot.answer_callback_query(call.id, "✅ Оплачено!")
    notify_admin(f"🔒 Сделка <b>#{deal_id}</b> оплачена ({d['total_to_pay']} {d['currency']}).")
    try:
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("📦 Передать товар", callback_data=f"deal_view_{deal_id}"))
        bot.send_message(d["seller_id"], f"🔒 Сделка <b>#{deal_id}</b> оплачена! Передайте товар покупателю:", reply_markup=kb)
    except Exception:
        pass
    open_deal_card(call.message.chat.id, call.from_user, deal_id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("act_deliver_"))
def cb_act_deliver(call: types.CallbackQuery):
    deal_id = call.data.replace("act_deliver_", "")
    d = deals_db.get(deal_id)
    if not d or d["status"] != "paid" or call.from_user.id != d["seller_id"]:
        return
    d["status"] = "delivered"
    bot.answer_callback_query(call.id, "📦 Отправлено!")
    try:
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("🎉 Подтвердить получение", callback_data=f"deal_view_{deal_id}"))
        bot.send_message(d["buyer_id"], f"📦 Продавец передал товар по сделке <b>#{deal_id}</b>! Проверьте и подтвердите:", reply_markup=kb)
    except Exception:
        pass
    open_deal_card(call.message.chat.id, call.from_user, deal_id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("act_confirm_"))
def cb_act_confirm(call: types.CallbackQuery):
    deal_id = call.data.replace("act_confirm_", "")
    d = deals_db.get(deal_id)
    if not d or d["status"] != "delivered" or call.from_user.id != d["buyer_id"]:
        return
    d["status"] = "completed"
    col = {"RUB": "balance_rub", "USDT": "balance_usdt", "TON": "balance_ton"}[d["currency"]]
    if d["seller_id"] in users_db:
        users_db[d["seller_id"]][col] = round(users_db[d["seller_id"]][col] + d["seller_payout"], 2)
        users_db[d["seller_id"]]["deals_count"] += 1
    if d["buyer_id"] in users_db:
        users_db[d["buyer_id"]]["deals_count"] += 1
    bot.answer_callback_query(call.id, "🎉 Сделка завершена!")
    notify_admin(f"🎉 Сделка <b>#{deal_id}</b> завершена! Продавцу выплачено {d['seller_payout']} {d['currency']}.")
    try:
        bot.send_message(d["seller_id"], f"🎉 Сделка <b>#{deal_id}</b> завершена! На баланс зачислено <b>+{d['seller_payout']} {d['currency']}</b>!", reply_markup=bottom_reply_kb())
    except Exception:
        pass
    open_deal_card(call.message.chat.id, call.from_user, deal_id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("act_dispute_"))
def cb_act_dispute(call: types.CallbackQuery):
    deal_id = call.data.replace("act_dispute_", "")
    d = deals_db.get(deal_id)
    if not d or d["status"] not in ("paid", "delivered"):
        return
    d["status"] = "disputed"
    bot.answer_callback_query(call.id, "⚖️ Спор открыт!")
    notify_admin(f"🚨 <b>СПОР ПО СДЕЛКЕ #{deal_id}</b> от @{call.from_user.username} (<code>{call.from_user.id}</code>)")
    bot.send_message(call.message.chat.id, f"⚖️ Спор по сделке <b>#{deal_id}</b> открыт. Администратор уведомлён.", reply_markup=bottom_reply_kb())

def process_support_msg(message: types.Message):
    u = ensure_user(message.from_user)
    notify_admin(f"🕊️ <b>ПОДДЕРЖКА</b> от @{u['username']} (<code>{u['user_id']}</code>):\n{message.text}")
    bot.send_message(message.chat.id, "✅ Сообщение отправлено администратору!", reply_markup=bottom_reply_kb())

if __name__ == "__main__":
    print("🚀 GARANT BOT запущен в Termux!")
    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=25, skip_pending=True)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"⚠️ Перезапуск: {e}")
            time.sleep(5)
