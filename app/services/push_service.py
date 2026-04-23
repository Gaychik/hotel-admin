"""
Сервис для отправки push-уведомлений через Firebase Cloud Messaging
"""
import os
from typing import Optional, Dict, List
from dotenv import load_dotenv

load_dotenv()

class PushNotificationService:
    """Сервис отправки push-уведомлений"""
    
    def __init__(self):
        self.initialized = False
        self.app = None
        
        # Проверяем наличие Firebase credentials
        credentials_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
        if credentials_path and os.path.exists(credentials_path):
            try:
                import firebase_admin
                from firebase_admin import credentials, messaging
                
                # Инициализируем Firebase только один раз
                if not firebase_admin._apps:
                    cred = credentials.Certificate(credentials_path)
                    self.app = firebase_admin.initialize_app(cred)
                
                self.messaging = messaging
                self.initialized = True
                print("✓ Firebase Cloud Messaging инициализирован")
            except Exception as e:
                print(f"✗ Ошибка инициализации Firebase: {e}")
        else:
            print("⚠ Firebase credentials не найдены. Push-уведомления будут работать в demo режиме.")
    
    def send_to_client(self, fcm_token: str, title: str, body: str, data: Optional[Dict] = None) -> bool:
        """
        Отправить push-уведомление конкретному клиенту
        
        Args:
            fcm_token: FCM token устройства клиента
            title: Заголовок уведомления
            body: Текст уведомления
            data: Дополнительные данные (опционально)
        
        Returns:
            bool: True если успешно отправлено
        """
        if not self.initialized:
            print(f"[DEMO] Push уведомление для клиента:")
            print(f"  Заголовок: {title}")
            print(f"  Текст: {body}")
            print(f"  Token: {fcm_token[:20]}...")
            return True
        
        try:
            message = self.messaging.Message(
                notification=self.messaging.Notification(
                    title=title,
                    body=body
                ),
                token=fcm_token,
                data=data or {}
            )
            
            response = self.messaging.send(message)
            print(f"✓ Push уведомление отправлено: {response}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка отправки push уведомления: {e}")
            return False
    
    def send_to_all(self, tokens: List[str], title: str, body: str, data: Optional[Dict] = None) -> Dict:
        """
        Отправить push-уведомление всем клиентам
        
        Args:
            tokens: Список FCM tokens
            title: Заголовок уведомления
            body: Текст уведомления
            data: Дополнительные данные (опционально)
        
        Returns:
            Dict: Статистика отправки {success: int, failed: int}
        """
        if not self.initialized:
            print(f"[DEMO] Массовая рассылка push уведомлений:")
            print(f"  Заголовок: {title}")
            print(f"  Текст: {body}")
            print(f"  Получателей: {len(tokens)}")
            return {"success": len(tokens), "failed": 0}
        
        success_count = 0
        failed_count = 0
        
        for token in tokens:
            if self.send_to_client(token, title, body, data):
                success_count += 1
            else:
                failed_count += 1
        
        return {"success": success_count, "failed": failed_count}
    
    def send_to_client_by_phone(self, db_session, phone: str, title: str, body: str, data: Optional[Dict] = None) -> bool:
        """
        Отправить push-уведомление клиенту по номеру телефона
        
        Args:
            db_session: Сессия базы данных
            phone: Номер телефона клиента
            title: Заголовок уведомления
            body: Текст уведомления
            data: Дополнительные данные (опционально)
        
        Returns:
            bool: True если успешно отправлено
        """
        from app.crud import get_client_by_phone
        
        client = get_client_by_phone(db_session, phone)
        if not client or not client.fcm_token:
            print(f"✗ Клиент {phone} не найден или нет FCM token")
            return False
        
        return self.send_to_client(client.fcm_token, title, body, data)
    
    def send_to_all_clients(self, db_session, title: str, body: str, data: Optional[Dict] = None) -> Dict:
        """
        Отправить push-уведомление всем клиентам
        
        Args:
            db_session: Сессия базы данных
            title: Заголовок уведомления
            body: Текст уведомления
            data: Дополнительные данные (опционально)
        
        Returns:
            Dict: Статистика отправки
        """
        from app.crud import get_all_fcm_tokens
        
        tokens_result = get_all_fcm_tokens(db_session)
        tokens = [t[0] for t in tokens_result]  # Извлекаем tokens из кортежей
        
        if not tokens:
            print("⚠ Нет клиентов с FCM tokens")
            return {"success": 0, "failed": 0}
        
        return self.send_to_all(tokens, title, body, data)


# Singleton instance
push_service = PushNotificationService()
