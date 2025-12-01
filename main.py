import requests
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler, CallbackContext

BOT_TOKEN = "8530255403:AAG1e8Cq9yJhwOM0XkAsbiwsVAavYq9mbXI"
WEBAPP_URL = "YOUR_GOOGLE_APPS_SCRIPT_WEBAPP_URL_HERE"

HELPER, DRIVER, PLATE, CITY, CUSTOMER, LOCATION, PHOTO = range(7)

# Sample dropdowns - get from sheet ideally!
HELPERS = ['CHARMAINE CASTILLO', 'CLYDE', 'DELFIN ORTEGA']
DRIVERS = ['ALEX PESTAÑAS', 'ALEX ZANDRO RAMOS', 'ALTHEA TURGO']
PLATES = ['EUB 555', 'FZ 123A', 'GY 430A']
CITIES = ['LAS PINAS', 'MAKATI', 'MANDALUYONG']
CUSTOMERS = ['ALBA CATERING', 'ANDREA ALBERT', 'BIANCA TANPICACHE']

def start(update: Update, context: CallbackContext):
    reply_markup = ReplyKeyboardMarkup.from_column(HELPERS, one_time_keyboard=True)
    update.message.reply_text('Piliin ang NAME OF HELPER:', reply_markup=reply_markup)
    return HELPER

def helper(update: Update, context: CallbackContext):
    context.user_data['helper'] = update.message.text
    reply_markup = ReplyKeyboardMarkup.from_column(DRIVERS, one_time_keyboard=True)
    update.message.reply_text("Piliin ang DRIVER'S NAME:", reply_markup=reply_markup)
    return DRIVER

def driver(update: Update, context: CallbackContext):
    context.user_data['driver'] = update.message.text
    reply_markup = ReplyKeyboardMarkup.from_column(PLATES, one_time_keyboard=True)
    update.message.reply_text("Piliin ang PLATE NUMBER:", reply_markup=reply_markup)
    return PLATE

def plate(update: Update, context: CallbackContext):
    context.user_data['plate'] = update.message.text
    reply_markup = ReplyKeyboardMarkup.from_column(CITIES, one_time_keyboard=True)
    update.message.reply_text("Piliin ang CITY:", reply_markup=reply_markup)
    return CITY

def city(update: Update, context: CallbackContext):
    context.user_data['city'] = update.message.text
    reply_markup = ReplyKeyboardMarkup.from_column(CUSTOMERS, one_time_keyboard=True)
    update.message.reply_text('Piliin ang COSTUMER NAME:', reply_markup=reply_markup)
    return CUSTOMER

def customer(update: Update, context: CallbackContext):
    context.user_data['customer'] = update.message.text
    # Require location sharing
    location_keyboard = KeyboardButton(text="Send Location", request_location=True)
    reply_markup = ReplyKeyboardMarkup([[location_keyboard]], one_time_keyboard=True)
    update.message.reply_text('Please share your location.', reply_markup=reply_markup)
    return LOCATION

def location(update: Update, context: CallbackContext):
    loc = update.message.location
    context.user_data['latitude'] = loc.latitude
    context.user_data['longitude'] = loc.longitude
    update.message.reply_text('Please take or upload the Proof of Delivery (photo).')
    return PHOTO

def photo(update: Update, context: CallbackContext):
    photo_file = update.message.photo[-1].get_file()
    proof_url = photo_file.file_path  # TEMP: real implementation should download and save this to storage or pass the Telegram file_id for further processing
    context.user_data['proofUrl'] = proof_url

    # Send to Google Sheet
    requests.post(WEBAPP_URL, json=context.user_data)
    update.message.reply_text('Transaction Submitted! Thank you.')
    return ConversationHandler.END

def cancel(update: Update, context: CallbackContext):
    update.message.reply_text('Cancelled.')
    return ConversationHandler.END

def main():
    updater = Updater(BOT_TOKEN)
    dp = updater.dispatcher
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            HELPER: [MessageHandler(Filters.text & ~Filters.command, helper)],
            DRIVER: [MessageHandler(Filters.text & ~Filters.command, driver)],
            PLATE: [MessageHandler(Filters.text & ~Filters.command, plate)],
            CITY: [MessageHandler(Filters.text & ~Filters.command, city)],
            CUSTOMER: [MessageHandler(Filters.text & ~Filters.command, customer)],
            LOCATION: [MessageHandler(Filters.location, location)],
            PHOTO: [MessageHandler(Filters.photo, photo)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    dp.add_handler(conv_handler)
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()