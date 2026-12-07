# آموزش ParsEval

> English: [TUTORIAL.md](TUTORIAL.md)

از نصب تا جدول رده‌بندی، گام‌به‌گام.

## ۱. نصب

فقط پایتون ۳٫۹ یا بالاتر لازم است — ParsEval هیچ وابستگی خارجی ندارد:

```bash
git clone https://github.com/<your-username>/parseval.git
cd parseval
pip install -e .
```

## ۲. دیتاست را اعتبارسنجی کنید

```bash
parseval validate-dataset
```

این دستور فایل `datasets/fa_native_v1.jsonl` ‏(۲۵ تسک در ۵ دسته) را از نظر خطاهای ساختاری بررسی می‌کند. هر وقت دیتاست را ویرایش یا گسترش دادید، دوباره اجراش کنید.

## ۳. اجرای اول: ارائه‌دهنده mock (بدون کلید)

```bash
parseval run --provider mock --model demo-v1 -o results/demo.json
```

ارائه‌دهنده mock پاسخ‌های آماده برمی‌گرداند تا کل پایپ‌لاین — پرامپت، امتیازدهی و فایل نتیجه — را بدون هیچ کلید API ببینید. فایل نتیجه JSON شامل امتیاز کلی، نرخ قبولی، امتیاز هر دسته و جزئیات تک‌تک تسک‌هاست.

گزینه‌های مفید هنگام تکرار و آزمایش:

```bash
# فقط یک دسته
parseval run --provider mock --model demo-v1 --categories persian_coding -o results/coding.json

# فقط ۵ تسک اول
parseval run --provider mock --model demo-v1 --limit 5 -o results/quick.json
```

## ۴. ارزیابی مدل محلی با Ollama

Ollama را با یک مدل دانلودشده روشن کنید و بعد:

```bash
parseval run --provider ollama --model qwen2.5:7b -o results/qwen2.5-7b.json
```

ارائه‌دهنده Ollama به‌صورت پیش‌فرض با `http://localhost:11434` حرف می‌زند.

## ۵. ارزیابی مدل API (سازگار با OpenAI)

```bash
export OPENAI_API_KEY=...
parseval run --provider openai --model gpt-4o-mini -o results/gpt4o-mini.json
```

ارائه‌دهنده `openai` با هر اندپوینت سازگار با OpenAI کار می‌کند (OpenAI، ‏OpenRouter، ‏Groq، ‏Together، ‏vLLM و …). برای اندپوینت‌های غیر OpenAI آدرس پایه را بدهید:

```bash
parseval run --provider openai --model <model-id> --base-url https://openrouter.ai/api/v1 -o results/model.json
```

(کلید API همچنان از متغیر محیطی `OPENAI_API_KEY` خوانده می‌شود.)

## ۶. جدول رده‌بندی بسازید

بعد از چند اجرا، همه فایل‌های JSON یک پوشه نتایج را تجمیع کنید:

```bash
parseval leaderboard results/ -o LEADERBOARD.md
```

## ۷. امتیازها را بخوانید

هر تسک با امتیازدهنده متناسب با دسته‌اش سنجیده می‌شود — بررسی‌های دقیق/ساخت‌یافته برای تسک‌های استخراج، بررسی‌های روبریک‌محور برای ویرایش و ترجمه، و **اجرای واقعی تست** برای تسک‌های `persian_coding`. اعداد اصلی این‌ها هستند:

- **امتیاز کلی (Overall score)** — میانگین امتیاز تسک‌های اجرا
- **نرخ قبولی (Pass rate)** — سهم تسک‌هایی که از آستانه‌شان رد شده‌اند
- **امتیاز دسته‌ها (Category scores)** — همان اعداد به تفکیک پنج حوزه

## ۸. نکته ایمنی (قبل از اجرای واقعی بخوانید)

تسک‌های `persian_coding` کد تولیدشده توسط مدل را روی سیستم شما داخل یک فضای نام محدود اجرا می‌کنند (فقط توابع پایه امن، فهرست مجاز ماژول‌های استاندارد، بدون دسترسی به فایل/شبکه/پردازش). این محدودسازی درون‌پردازشی است و سندباکس کامل **نیست**. مدل‌های ناشناس را داخل Docker یا ماشین مجازی ارزیابی کنید.

## ۹. مشکلات رایج

- **خطای `OPENAI_API_KEY` یا HTTP 401** — متغیر در این شل export نشده، یا کلید متعلق به اندپوینت `--base-url` نیست. هر حساب ارائه‌دهنده کلید خودش را می‌خواهد.
- **خطای اتصال با Ollama** — سرور Ollama روشن نیست، یا مدل دانلود نشده است (`ollama pull qwen2.5:7b`).
- **اجرا کند است** — ۲۵ تسک یعنی ۲۵ فراخوانی مدل با دمای صفر؛ برای بررسی سریع قبل از اجرای کامل از `--limit` و `--categories` استفاده کنید.
- **`validate-dataset` بعد از ویرایش شما خطا می‌دهد** — یک خط JSONL ناقص است یا فیلدی اجباری جا افتاده؛ خطا همان خط را نام می‌برد.
