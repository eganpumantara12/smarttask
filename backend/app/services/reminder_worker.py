import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.models import Task, User
from app.services.email_service import send_task_reminder_email

log = logging.getLogger("app.services.reminder_worker")
scheduler = BackgroundScheduler()


def _normalize_to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        # Jika deadline di DB disimpan tanpa timezone dalam WITA (UTC+8), ubah ke UTC:
        # Jika ternyata sudah UTC, hapus "- timedelta(hours=8)" di bawah ini.
        wita = timezone(timedelta(hours=8))
        return dt.replace(tzinfo=wita).astimezone(timezone.utc)
    return dt.astimezone(timezone.utc)


def check_and_send_email_reminders() -> None:
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        pending_tasks = (
            db.query(Task)
            .filter(Task.is_completed.is_(False), Task.email_reminded.is_(False))
            .all()
        )

        if not pending_tasks:
            return

        for task in pending_tasks:
            if not getattr(task, "deadline", None):
                continue

            deadline_utc = _normalize_to_utc(task.deadline)
            user = db.query(User).filter(User.id == task.user_id).first()
            if not user:
                log.warning("Reminder dilewati: user tidak ditemukan untuk task id=%s", getattr(task, "id", None))
                continue

            if not getattr(user, "is_verified", False):
                log.info("Reminder dilewati: user %s belum terverifikasi", user.email)
                continue

            lead_hours = getattr(user, "reminder_hours_before", None) or 3
            time_left = deadline_utc - now

            if timedelta(minutes=0) < time_left <= timedelta(hours=lead_hours):
                course_obj = getattr(task, "course", None)
                course_name = getattr(course_obj, "name", "-") if course_obj else "-"
                deadline_wita = deadline_utc.astimezone(timezone(timedelta(hours=8))).strftime(
                    "%d %b %Y, %H:%M WITA"
                )
                hours_left = max(1, int(time_left.total_seconds() // 3600))

                sent = send_task_reminder_email(
                    to_email=user.email,
                    task_title=task.title,
                    course_name=course_name,
                    deadline_str=deadline_wita,
                    hours_left=hours_left,
                    user_name=getattr(user, "full_name", None) or getattr(user, "name", None),
                )
                if sent:
                    task.email_reminded = True
                    db.commit()
                    log.info("Reminder terkirim ke %s untuk tugas '%s'", user.email, task.title)
                else:
                    log.error("Gagal mengirim reminder ke %s untuk tugas '%s'", user.email, task.title)
    except Exception as exc:
        log.exception("Error saat menjalankan check_and_send_email_reminders: %s", exc)
    finally:
        db.close()


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.add_job(
            check_and_send_email_reminders,
            trigger="interval",
            minutes=1,
            id="smarttask_email_reminder",
            replace_existing=True,
        )
        scheduler.start()
        log.info("Scheduler reminder email SmartTask dimulai (interval 1 menit).")
