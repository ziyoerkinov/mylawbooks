"""
Asosiy bot fayli - Aiogram 3.x
Bot ishga tushirish va routerlarni ulash.
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from handlers import user, admin

# ==================== LOGGING SOZLASH ====================
_stdout_handler = logging.StreamHandler(sys.stdout)
_stdout_handler.stream = open(sys.stdout.fileno(), mode='w', encoding='utf-8', errors='replace', closefd=False)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        _stdout_handler,
        logging.FileHandler("bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Bot ishga tushganda bajariladigan funksiya."""
    logger.info("Bot ishga tushmoqda...")
    await init_db()
    bot_info = await bot.get_me()
    logger.info(f"Bot @{bot_info.username} muvaffaqiyatli ishga tushdi!")


async def on_shutdown(bot: Bot):
    """Bot to'xtaganda bajariladigan funksiya."""
    logger.info("Bot to'xtatilmoqda...")


async def main():
    """Asosiy funksiya - bot va dispatcher sozlash."""
    # Bot yaratish
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # Dispatcher yaratish
    dp = Dispatcher(storage=MemoryStorage())

    # Startup va shutdown hodisalari
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Routerlarni ulash
    dp.include_router(user.router)
    dp.include_router(admin.router)

    # Polling boshlash
    try:
        logger.info("Polling boshlanmoqda...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi (KeyboardInterrupt).")
    except Exception as e:
        logger.critical(f"Bot xatolik bilan to'xtadi: {e}", exc_info=True)
