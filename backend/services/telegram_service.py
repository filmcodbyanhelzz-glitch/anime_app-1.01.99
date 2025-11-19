import logging
from typing import Dict, Any, Optional
import httpx
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, CallbackContext

from config import settings

logger = logging.getLogger(__name__)

class TelegramService:
    """Сервис для работы с Telegram API"""
    
    def __init__(self):
        self.bot_token = settings.TELEGRAM_BOT_TOKEN
        self.bot = Bot(token=self.bot_token) if self.bot_token else None
        self.application = None
        self.setup_bot()
    
    def setup_bot(self):
        """Настройка Telegram бота"""
        if not self.bot_token or self.bot_token == "your_telegram_bot_token_here":
            logger.warning("Telegram bot token not configured")
            return
        
        try:
            self.application = Application.builder().token(self.bot_token).build()
            self.setup_handlers()
            logger.info("Telegram bot setup completed")
        except Exception as e:
            logger.error(f"Error setting up Telegram bot: {e}")
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        if not self.application:
            return
        
        # Команда /start
        self.application.add_handler(CommandHandler("start", self.start_command))
        
        # Команда /help
        self.application.add_handler(CommandHandler("help", self.help_command))
        
        # Команда /catalog
        self.application.add_handler(CommandHandler("catalog", self.catalog_command))
        
        logger.info("Telegram bot handlers setup completed")
    
    async def start_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /start"""
        user = update.effective_user
        welcome_text = f"""
👋 Привет, {user.first_name}!

Добро пожаловать в <b>AnimeAxis</b> - лучшую платформу для просмотра аниме в Telegram!

🎬 <b>Основные возможности:</b>
• 📺 Просмотр аниме в высоком качестве
• 🔍 Умный поиск по каталогу
• 📚 История просмотров
• 🎨 Удобный интерфейс

🚀 <b>Чтобы начать:</b>
1. Нажмите кнопку меню ниже
2. Выберите "Открыть приложение"
3. Наслаждайтесь просмотром!

📖 <b>Команды:</b>
/start - Главное меню
/catalog - Открыть каталог
/help - Помощь

Приятного просмотра! 🍿
        """
        
        # Создание клавиатуры с WebApp кнопкой
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
        
        keyboard = [
            [InlineKeyboardButton(
                "🎬 Открыть AnimeAxis",
                web_app=WebAppInfo(url=settings.BASE_URL)
            )],
            [InlineKeyboardButton("📺 Каталог", callback_data="catalog"),
             InlineKeyboardButton("🔍 Поиск", callback_data="search")],
            [InlineKeyboardButton("📚 История", callback_data="history"),
             InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def help_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /help"""
        help_text = """
<b>AnimeAxis - помощь и поддержка</b>

🤔 <b>Как использовать:</b>
1. Нажмите кнопку "Открыть AnimeAxis" в меню бота
2. В открывшемся приложении выберите аниме
3. Начните просмотр!

🎮 <b>Основные функции:</b>
• <b>Каталог</b> - Просмотр всех доступных аниме
• <b>Поиск</b> - Поиск по названию и жанрам
• <b>История</b> - Ваши просмотренные серии
• <b>Избранное</b> - Сохраненные аниме

🔧 <b>Команды бота:</b>
/start - Главное меню
/catalog - Открыть каталог
/help - Эта справка

📞 <b>Поддержка:</b>
Если у вас возникли проблемы или есть предложения, свяжитесь с нами:
• Telegram: @animeaxis_support
• Email: support@animeaxis.com

Приятного использования! ✨
        """
        
        await update.message.reply_text(help_text, parse_mode='HTML')
    
    async def catalog_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /catalog"""
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
        
        catalog_url = f"{settings.BASE_URL}/catalog.html"
        
        keyboard = [
            [InlineKeyboardButton(
                "📺 Открыть каталог",
                web_app=WebAppInfo(url=catalog_url)
            )],
            [InlineKeyboardButton("🏠 Главная", callback_data="main")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        catalog_text = """
<b>📺 Каталог аниме</b>

Откройте полный каталог аниме чтобы:
• Просмотреть все доступные сериалы
• Отфильтровать по жанрам и годам
• Найти новинки и популярные тайтлы
• Узнать рейтинги и описания

Каталог постоянно обновляется и пополняется новыми аниме!
        """
        
        await update.message.reply_text(
            catalog_text,
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def send_notification(self, user_id: int, message: str, parse_mode: str = 'HTML'):
        """Отправка уведомления пользователю"""
        if not self.bot:
            logger.warning("Bot not initialized, cannot send notification")
            return False
        
        try:
            await self.bot.send_message(
                chat_id=user_id,
                text=message,
                parse_mode=parse_mode
            )
            return True
        except Exception as e:
            logger.error(f"Error sending notification to {user_id}: {e}")
            return False
    
    async def broadcast_message(self, user_ids: list, message: str):
        """Массовая рассылка сообщений"""
        if not self.bot:
            return
        
        success_count = 0
        for user_id in user_ids:
            try:
                await self.bot.send_message(
                    chat_id=user_id,
                    text=message,
                    parse_mode='HTML'
                )
                success_count += 1
            except Exception as e:
                logger.error(f"Error broadcasting to {user_id}: {e}")
        
        logger.info(f"Broadcast completed: {success_count}/{len(user_ids)} successful")
        return success_count
    
    async def set_webhook(self, webhook_url: str):
        """Установка webhook для бота"""
        if not self.bot:
            return False
        
        try:
            await self.bot.set_webhook(webhook_url)
            logger.info(f"Webhook set to: {webhook_url}")
            return True
        except Exception as e:
            logger.error(f"Error setting webhook: {e}")
            return False
    
    async def get_bot_info(self) -> Optional[Dict[str, Any]]:
        """Получение информации о боте"""
        if not self.bot:
            return None
        
        try:
            bot_info = await self.bot.get_me()
            return {
                "id": bot_info.id,
                "username": bot_info.username,
                "first_name": bot_info.first_name,
                "can_join_groups": bot_info.can_join_groups,
                "can_read_all_group_messages": bot_info.can_read_all_group_messages,
                "supports_inline_queries": bot_info.supports_inline_queries
            }
        except Exception as e:
            logger.error(f"Error getting bot info: {e}")
            return None
    
    async def process_update(self, update_data: Dict[str, Any]):
        """Обработка входящего обновления"""
        if not self.application:
            return
        
        try:
            update = Update.de_json(update_data, self.application.bot)
            await self.application.process_update(update)
        except Exception as e:
            logger.error(f"Error processing update: {e}")

# Глобальный экземпляр сервиса
telegram_service = TelegramService()