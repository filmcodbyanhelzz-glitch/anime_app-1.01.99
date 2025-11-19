from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import logging
import json

from config import settings

logger = logging.getLogger(__name__)

class TelegramBotHandler:
    """Обработчик Telegram бота для AnimeAxis"""
    
    def __init__(self):
        if not settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
            logger.warning("Telegram bot token not configured")
            self.application = None
            return
            
        self.application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
        self.setup_handlers()
        logger.info("Telegram bot handler initialized")
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        if not self.application:
            return
            
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("catalog", self.catalog_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CallbackQueryHandler(self.button_handler))
        
        logger.info("Telegram bot handlers setup completed")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        logger.info(f"User {user.id} started the bot")
        
        keyboard = [
            [InlineKeyboardButton("🎬 Открыть AnimeAxis", web_app=WebAppInfo(url=settings.BASE_URL))],
            [InlineKeyboardButton("📺 Каталог", callback_data="catalog")],
            [InlineKeyboardButton("🔍 Поиск", callback_data="search")],
            [InlineKeyboardButton("📚 История", callback_data="history")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        welcome_text = f"""
👋 Добро пожаловать в <b>AnimeAxis</b>, {user.first_name}!

🎉 <b>Откройте для себя мир аниме</b> с нашим мини-приложением:

• 📺 <b>Просмотр аниме</b> в высоком качестве
• 🔍 <b>Умный поиск</b> по всему каталогу  
• 📚 <b>История просмотров</b> и прогресс
• 🎨 <b>Удобный интерфейс</b> с темной темой

🚀 <b>Нажмите кнопку ниже</b> чтобы начать просмотр!
        """
        
        await update.message.reply_text(
            welcome_text, 
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def catalog_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /catalog"""
        user = update.effective_user
        logger.info(f"User {user.id} requested catalog")
        
        webapp_url = f"{settings.BASE_URL}/catalog.html"
        keyboard = [
            [InlineKeyboardButton("📺 Открыть каталог", web_app=WebAppInfo(url=webapp_url))],
            [InlineKeyboardButton("🏠 Главная", callback_data="main")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "📺 <b>Каталог аниме</b>\n\n"
            "Откройте полный каталог аниме в нашем приложении! "
            "Вы найдете все доступные сериалы с удобной навигацией и поиском.",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """
<b>AnimeAxis - помощь по командам</b>

🎬 <b>Основные команды:</b>
/start - Главное меню
/catalog - Открыть каталог аниме
/help - Эта справка

📱 <b>Как использовать:</b>
1. Нажмите кнопку "Открыть AnimeAxis"
2. Выберите аниме из каталога
3. Начните просмотр!

🔧 <b>Возможности:</b>
• Просмотр аниме в высоком качестве
• История просмотров
• Поиск по каталогу
• Темная тема

📞 <b>Поддержка:</b>
Если у вас возникли проблемы, свяжитесь с нами через социальные сети в приложении.
        """
        
        await update.message.reply_text(help_text, parse_mode='HTML')
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий на кнопки"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        logger.info(f"User {query.from_user.id} pressed button: {data}")
        
        if data == "main":
            await self.send_main_menu(query)
        elif data == "catalog":
            await self.send_catalog_menu(query)
        elif data == "search":
            await self.send_search_menu(query)
        elif data == "history":
            await self.send_history_menu(query)
    
    async def send_main_menu(self, query):
        """Отправка главного меню"""
        keyboard = [
            [InlineKeyboardButton("🎬 Открыть AnimeAxis", web_app=WebAppInfo(url=settings.BASE_URL))],
            [InlineKeyboardButton("📺 Каталог", callback_data="catalog")],
            [InlineKeyboardButton("🔍 Поиск", callback_data="search")],
            [InlineKeyboardButton("📚 История", callback_data="history")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = """
🏠 <b>Главное меню AnimeAxis</b>

Добро пожаловать в мир аниме! Выберите действие:

🎬 <b>Открыть приложение</b> - Полный доступ ко всем функциям
📺 <b>Каталог</b> - Просмотр всего доступного аниме  
🔍 <b>Поиск</b> - Найти конкретное аниме
📚 <b>История</b> - Ваши просмотренные серии

🚀 <b>Рекомендуем начать с открытия приложения!</b>
        """
        
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='HTML')
    
    async def send_catalog_menu(self, query):
        """Отправка меню каталога"""
        webapp_url = f"{settings.BASE_URL}/catalog.html"
        keyboard = [
            [InlineKeyboardButton("📺 Открыть каталог", web_app=WebAppInfo(url=webapp_url))],
            [InlineKeyboardButton("🏠 Главная", callback_data="main")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📺 <b>Каталог аниме</b>\n\n"
            "Откройте полный каталог чтобы просмотреть все доступные аниме сериалы. "
            "Вы можете фильтровать по жанрам, году выпуска и статусу.",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def send_search_menu(self, query):
        """Отправка меню поиска"""
        webapp_url = f"{settings.BASE_URL}/search.html"
        keyboard = [
            [InlineKeyboardButton("🔍 Открыть поиск", web_app=WebAppInfo(url=webapp_url))],
            [InlineKeyboardButton("🏠 Главная", callback_data="main")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🔍 <b>Поиск аниме</b>\n\n"
            "Используйте поиск чтобы быстро найти нужное аниме по названию, "
            "жанру или описанию. Поиск работает по всему каталогу.",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def send_history_menu(self, query):
        """Отправка меню истории"""
        webapp_url = f"{settings.BASE_URL}/history.html"
        keyboard = [
            [InlineKeyboardButton("📚 Открыть историю", web_app=WebAppInfo(url=webapp_url))],
            [InlineKeyboardButton("🏠 Главная", callback_data="main")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📚 <b>История просмотров</b>\n\n"
            "Просмотрите вашу историю просмотров и продолжайте смотреть "
            "с того места, где остановились. Все ваши прогрессы сохраняются автоматически.",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def set_webhook(self):
        """Установка webhook для бота"""
        if not self.application:
            return
            
        webhook_url = f"https://your-backend-domain.com/webhook"
        await self.application.bot.set_webhook(webhook_url)
        logger.info(f"Webhook set to: {webhook_url}")
    
    async def process_update(self, update_data):
        """Обработка входящего обновления от Telegram"""
        if not self.application:
            return
            
        update = Update.de_json(update_data, self.application.bot)
        await self.application.process_update(update)

# Создание глобального экземпляра бота
telegram_bot = TelegramBotHandler()