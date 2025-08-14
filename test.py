import asyncio
import logging
import requests
from telegram import Bot



# === Настройки ===
BINANCE_GAINERS_API = "https://api.binance.com/api/v3/ticker/24hr"
TELEGRAM_TOKEN = "8327248953:AAHVvg7ScwTUB6xCzqa0SUERO9mKn3oHo7w"
TELEGRAM_CHAT_ID = "1086759920"

WATCH_TICKERS = ["LINKUSDT", "MNTUSDT", "CROUSDT"]
VOLUME_THRESHOLD = {
    "LINKUSDT": 2_000_000,
    "MNTUSDT": 1_000_000,
    "CROUSDT": 5_000_000
}

# Логирование
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

bot = Bot(token=TELEGRAM_TOKEN)


# === Получаем данные с Binance ===
def fetch_gainers():
    try:
        r = requests.get(BINANCE_GAINERS_API, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        logger.error(f"Ошибка при запросе Binance API: {e}")
        return {}

    result = {}
    for item in data:
        symbol = item["symbol"]
        if symbol in WATCH_TICKERS:
            result[symbol] = {
                "priceChangePercent": float(item["priceChangePercent"]),
                "quoteVolume": float(item["quoteVolume"]),
                "lastPrice": float(item["lastPrice"])
            }
    return result


# === Проверяем условия и шлём алерт ===
async def check_and_alert():
    gainers = fetch_gainers()
    for sym, info in gainers.items():
        vol = info["quoteVolume"]
        if vol > VOLUME_THRESHOLD[sym]:
            msg = (
                f"🚨 ALERT: {sym}\n"
                f"📈 24h Change: {info['priceChangePercent']:.2f}%\n"
                f"💰 Volume: ${vol:,.0f}\n"
                f"💹 Last Price: {info['lastPrice']}\n"
                f"⚡ Объём выше порога — есть активность на рынке!"
            )
            try:
                await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=msg)
                logger.info(f"Алерт отправлен: {sym}")
            except Exception as e:
                logger.error(f"Ошибка отправки в Telegram: {e}")


# === Главный цикл ===
async def main():
    while True:
        await check_and_alert()
        await asyncio.sleep(3600)  # проверяем раз в час


if __name__ == "__main__":
    asyncio.run(main())
