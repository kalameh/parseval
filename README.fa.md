# ParsEval

> English: [README.md](README.md)

بنچمارک بومی و ابزار ارزیابی مدل‌های زبانی فارسی (LLM Eval Harness) با پشتیبانی از APIهای سازگار با OpenAI و مدل‌های لوکال Ollama.

## تفاوت با بنچمارک‌های موجود

به جای ترجمه ماشینی دیتاست‌های انگلیسی، تمام ۲۵ تسک نسخه اول (`datasets/fa_native_v1.jsonl`) به صورت بومی و در ۵ حوزه واقعی تألیف شده‌اند:

1. `tone_and_editing`: تبدیل لحن محاوره‌ای به رسمی و ویرایش نگارشی
2. `tech_translation`: ترجمه و توضیح مفاهیم فنی بدون لحن ماشینی
3. `persian_coding`: کدنویسی با پرامپت فارسی و ارزیابی خودکار با تست واقعی
4. `admin_summarization`: خلاصه‌سازی و استخراج JSON از متون اداری و قراردادی
5. `cultural_reasoning`: درک ضرب‌المثل‌ها، تقویم خورشیدی و ظرایف زبانی فارسی

## قابلیت‌ها

- سه دسته ارائه‌دهنده: هر API سازگار با OpenAI ‏(`openai`)، ‏Ollama محلی و `mock` برای اجرای آزمایشی بدون کلید
- دستور اعتبارسنجی دیتاست، فیلتر بر اساس دسته و محدودیت تعداد تسک برای تکرارهای سریع
- تولید خودکار جدول رده‌بندی (Leaderboard) از روی پوشه فایل‌های نتیجه
- بدون هیچ وابستگی خارجی؛ فقط کتابخانه استاندارد پایتون

## پیش‌نیازها

- پایتون ۳٫۹ یا بالاتر
- برای اجرای واقعی: یک کلید API از یک سرویس سازگار با OpenAI، یا یک سرور Ollama محلی

## نصب و اجرا

```bash
pip install -e .

# اعتبارسنجی دیتاست
parseval validate-dataset

# اجرای تست سریع بدون نیاز به کلید API (Mock)
parseval run --provider mock --model demo-v1 -o results/demo.json

# ارزیابی مدل لوکال روی Ollama
parseval run --provider ollama --model qwen2.5:7b -o results/qwen2.5-7b.json

# ارزیابی مدل‌های OpenAI / OpenRouter و سرویس‌های سازگار
OPENAI_API_KEY=... parseval run --provider openai --model gpt-4o-mini -o results/gpt4o-mini.json

# تولید خودکار جدول رده‌بندی (Leaderboard)
parseval leaderboard results/ -o LEADERBOARD.md
```

## ⚠️ هشدار امنیتی

تسک‌های حوزه `persian_coding` با اجرای واقعی کد تولیدشده توسط مدل ارزیابی می‌شوند؛ یعنی خروجی مدل روی سیستم شما **اجرا** می‌شود. این اجرا داخل یک محیط محدود انجام می‌شود (فقط توابع پایهٔ امن و فهرست مشخصی از ماژول‌های استاندارد مثل `re` و `math`؛ بدون دسترسی به فایل، شبکه و پردازش‌ها)، اما محدودسازی درون‌پردازشی سندباکس کامل نیست. اگر مدل یا سرویس ناشناسی را ارزیابی می‌کنید، بنچمارک را داخل کانتینر (Docker) یا ماشین مجازی اجرا کنید.

## اجرای تست‌ها

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## مجوز

MIT — فایل [LICENSE](LICENSE) را ببینید. © Kalameh
