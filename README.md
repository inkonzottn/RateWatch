# RateWatch

Telegram-бот для відстеження курсів фіатних валют і криптовалют. Дозволяє швидко перевіряти поточний курс, налаштовувати базову валюту для розрахунків, а також отримувати сповіщення при різких коливаннях або за розкладом.

---

## Основні можливості

* **Швидка перевірка курсів:** миттєвий перегляд вартості будь-якої валюти чи криптоактиву в обраній основній валюті або разово в будь-якій іншій.
* **Сповіщення про зміни (Alerts):** автоматичні повідомлення, коли ціна обраного активу змінюється на заданий відсоток.
* **Курс за розкладом:** регулярна відправка актуального курсу в чат із вибраним інтервалом (кожні 6 годин, щодня або щотижня).
* **Керування підписками:** перегляд, редагування та вимкнення активних сповіщень і розкладів через інтерактивне меню.

---

## Команди бота

| Команда | Приклад | Опис |
| :--- | :--- | :--- |
| `/start` | `/start` | Відкрити головне інтерактивне меню |
| `/rate <актив>` | `/rate BTC` | Дізнатися курс активу у вашій основній валюті |
| `/rate <актив> <валюта>` | `/rate BTC EUR` | Дізнатися курс у конкретній валюті (разово) |
| `/setdefault <валюта>` | `/setdefault USD` | Змінити основну валюту для розрахунків і сповіщень |
| `/default` | `/default` | Переглянути поточну основну валюту |

---

## Структура проєкту

```text
ratewatch/
├── app/
│   ├── bot/          # Логіка Telegram-бота, хендлери, клавіатури та UI
│   ├── services/     # Бізнес-логіка (конвертація, розрахунки, планувальник)
│   ├── sources/      # Клієнти для отримання курсів із зовнішніх API
│   ├── utils/        # Допоміжні функції та утиліти
│   ├── db.py         # Підключення та робота з базою даних
│   ├── models.py     # Моделі даних
│   └── __main__.py   # Точка входу для запуску пакета
├── tests/            # Автотести (pytest)
├── .env              # Змінні оточення
└── requirements.txt  # Залежності проєкту
```

---

## Встановлення та запуск

### 1. Вимоги
* Python **3.14.0**
* Токен Telegram-бота від [@BotFather](https://t.me/BotFather)

### 2. Підготовка середовища

Клонуйте репозиторій та перейдіть у директорію проєкту:
```bash
git clone https://github.com/inkonzottn/RateWatch.git
cd ratewatch
```

Створіть та активуйте віртуальне середовище:

* **Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```
* **Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

Встановіть залежності:
```bash
pip install -r requirements.txt
```

### 3. Конфігурація

Створіть файл `.env` у корені проєкту та додайте необхідні змінні оточення:

```env
COINGECKO_API_KEY=
TELEGRAM_TOKEN=
```

### 4. Запуск

Запускайте бота з кореневої папки `ratewatch` як модуль Python, щоб коректно працювали імпорти пакета `app`:

```bash
python -m app
```

### Запуск тестів

```bash
pytest
```

<details>
<summary>📸 Переглянути скріншоти роботи бота</summary>

<p align="center">
  <strong>Вітальне повідомлення</strong><br>
  <img src="docs/images/welcome.png" alt="Вітальне повідомлення" width="340">
</p>

<p align="center">
  <strong>Команди</strong><br>
  <img src="docs/images/commands.png" alt="Команди" width="340">
</p>

<p align="center">
  <strong>Головне меню</strong><br>
  <img src="docs/images/main-menu.png" alt="Головне меню" width="340">
</p>

<p align="center">
  <strong>Перегляд курсу</strong><br>
  <img src="docs/images/show-rate.png" alt="Перегляд курсу" width="340">
</p>

<p align="center">
  <strong>Мої підписки</strong><br>
  <img src="docs/images/subscriptions.png" alt="Мої підписки" width="340">
</p>

<p align="center">
  <strong>Налаштування</strong><br>
  <img src="docs/images/settings.png" alt="Налаштування" width="340">
</p>

<p align="center">
  <strong>Сповіщення про зміну курсу %</strong><br>
  <img src="docs/images/alert.png" alt="Сповіщення про зміну курсу" width="340">
</p>

<p align="center">
  <strong>Сповіщення про зміну курсу</strong><br>
  <img src="docs/images/digest.png" alt="Сповіщення про зміну курсу" width="340">
</p>

</details>