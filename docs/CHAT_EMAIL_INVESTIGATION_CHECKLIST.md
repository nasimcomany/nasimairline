# چک‌لیست بررسی ایمیل چت و `ChatWidget` (نسخه اول — ۱۴۰۴/۱۰/۰۹)

این سند خروجی بررسی‌های انجام‌شده روی پروژه `nasimairline` است تا بعداً بدون تکرار همان جست‌وجوها، ادامه تست و رفع مشکل انجام شود.

**مشکل گزارش‌شده:** ارسال ایمیل اعلان چت به `grifindorekamyar@gmail.com` در حالی که این آدرس در لیست env گیرنده‌ها نیست (در env به‌عنوان `BLOCKED_EMAILS` آمده).

**محیط گزارش‌شده:** Runflare — Gunicorn (وب)، Celery Worker، Celery Beat.

**شاخه بررسی‌شده در ریپو:** `stage` (HEAD زمان بررسی: `b6de6c5c`).

---

## ۱. خلاصه نتیجه (تا این لحظه)

| موضوع | نتیجه |
|--------|--------|
| دلیل کامنت `ChatWidget` | کامیت `b4b5f37e` — `comment chat widget` (۲۶ دسامبر ۲۰۲۶) — قطع UI چت روی فرانت |
| وجود `grifindorekamyar@gmail.com` در کد فعلی `stage` | فقط در **پیش‌فرض** `BLOCKED_EMAILS` در `nasim/settings.py` — نه در لیست گیرندهٔ فعال چت |
| منبع تاریخی گیرنده | `OWNER_NOTIFY_EMAIL`، `ALWAYS_NOTIFY_EMAILS`، `merge_notification_emails()` — حذف/جایگزینی در کامیت `c220820c` |
| مسیر فعلی گیرنده چت در `stage` | `notification_emails_from_settings('CHAT_NOTIFICATION_EMAILS')` + فیلتر `BLOCKED_EMAILS` در `support/views.py` |
| سایت زنده `https://nasimairlines.ir` | باندل `main.2e136432.js` — **بدون** رشته‌های `chat_session_id` / `support/chat` / `luggage_tracking` در main bundle |
| API چت زنده | `GET https://nasimairlines.ir/api/support/chat/` → `200` با `results: []` |
| `origin/main` vs `stage` | `main` قدیمی‌تر؛ هنوز `ChatWidget` فعال و منطق ایمیل قدیمی‌تر (شامل merge و پیش‌فرض kamyar) |

---

## ۲. فرانت‌اند — `ChatWidget`

### ۲.۱ فایل

- `frontend/src/App.tsx` خط ~۱۰۳: `{/* <ChatWidget /> */}`

### ۲.۲ تاریخچه گیت

```text
git log --oneline -- frontend/src/App.tsx
git blame -L 100,105 frontend/src/App.tsx
```

- کامنت کننده: `b4b5f37ec` — HAMID-PC — پیام: `comment chat widget`

### ۲.۳ نکته مهم

- `ChatProvider` هنوز در `App.tsx` فعال است.
- `HomePage` و فرم جستجو هنوز `openChat()` دارند (`chat:` در لینک‌ها، پیگیری چمدان).
- بدون mount شدن `ChatWidget`، باز شدن چت از UI ممکن است ناقص باشد؛ اما **API بک‌اند** همچنان برای POST پیام چت باز است.

### ۲.۴ بیلد production در ریپو

- کامیت `b6de6c5c` — `Creating an optimized production build.`
- `frontend/build/static/js/main.2e136432.js` — در بررسی محلی، رشته‌های چت در main bundle نبود.

### ۲.۵ چک سایت زنده (انجام شده — تکرار فقط در صورت deploy جدید)

```text
URL: https://nasimairlines.ir/
Script: /static/js/main.2e136432.js
healthz: 200
chat در bundle: false (chat_session_id, /support/chat, luggage_tracking)
```

---

## ۳. بک‌اند — مسیر ارسال ایمیل چت

### ۳.۱ نقطه ورود

- `support/views.py` — `ChatMessageViewSet.perform_create`
- لاگ‌های کلیدی برای جست‌وجو در لاگ Runflare/Gunicorn:
  - `CHAT MESSAGE FORM REACHED`
  - `CHAT MESSAGE SAVED`
  - `CHAT RECIPIENTS`
  - `CHAT EMAIL: before enqueue`
  - `CHAT EMAIL QUEUED`
  - `CELERY ENQUEUE`

### ۳.۲ گیرنده‌ها (کد فعلی `stage`)

