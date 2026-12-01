import logging
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..logging_conf import log_event
from ..models import Task, User
from ..schemas import SettingsIn, SettingsOut
from ..services.email_service import send_task_reminder_email

router = APIRouter(prefix="/api/me", tags=["me"])
log = logging.getLogger("smarttask.me")


@router.get("/settings", response_model=SettingsOut)
def get_settings(user: User = Depends(get_current_user)):
    return user


@router.put("/settings", response_model=SettingsOut)
def put_settings(data: SettingsIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    for k, v in data.model_dump().items():
        setattr(user, k, v)
    db.commit()
    log_event(log, "settings_update", user_id=user.id, result="ok")
    return user


@router.post("/test-reminder")
def post_test_reminder(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not user.email:
        raise HTTPException(status_code=400, detail="Email akun belum tersedia.")

    wita = timezone(timedelta(hours=8))
    task = (
        db.query(Task)
        .filter(Task.user_id == user.id, Task.is_completed.is_(False))
        .order_by(Task.deadline.asc())
        .first()
    )

    if task and getattr(task, "deadline", None):
        deadline_dt = task.deadline
        if deadline_dt.tzinfo is None:
            deadline_dt = deadline_dt.replace(tzinfo=timezone.utc)
        deadline_wita_dt = deadline_dt.astimezone(wita)
        deadline_str = deadline_wita_dt.strftime("%d %b %Y, %H:%M WITA")
        course_obj = getattr(task, "course", None)
        course_name = getattr(course_obj, "name", None) or "Umum"
        task_title = task.title
        diff_hours = max(1, int((deadline_wita_dt - datetime.now(wita)).total_seconds() // 3600))
    else:
        sample_dt = datetime.now(wita) + timedelta(hours=1)
        deadline_str = sample_dt.strftime("%d %b %Y, %H:%M WITA")
        course_name = "Umum"
        task_title = "Tes Pengingat Tugas SmartTask"
        diff_hours = 1

    sent = send_task_reminder_email(
        to_email=user.email,
        task_title=task_title,
        course_name=course_name,
        deadline_str=deadline_str,
        hours_left=diff_hours,
        user_name=getattr(user, "full_name", None) or getattr(user, "name", None),
    )

    if not sent:
        log_event(log, "test_reminder", user_id=user.id, result="fail")
        raise HTTPException(
            status_code=502,
            detail="Notifikasi web tampil, tetapi pengiriman email gagal. Cek konfigurasi Resend.",
        )

    log_event(log, "test_reminder", user_id=user.id, result="ok")
    return {
        "ok": True,
        "message": f"Notifikasi web tampil & email tes terkirim ke {user.email}.",
    }
