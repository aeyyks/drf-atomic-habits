from datetime import datetime
from unittest.mock import patch
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from habits.models import Habit
from telegram_bot.tasks import send_habit_reminders
from users.models import User


class HabitTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123",
            tg_chat_id="123456789",
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="otherpassword123",
        )
        self.client.force_authenticate(user=self.user)

        self.habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time="08:00:00",
            action="Пить стакан воды",
            is_pleasant=False,
            periodicity=1,
            reward="Похвалить себя",
            duration=60,
            is_public=True,
        )

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Кухня",
            time="08:05:00",
            action="Съесть дольку шоколада",
            is_pleasant=True,
            periodicity=1,
            duration=30,
            is_public=False,
        )

    def test_habit_list(self):
        url = reverse("habits:habits-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_public_habit_list(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:public_habits")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.habit.id)

    def test_habit_create(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Парк",
            "time": "18:00:00",
            "action": "Бегать трусцой",
            "is_pleasant": False,
            "related_habit": self.pleasant_habit.id,
            "periodicity": 2,
            "duration": 120,
            "is_public": False,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_habit_update(self):
        url = reverse("habits:habits-detail", args=[self.habit.id])
        data = {"place": "Офис"}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["place"], "Офис")

    def test_habit_delete(self):
        url = reverse("habits:habits-detail", args=[self.habit.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 1)

    def test_owner_permissions(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habits-detail", args=[self.habit.id])
        response = self.client.patch(url, {"place": "Взлом"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- Тесты валидаторов ---

    def test_validate_reward_and_related_habit(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Зарядка",
            "related_habit": self.pleasant_habit.id,
            "reward": "Кофе",
            "duration": 60,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validate_duration_exceeded(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Зарядка",
            "duration": 150,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validate_related_habit_must_be_pleasant(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Зарядка",
            "related_habit": self.habit.id,  # Неприятная/полезная привычка
            "duration": 60,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validate_pleasant_habit_no_reward_or_related(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Диван",
            "time": "20:00:00",
            "action": "Смотреть сериал",
            "is_pleasant": True,
            "reward": "Чипсы",
            "duration": 60,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validate_periodicity(self):
        url = reverse("habits:habits-list")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Уборка",
            "periodicity": 8,
            "duration": 60,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # --- Тест Celery-задачи ---

    @patch("telegram_bot.tasks.send_telegram_message")
    @patch("telegram_bot.tasks.timezone.localtime")
    def test_send_habit_reminders(self, mock_localtime, mock_send_message):
        mock_localtime.return_value = datetime(2026, 12, 11, 8, 0)
        send_habit_reminders()
        mock_send_message.assert_called_once()


class UserAuthTestCase(APITestCase):
    def test_user_registration_and_login(self):
        register_url = reverse("users:register")
        data = {
            "email": "newuser@example.com",
            "password": "strongpassword123",
            "tg_chat_id": "987654321",
        }
        response = self.client.post(register_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        login_url = reverse("users:login")
        login_response = self.client.post(
            login_url,
            {"email": "newuser@example.com", "password": "strongpassword123"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
