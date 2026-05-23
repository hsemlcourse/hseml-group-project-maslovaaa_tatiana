import requests

from telegram import (
    Update,
    ReplyKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

TOKEN = ""

API_URL = "http://127.0.0.1:8001/predict"

MENU, ROOMS, AREA, FLOOR, FLOORS_TOTAL, METRO_TIME, METRO_STATION = range(7)


# КНОПКИ

main_keyboard = ReplyKeyboardMarkup(
    [
        ["🏠 Предсказать стоимость аренды"],
        ["❌ Отмена"]
    ],
    resize_keyboard=True
)


# START

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Я бот, который может предсказать "
        "стоимость аренды квартиры в Москве.\n\n"
        "Я учитываю:\n"
        "• количество комнат\n"
        "• площадь\n"
        "• этаж\n"
        "• время до метро\n"
        "• ближайшую станцию метро\n\n"
        "Нажми кнопку ниже, чтобы начать.\n"
        "Если нужна помощь, напиши /help",
        reply_markup=main_keyboard
    )

    return MENU


# МЕНЮ

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    if text == "🏠 Предсказать стоимость аренды":

        context.user_data.clear()

        await update.message.reply_text(
            "📌 Введите количество комнат:\n\n"
            "Например: 1, 2, 3"
        )

        return ROOMS

    elif text == "❌ Отмена":

        await update.message.reply_text(
            "❌ Действие отменено.",
            reply_markup=main_keyboard
        )

        return MENU

    else:

        await update.message.reply_text(
            "Используйте кнопки меню 👇"
        )

        return MENU


# ROOMS

async def rooms(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        rooms_value = float(update.message.text)

        if rooms_value <= 0:
            raise ValueError

        context.user_data["rooms"] = rooms_value

        await update.message.reply_text(
            "📐 Введите площадь квартиры в м²:"
        )

        return AREA

    except:

        await update.message.reply_text(
            "Введите корректное количество комнат."
        )

        return ROOMS


# AREA

async def area(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        area_value = float(update.message.text)

        if area_value <= 0:
            raise ValueError

        context.user_data["area"] = area_value

        await update.message.reply_text(
            "🏢 Введите этаж:"
        )

        return FLOOR

    except:

        await update.message.reply_text(
            "Введите корректную площадь."
        )

        return AREA


# FLOOR

async def floor(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        floor_value = int(update.message.text)

        if floor_value <= 0:
            raise ValueError

        context.user_data["floor"] = floor_value

        await update.message.reply_text(
            "🏙 Введите количество этажей в доме:"
        )

        return FLOORS_TOTAL

    except:

        await update.message.reply_text(
            "Введите корректный этаж."
        )

        return FLOOR


# FLOORS TOTAL

async def floors_total(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        floors_total_value = int(update.message.text)

        if floors_total_value <= 0:
            raise ValueError

        context.user_data["floors_total"] = floors_total_value

        await update.message.reply_text(
            "🚇 Введите время до метро "
            "в минутах:"
        )

        return METRO_TIME

    except:

        await update.message.reply_text(
            "Введите корректное количество этажей."
        )

        return FLOORS_TOTAL


# METRO TIME

async def metro_time(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        metro_time_value = int(update.message.text)

        if metro_time_value < 0:
            raise ValueError

        context.user_data["metro_time"] = metro_time_value

        await update.message.reply_text(
            "🚉 Введите ближайшую станцию метро:\n\n"
            "Например:\n"
            "Киевская\n"
            "Белорусская\n"
            "Парк Культуры"
        )

        return METRO_STATION

    except:

        await update.message.reply_text(
            "Введите корректное время до метро."
        )

        return METRO_TIME


# METRO STATION

async def metro_station(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        metro_station_value = update.message.text.strip()

        if len(metro_station_value) < 2:
            raise ValueError

        context.user_data["metro_station"] = metro_station_value

        # FEATURE ENGINEERING

        context.user_data["floor_ratio"] = (
            context.user_data["floor"] /
            context.user_data["floors_total"]
        )

        await update.message.reply_text(
            "⏳ Считаю стоимость..."
        )

        # API REQUEST

        response = requests.post(
            API_URL,
            json=context.user_data
        )

        # API ERROR

        if response.status_code != 200:

            await update.message.reply_text(
                "❌ Ошибка API.\n"
                "Проверьте, запущен ли FastAPI."
            )

            return MENU

        result = response.json()

        # UNKNOWN METRO

        if "error" in result:

            await update.message.reply_text(
                f"❌ {result['error']}"
            )

            return MENU

        prediction = result["predicted_price"]

        # RESPONSE

        await update.message.reply_text(
            "💰 Предсказанная стоимость аренды:\n\n"
            f"{int(prediction):,} ₽".replace(",", " ")
        )

        await update.message.reply_text(
            "✅ Можете сделать ещё одно предсказание 👇",
            reply_markup=main_keyboard
        )

        return MENU

    except:

        await update.message.reply_text(
            "Введите корректное название станции метро."
        )

        return METRO_STATION


# CANCEL

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "❌ Действие отменено.",
        reply_markup=main_keyboard
    )

    return MENU


# HELP

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "ℹ️ Бот предсказывает стоимость "
        "аренды квартиры в Москве.\n\n"
        "Для предсказания понадобятся:\n"
        "• комнаты\n"
        "• площадь\n"
        "• этаж\n"
        "• этажность дома\n"
        "• время до метро\n"
        "• ближайшая станция метро\n\n"
        "Нажмите:\n"
        "🏠 Предсказать стоимость аренды"
    )


# MAIN

def main():

    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(

        entry_points=[
            CommandHandler("start", start)
        ],

        states={

            MENU: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    menu
                )
            ],

            ROOMS: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    rooms
                )
            ],

            AREA: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    area
                )
            ],

            FLOOR: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    floor
                )
            ],

            FLOORS_TOTAL: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    floors_total
                )
            ],

            METRO_TIME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    metro_time
                )
            ],

            METRO_STATION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    metro_station
                )
            ],
        },

        fallbacks=[
            CommandHandler("cancel", cancel)
        ]
    )

    app.add_handler(conv_handler)

    app.add_handler(
        CommandHandler("help", help_command)
    )

    print("Bot started...")

    app.run_polling()


if __name__ == "__main__":
    main()