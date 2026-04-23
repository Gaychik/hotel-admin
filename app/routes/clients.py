"""
Роуты админки для управления клиентами и push-рассылками
"""
from fastapi import APIRouter, Request, Depends, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app.utils import require_auth_redirect
from app.services.push_service import push_service
from datetime import date
import json

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/")
async def clients_list_page(
    request: Request,
    db: Session = Depends(get_db),
    search: str = None
):
    """Страница списка клиентов"""
    auth_result = require_auth_redirect(request)
    if isinstance(auth_result, RedirectResponse):
        return auth_result
    
    clients = crud.get_clients(db, search=search)
    
    return templates.TemplateResponse("clients/list.html", {
        "request": request,
        "clients": clients,
        "search": search,
        "current_user": request.session.get("user_id")
    })

@router.get("/create")
async def create_client_page(request: Request, db: Session = Depends(get_db)):
    """Страница создания клиента"""
    auth_result = require_auth_redirect(request)
    if isinstance(auth_result, RedirectResponse):
        return auth_result
    
    return templates.TemplateResponse("clients/create.html", {
        "request": request,
        "current_user": request.session.get("user_id")
    })

@router.post("/create")
async def create_client(
    request: Request,
    db: Session = Depends(get_db),
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    date_of_birth: str = Form("")
):
    """Создание клиента"""
    # Проверяем, не существует ли клиент с таким телефоном
    existing = crud.get_client_by_phone(db, phone)
    if existing:
        return templates.TemplateResponse("clients/create.html", {
            "request": request,
            "error": "Клиент с таким номером телефона уже существует",
            "current_user": request.session.get("user_id")
        })
    
    client_data = {
        "name": name,
        "phone": phone,
        "email": email if email else None,
        "date_of_birth": date.fromisoformat(date_of_birth) if date_of_birth else None
    }
    
    crud.create_client(db, client_data)
    return RedirectResponse(url="/admin/clients", status_code=302)

@router.get("/edit/{client_id}")
async def edit_client_page(request: Request, client_id: str, db: Session = Depends(get_db)):
    """Страница редактирования клиента"""
    auth_result = require_auth_redirect(request)
    if isinstance(auth_result, RedirectResponse):
        return auth_result
    
    client = crud.get_client_by_id(db, client_id)
    if not client:
        return RedirectResponse(url="/admin/clients", status_code=302)
    
    # Получаем бронирования клиента
    bookings = crud.get_client_bookings(db, client_id)
    
    return templates.TemplateResponse("clients/edit.html", {
        "request": request,
        "client": client,
        "bookings": bookings,
        "current_user": request.session.get("user_id")
    })

@router.post("/edit/{client_id}")
async def update_client(
    request: Request,
    client_id: str,
    db: Session = Depends(get_db),
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    date_of_birth: str = Form("")
):
    """Обновление клиента"""
    # Проверяем, не занят ли телефон другим клиентом
    existing = crud.get_client_by_phone(db, phone)
    if existing and existing.id != client_id:
        return templates.TemplateResponse("clients/edit.html", {
            "request": request,
            "client": crud.get_client_by_id(db, client_id),
            "error": "Клиент с таким номером телефона уже существует",
            "current_user": request.session.get("user_id")
        })
    
    client_data = {
        "name": name,
        "phone": phone,
        "email": email if email else None,
        "date_of_birth": date.fromisoformat(date_of_birth) if date_of_birth else None
    }
    
    crud.update_client(db, client_id, client_data)
    return RedirectResponse(url="/admin/clients", status_code=302)

@router.post("/delete/{client_id}")
async def delete_client(request: Request, client_id: str, db: Session = Depends(get_db)):
    """Удаление клиента"""
    crud.delete_client(db, client_id)
    return RedirectResponse(url="/admin/clients", status_code=302)

@router.get("/push")
async def push_page(request: Request, db: Session = Depends(get_db)):
    """Страница push-рассылки"""
    auth_result = require_auth_redirect(request)
    if isinstance(auth_result, RedirectResponse):
        return auth_result
    
    clients = crud.get_clients(db)
    
    return templates.TemplateResponse("clients/push.html", {
        "request": request,
        "clients": clients,
        "current_user": request.session.get("user_id")
    })

@router.post("/push/send")
async def send_push_notification(
    request: Request,
    db: Session = Depends(get_db),
    recipient_type: str = Form(...),  # 'all' или 'single'
    client_phone: str = Form(""),
    title: str = Form(...),
    body: str = Form(...),
    data_json: str = Form("")
):
    """Отправка push-уведомления"""
    # Парсим дополнительные данные
    data = None
    if data_json:
        try:
            data = json.loads(data_json)
        except:
            data = None
    
    result = None
    
    if recipient_type == "all":
        # Отправляем всем
        result = push_service.send_to_all_clients(db, title, body, data)
        message = f"Рассылка отправлена: {result['success']} успешно, {result['failed']} ошибок"
    elif recipient_type == "single" and client_phone:
        # Отправляем конкретному клиенту
        success = push_service.send_to_client_by_phone(db, client_phone, title, body, data)
        result = {"success": 1 if success else 0, "failed": 0 if success else 1}
        message = "Уведомление отправлено" if success else "Ошибка отправки (нет FCM token)"
    
    return templates.TemplateResponse("clients/push.html", {
        "request": request,
        "clients": crud.get_clients(db),
        "message": message,
        "result": result,
        "current_user": request.session.get("user_id")
    })
