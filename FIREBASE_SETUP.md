# Настройка Firebase Cloud Messaging для Push-уведомлений

## Что такое FCM Token?

**FCM Token** - это уникальный идентификатор устройства, который Firebase Cloud Messaging использует для отправки push-уведомлений на конкретное мобильное устройство.

## Как это работает?

1. Клиентское приложение при запуске регистрируется в Firebase
2. Firebase возвращает уникальный token для этого устройства
3. Приложение отправляет этот token на сервер через API
4. Сервер сохраняет token в базе данных
5. При отправке push-уведомления сервер использует этот token через Firebase API

---

## Настройка Firebase (для серверной части)

### Шаг 1: Создание проекта в Firebase Console

1. Перейдите на https://console.firebase.google.com/
2. Нажмите "Добавить проект"
3. Введите название проекта (например, "Hotel California")
4. Следуйте инструкциям по созданию проекта

### Шаг 2: Получение credentials файла

1. В Firebase Console перейдите в **Настройки проекта** (шестеренка)
2. Перейдите на вкладку **Учетные записи служб**
3. Нажмите **Создать учетную запись службы**
4. Скачайте JSON файл с учетными данными
5. Сохраните файл как `firebase-credentials.json` в корневой папке проекта

### Шаг 3: Установка зависимостей

```bash
pip install firebase-admin==6.4.0
```

### Шаг 4: Проверка конфигурации

Файл `.env` уже содержит:
```
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
```

Убедитесь, что файл `firebase-credentials.json` находится в корневой папке проекта.

---

## Интеграция в клиентском мобильном приложении

### Для Android (Kotlin/Java)

1. Добавьте Firebase SDK в `build.gradle`:
```gradle
implementation 'com.google.firebase:firebase-messaging:23.3.1'
```

2. Создайте сервис для получения FCM token:
```kotlin
class MyFirebaseMessagingService : FirebaseMessagingService() {
    override fun onNewToken(token: String) {
        super.onNewToken(token)
        // Отправьте token на ваш сервер
        sendTokenToServer(token)
    }
    
    private fun sendTokenToServer(token: String) {
        // API вызов для сохранения token
        val url = "https://your-server.com/api/client/fcm-token"
        val requestBody = JSONObject().apply {
            put("phone", userPhone)
            put("fcm_token", token)
        }
        // Выполните POST запрос
    }
}
```

3. Регистрация клиента при входе:
```kotlin
val url = "https://your-server.com/api/client/register"
val requestBody = JSONObject().apply {
    put("name", userName)
    put("phone", userPhone)
    put("email", userEmail) // опционально
}
```

### Для iOS (Swift)

1. Добавьте Firebase через CocoaPods:
```ruby
pod 'Firebase/Messaging'
```

2. Получение FCM token:
```swift
import FirebaseMessaging

Messaging.messaging().token { token, error in
    if let token = token {
        // Отправьте token на ваш сервер
        self.sendTokenToServer(token)
    }
}
```

3. Отправка token на сервер:
```swift
func sendTokenToServer(token: String) {
    let url = URL(string: "https://your-server.com/api/client/fcm-token")!
    var request = URLRequest(url: url)
    request.httpMethod = "POST"
    let body: [String: Any] = [
        "phone": userPhone,
        "fcm_token": token
    ]
    request.httpBody = try? JSONSerialization.data(withJSONObject: body)
    // Выполните запрос
}
```

---

## API Endpoints для клиентского приложения

### 1. Регистрация клиента

**POST** `/api/client/register`

**Request Body:**
```json
{
  "name": "Иван Иванов",
  "phone": "+7 (999) 123-45-67",
  "email": "ivan@example.com"  // опционально
}
```

**Response:**
```json
{
  "success": true,
  "message": "Клиент успешно зарегистрирован",
  "client": {
    "id": "uuid",
    "name": "Иван Иванов",
    "phone": "+7 (999) 123-45-67",
    "email": "ivan@example.com"
  }
}
```

### 2. Обновление FCM token

**POST** `/api/client/fcm-token`

**Request Body:**
```json
{
  "phone": "+7 (999) 123-45-67",
  "fcm_token": "FCM_TOKEN_HERE"
}
```

**Response:**
```json
{
  "success": true,
  "message": "FCM token обновлен"
}
```

---

## Тестирование без Firebase (Demo режим)

Если файл `firebase-credentials.json` отсутствует, push-уведомления будут работать в **demo режиме** - сообщения будут выводиться в консоль сервера вместо отправки.

Это позволяет тестировать функционал без настройки Firebase.

---

## Использование Push-рассылки в админке

1. Войдите в админ-панель
2. Перейдите в раздел **Клиенты**
3. Нажмите **Push-рассылка**
4. Выберите получателей:
   - **Все клиенты** - отправить всем с активными FCM tokens
   - **Конкретный клиент** - выбрать из списка
5. Введите заголовок и текст уведомления
6. (Опционально) Добавьте дополнительные данные в JSON формате
7. Нажмите **Отправить рассылку**

---

## Дополнительные данные (JSON)

Вы можете передать дополнительные данные для обработки в клиентском приложении:

```json
{
  "type": "promotion",
  "promotion_id": "summer-2026",
  "url": "/promotions/summer"
}
```

Это позволит приложению открыть конкретный экран при нажатии на уведомление.