1. `notification_emails_from_settings('CHAT_NOTIFICATION_EMAILS', fallback دو آدرس info/PR)`
2. حذف آدرس‌های موجود در `settings.BLOCKED_EMAILS`
3. حذف اجباری `safety@nasimair.com`
4. **دیگر** `merge_notification_emails` / `ALWAYS_NOTIFY` / `OWNER_NOTIFY` در این مسیر صدا زده نمی‌شود.

فایل‌ها:

- `nasim/settings.py` — `BLOCKED_EMAILS`, `CHAT_NOTIFICATION_EMAILS`, `EMAIL_BACKEND`
- `nasim/email_recipients.py` — `notification_emails_from_settings`, `merge_notification_emails` (هنوز برای تیکت/غذا/کابین)
- `nasim/email_backend.py` — فیلتر نهایی گیرنده قبل از SMTP
- `notifications/tasks.py` — `send_email_task` → `send_mail` با `EMAIL_BACKEND` سفارشی

### ۳.۳ سیگنال‌ها

- `support/signals.py` — روی `ChatMessage` post_save:
  - واتساپ و تلگرام: **فعال** (thread)
  - `send_chat_notification_email` در utils: **کامنت** — ایمیل از ViewSet/Celery

### ۳.۴ env مورد انتظار کاربر (ثبت برای مقایسه)

```env
BLOCKED_EMAILS=grifindorekamyar@gmail.com
CHAT_NOTIFICATION_EMAILS=info@nasimair.com,publicrelation@nasimair.com
COMPLAINT_NOTIFICATION_EMAILS=info@nasimair.com,publicrelation@nasimair.com,hamid.mohammadnian.1998@gmail.com
ALWAYS_NOTIFY_EMAILS=info@nasimair.com,publicrelation@nasimair.com,hamidmohammadnian.res@gmail.com
DEFAULT_FROM_EMAIL=Nasimair2026@gmail.com
EMAIL_HOST_USER=Nasimair2026@gmail.com
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
```

با همین env و کد `stage`، گیرندهٔ **منطقی** چت: فقط `info@` و `publicrelation@`.

---

## ۴. منبع تاریخی `grifindorekamyar@gmail.com`

### ۴.۱ جست‌وجوی ریپو (انجام شده)

```bash
rg "grifindorekamyar@gmail.com"
```

نتیجه در `stage`: فقط `nasim/settings.py` (پیش‌فرض `BLOCKED_EMAILS`).

### ۴.۲ کامیت‌های مهم

| کامیت | موضوع |
|--------|--------|
| `8e892e00` | اضافه شدن `OWNER_NOTIFY_EMAIL = grifindorekamyar@gmail.com` |
| `c220820c` | `remove-all-kamyar-emails` → `OWNER_NOTIFY_EMAIL = Nasimair2026@gmail.com` |
| `63639944` | `nasim/email_backend.py` + `BLOCKED_EMAILS` + backend سفارشی |
| `21c89050` | بازنویسی ساختار ایمیل چت در `support/views.py` |
| `b4b5f37e` | کامنت `ChatWidget` در فرانت |

### ۴.۳ شاخه `origin/main` (اگر هنوز جایی deploy قدیمی است)

- `send_chat_notification_email` در `support/utils.py` **فعال**
- `merge_notification_emails(CHAT_NOTIFICATION_EMAILS)` → همیشه `ALWAYS_NOTIFY_EMAILS` اضافه می‌شود
- پیش‌فرض settings هنوز `grifindorekamyar` در `ALWAYS_NOTIFY` / mapping / chat fallback

```bash
git show origin/main:nasim/settings.py | rg "grifindore|CHAT|ALWAYS"
git show origin/main:support/utils.py | rg "send_chat_notification_email"
```

---

## ۵. Runflare — تنظیمات اسکرین‌شات کاربر (ثبت وضع)

### ۵.۱ Gunicorn

```bash
/bin/bash -c 'source /root/.bashrc && gunicorn $WORKER_CLASS -b 0.0.0.0:8000 -w 3 $APP_NAME:application'
```

- Workers: 3
- Bind: `0.0.0.0:8000`
- **اینجا** درخواست API چت و ساخت `recipient_list` اجرا می‌شود (مگر Celery eager/routing متفاوت).

### ۵.۲ Celery Worker

```bash
celery -A $APP_NAME worker --loglevel=info --concurrency=2
```

**مشکل احتمالی:** در کد، `notifications.send_email` به صف **`notify`** route می‌شود (`nasim/settings.py` → `CELERY_TASK_ROUTES`). Worker بدون `-Q notify,...` معمولاً فقط `default` را می‌خواند.

