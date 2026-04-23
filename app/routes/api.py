"""
API роуты для клиентского мобильного приложения
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from typing import Optional

router = APIRouter()

# Pydantic схемы для валидации
class ClientRegisterRequest(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None

class FcmTokenRequest(BaseModel):
    phone: str
    fcm_token: str

@router.post("/client/register")
async def register_client(
    request: ClientRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Регистрация нового клиента из мобильного приложения
    
    Args:
        name: Имя клиента
        phone: Номер телефона
        email: Email (опционально)
    
    Returns:
        Данные созданного/найденного клиента
    """
    # Проверяем, существует ли клиент с таким телефоном
    existing_client = crud.get_client_by_phone(db, request.phone)
    if existing_client:
        return {
            "success": True,
            "message": "Клиент уже существует",
            "client": {
                "id": existing_client.id,
                "name": existing_client.name,
                "phone": existing_client.phone,
                "email": existing_client.email
            }
        }
    
    # Создаем нового клиента
    client_data = {
        "name": request.name,
        "phone": request.phone,
        "email": request.email
    }
    
    client = crud.create_client(db, client_data)
    
    return {
        "success": True,
        "message": "Клиент успешно зарегистрирован",
        "client": {
            "id": client.id,
            "name": client.name,
            "phone": client.phone,
            "email": client.email
        }
    }

@router.post("/client/fcm-token")
async def update_fcm_token(
    request: FcmTokenRequest,
    db: Session = Depends(get_db)
):
    """
    Обновление FCM token для push-уведомлений
    
    Args:
        phone: Номер телефона клиента
        fcm_token: FCM token устройства
    
    Returns:
        Статус операции
    """
    client = crud.update_client_fcm_token(db, request.phone, request.fcm_token)
    
    if not client:
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )
    
    return {
        "success": True,
        "message": "FCM token обновлен"
    }
