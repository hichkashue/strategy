# Polymarket BTC 5m Telegram Bot (Paper-first)

این پروژه یک ربات تلگرام **اتوماتیک** برای استراتژی معکوس‌گیری روی استریک‌های ۳/۴تایی در مارکت ۵ دقیقه‌ای BTC در Polymarket است.

## چیزی که الان ساخته شده
- مانیتورینگ مارکت `btc-updown-5m-1771848600`
- تشخیص الگوی استراتژی:
  - بعد از ۳ نتیجه پشت‌سرهم یکسان ⇒ ورود در جهت مخالف
  - اگر ۴تایی شد ⇒ یکبار دیگر ورود در جهت مخالف
  - اگر ۵تایی شد ⇒ توقف ورود تا شکستن استریک
- قابلیت تنظیم از تلگرام:
  - حجم: `/setsize 10`
  - سقف قیمت ورود: `/setprice 0.40`
- حالت Paper Mode (پیش‌فرض)
- ثبت نتایج در SQLite برای فورواردتست و آمار (`/stats`)

---

## معماری ربات
- `bot/polymarket.py`: خواندن داده از Gamma/CLOB عمومی
- `bot/strategy.py`: منطق کامل استراتژی
- `bot/service.py`: موتور اجرا (پولینگ + سیگنال + ثبت ترید)
- `bot/main.py`: ربات تلگرام و فرمان‌ها
- `bot/db.py`: مدل دیتابیس و آمار

---

## نکته مهم درباره Wallet/Sign و ترید واقعی در Polymarket
برای حالت Real Trade باید این مسیر را تکمیل کنید:
1. کیف پول (EOA/Privy) که به اکانت Polymarket متصل است.
2. گرفتن/ساخت API keyها (key/secret/passphrase) طبق داکس Builders.
3. امضای سفارش‌های CLOB (EIP-712) با کلید مرتبط.
4. ارسال سفارش Limit/Market به CLOB و مدیریت cancel/fill.

در این ریپو، حالت Live عمداً به‌صورت scaffold قرار داده شده (`LiveExecutor`) تا ابتدا paper/forward test کامل شود.

---

## راه‌اندازی سریع (لوکال)
### 1) پیش‌نیاز
- Python 3.11+

### 2) نصب
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 3) ساخت `.env`
```env
TELEGRAM_TOKEN=...
ALLOWED_CHAT_ID=123456789
POLYMARKET_EVENT_SLUG=btc-updown-5m-1771848600
POLL_INTERVAL_SEC=12
DEFAULT_ORDER_USD=10
DEFAULT_MAX_ENTRY_PRICE=0.40
PAPER_MODE=true
SQLITE_PATH=bot.db
```

### 4) اجرا
```bash
python -m bot.main
```

### 5) فرمان‌های تلگرام
- `/startbot`
- `/stopbot`
- `/setsize 10`
- `/setprice 0.40`
- `/stats`

---

## راه‌اندازی روی هاست (VPS)
1. کد را روی سرور clone کنید.
2. مثل لوکال venv بسازید و نصب کنید.
3. فایل `.env` را ست کنید.
4. با `systemd` اجرا کنید:

نمونه `/etc/systemd/system/polymarket-bot.service`
```ini
[Unit]
Description=Polymarket Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/opt/polymarket-bot
EnvironmentFile=/opt/polymarket-bot/.env
ExecStart=/opt/polymarket-bot/.venv/bin/python -m bot.main
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

سپس:
```bash
sudo systemctl daemon-reload
sudo systemctl enable polymarket-bot
sudo systemctl start polymarket-bot
sudo systemctl status polymarket-bot
```

---

## توسعه بعدی پیشنهادی
- تکمیل `LiveExecutor` با CLOB signed order flow
- محاسبه PnL نهایی هر ترید بعد از resolve
- افزودن داشبورد FastAPI + نمودار win-rate
- افزودن استاپ شرطی روزانه (حد ضرر / حد تعداد ترید)