در ریپو پیشنهاد صحیح:

- `Procfile`: `worker-notify: QUEUE=notify CONCURRENCY=2 bash bin/celery-worker.sh`
- `bin/celery-worker.sh`: `--queues="${QUEUE}"`

### ۵.۳ Celery Beat

```bash
celery -A $APP_NAME beat --loglevel=info --scheduler=django_celery_beat.schedulers:DatabaseScheduler
```

**مشکل احتمالی:** `django-celery-beat` در `requirements.txt` / `INSTALLED_APPS` پروژه **نیست**. Beat برای ایمیل چت لازم نیست (چت event-driven است).

### ۵.۴ Redis / eager

- اگر `REDIS_URL` خالی باشد: `CELERY_TASK_ALWAYS_EAGER = True` → ایمیل در **همان پروسه Gunicorn** ارسال می‌شود.
- اگر Redis باشد و worker صف `notify` نداشته باشد: task ممکن است در صف بماند یا رفتار fallback بسته به نسخه کد.

چک env روی **هر سه سرویس**:

- `REDIS_URL`
- `CHAT_NOTIFICATION_EMAILS`, `BLOCKED_EMAILS`, `EMAIL_BACKEND` (غیرمستقیم از settings)
- `CELERY_TASK_ALWAYS_EAGER`

---

## ۶. چک‌های انجام‌شده روی production (ذخیره نتیجه)

| چک | نتیجه | تاریخ |
|-----|--------|--------|
| `https://nasimairlines.ir/` | 200 | ۱۴۰۴/۱۰/۰۹ |
| `https://www.nasimairlines.ir/` | 200 | همان |
| `https://nasimairlines.com` | DNS resolve نشد | همان |
| `/healthz` | 200 | همان |
| `main.2e136432.js` — چت در bundle | خیر | همان |
| `GET /api/support/chat/` | 200, خالی | همان |

---

## ۷. چک‌های باقی‌مانده (برای ادامه کار — انجام نشده / ناقص)

### ۷.۱ تأیید نسخه deploy روی Runflare

- [ ] SHA/commit یا تاریخ image با `origin/stage` (`b6de6c5c` یا جدیدتر) یکی است؟
- [ ] env روی **Gunicorn** و **Worker** یکسان است؟
- [ ] بعد از تغییر env، هر سرویس restart شده؟

### ۷.۲ تست end-to-end چت (عمدی)

> فقط در محیط staging یا با هماهنگی؛ چون ایمیل واقعی می‌فرستد.

1. [ ] یک بار POST پیام چت (curl یا Postman) به `POST /api/support/chat/` با بدنه‌ای که serializer می‌پذیرد.
2. [ ] در لاگ Gunicorn: `CHAT RECIPIENTS` را کپی کن — باید فقط info + PR باشد.
3. [ ] در لاگ: `EMAIL_BACKEND_CHECK` — `removed` باید شامل kamyar باشد اگر اشتباهاً در لیست بود.
4. [ ] در صندوق واقعی: هدر `To` / `Cc` را ببین (نه فقط BCC/فوروارد Gmail).

نمونه مسیر API (از `support/urls.py`):

```text
router.register(r'chat', ChatMessageViewSet, basename='chat')
```

مسیر معمول: `/api/support/chat/` (prefix دقیق را از `nasim/urls.py` تأیید کن).

### ۷.۳ Celery

- [ ] آیا task با `task_id` در لاگ `CHAT EMAIL QUEUED` دیده می‌شود؟
- [ ] Worker لاگ `EMAIL SENT` از `notifications/tasks.py` دارد؟
- [ ] اگر task گم شد: worker را با `-Q notify,default,sms,nira` یا جداگانه worker-notify بالا بیاور.

### ۷.۴ صف Redis (اگر دسترسی دارید)

- [ ] طول صف `notify` قبل/بعد از تست
- [ ] taskهای قدیمی stuck با recipient قدیمی

### ۷.۵ Gmail / فوروارد

- [ ] روی `Nasimair2026@gmail.com` و `info@nasimair.com` قانون فوروارد به kamyar نیست؟
- [ ] فیلتر «همهٔ ایمیل‌های دریافتی» → forward

### ۷.۶ سایر مسیرهای ایمیل (اگر ایمیل «شبیه چت» بود اما چت نبود)

