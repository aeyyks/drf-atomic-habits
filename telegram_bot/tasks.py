from celery import shared_task
from django.utils import timezone
from habits.models import Habit
from telegram_bot.services import send_telegram_message


@shared_task
def send_habit_reminders():
    now = timezone.localtime()
    habits = Habit.objects.filter(
        time__hour=now.hour,
        time__minute=now.minute,
        is_pleasant=False,
    ).select_related("user")

    for habit in habits:
        if habit.user.tg_chat_id:
            message = f"Напоминание! Я буду {habit.action} в {habit.time.strftime('%H:%M')} в {habit.place}."
            if habit.reward:
                message += f"\nВознаграждение: {habit.reward}"
            elif habit.related_habit:
                message += f"\nПриятная привычка после: {habit.related_habit.action}"

            send_telegram_message(habit.user.tg_chat_id, message)