| مسیر | فایل | آیا kamyar ممکن است؟ |
|------|------|---------------------|
| تیکت | `support/signals.py` + `merge_notification_emails` | فقط اگر `ALWAYS_NOTIFY` یا mapping قدیمی |
| شکایت/نظرسنجی | `support/views.py` — `notification_emails_from_settings` | فقط env |
| بازخورد غذا | `customer_service/views.py` — `merge_notification_emails` | `MEAL_FEEDBACK` + `ALWAYS_NOTIFY` + owner |
| کابین ایمنی | `merge_notification_emails` | جدا از چت |

### ۷.۷ شاخه `main` هنوز deploy است؟

- [ ] اگر جایی هنوز `main` است، همان deploy می‌تواند kamyar را از merge بگیرد حتی با env درست.

---

## ۸. دستورات مفید (کپی برای session بعد)

```bash
# جست‌وجو در کد
rg "grifindorekamyar|CHAT_NOTIFICATION|BLOCKED_EMAILS|merge_notification_emails" --glob "*.py"
rg "ChatWidget" frontend/src

# تاریخچه
git log -S "grifindorekamyar" --oneline --all
git log --oneline -15 -- nasim/settings.py support/views.py nasim/email_backend.py

# مقایسه main
git diff origin/main..origin/stage -- nasim/settings.py support/views.py support/utils.py support/signals.py frontend/src/App.tsx

# تست محلی ایمیل شکایت (management command موجود)
python manage.py test_complaint_email
```

```powershell
# پروب زنده (PowerShell)
Invoke-WebRequest -Uri "https://nasimairlines.ir/healthz" -UseBasicParsing
$js = Invoke-WebRequest -Uri "https://nasimairlines.ir/static/js/main.2e136432.js" -UseBasicParsing
$js.Content.Contains("chat_session_id")
Invoke-WebRequest -Uri "https://nasimairlines.ir/api/support/chat/" -UseBasicParsing
```

---

## ۹. اصلاحات کد (اعمال‌شده ۱۴۰۴/۱۰/۱۰)

هدف: حتی اگر لیست env / payload قدیمی Celery / `merge_notification_emails` هنوز `grifindorekamyar@gmail.com` داشته باشد، آن آدرس به SMTP نرسد.

1. **`nasim/email_recipients.py`:** `HARD_BLOCKED_EMAILS` ثابت (شامل kamyar). `blocked_emails()` = این مجموعه ∪ `settings.BLOCKED_EMAILS`. اعمال در `notification_emails_from_settings`، `merge_notification_emails`، `form_recipients`.
2. **`nasim/email_backend.py`:** فیلتر نهایی To/Cc/Bcc از `blocked_emails()` (دیگر وابسته به خالی بودن env نیست).
3. **`notifications/tasks.py`:** قبل از `send_mail` لیست را فیلتر می‌کند؛ اگر همه بلاک باشند retry نمی‌کند.
4. **`nasim/settings.py`:** پیش‌فرض env برای `BLOCKED_EMAILS` خالی شد (بلاک دائمی در کد است). fallback چت دیگر `ALWAYS_NOTIFY_EMAILS` نیست — فقط `info@` و `publicrelation@`.

باقی روی سرور (کد نیست):

- Worker Runflare باید صف `notify` را بخواند (`Procfile` → `worker-notify`).
- env روی Gunicorn و Worker یکسان و بعد از تغییر restart.
- اگر هنوز ایمیل به kamyar رسید: قانون فوروارد Gmail روی From/`info@` را چک کنید.

---

## ۱۰. مکان فایل‌های کلیدی

| فایل | نقش |
|------|-----|
| `frontend/src/App.tsx` | کامنت ChatWidget |
| `support/views.py` | `ChatMessageViewSet` + recipient_list |
| `support/signals.py` | تلگرام/واتساپ؛ ایمیل utils کامنت |
| `support/utils.py` | توابع اعلان؛ نسخه قدیمی ایمیل چت کامنت |
| `nasim/settings.py` | env ایمیل، Celery routes |
| `nasim/email_backend.py` | block نهایی |
| `nasim/email_recipients.py` | merge / owner CC |
| `notifications/tasks.py` | Celery send_email |
| `nasim/async_utils.py` | enqueue + fallback inline |
| `Procfile` | الگوی worker-notify |
| `gunicorn.conf.py` | اشاره به Runflare/Railway |

---

## ۱۱. یادداشت session agent

- مکالمه قبلی مرتبط در agent history: «Chat email notification bug».
- مکالمه env فرم‌ها: `COMPLAINT_NOTIFICATION_EMAILS` قدیمی با سه gmail kamyar (آذر ۱۴۰۴).

**آخرین به‌روزرسانی این سند:** ۱۴۰۴/۱۰/۱۰ — فیلتر اجباری `HARD_BLOCKED_EMAILS` در recipients + backend + Celery task.