from rest_framework.serializers import ValidationError


def validate_habit(attrs):
    reward = attrs.get("reward")
    related_habit = attrs.get("related_habit")
    is_pleasant = attrs.get("is_pleasant", False)
    duration = attrs.get("duration")
    periodicity = attrs.get("periodicity", 1)

    # 1. Исключить одновременный выбор связанной привычки и вознаграждения
    if reward and related_habit:
        raise ValidationError(
            "Нельзя одновременно указывать связанную привычку и вознаграждение."
        )

    # 2. Время выполнения не больше 120 секунд
    if duration is not None and duration > 120:
        raise ValidationError("Время выполнения не может превышать 120 секунд.")

    # 3. В связанные привычки могут попадать только приятные привычки
    if related_habit and not related_habit.is_pleasant:
        raise ValidationError(
            "В связанные привычки можно добавлять только привычки с признаком приятной."
        )

    # 4. У приятной привычки не может быть вознаграждения или связанной привычки
    if is_pleasant and (reward or related_habit):
        raise ValidationError(
            "У приятной привычки не может быть вознаграждения или связанной привычки."
        )

    # 5. Нельзя выполнять привычку реже, чем 1 раз в 7 дней
    if periodicity is not None and (periodicity < 1 or periodicity > 7):
        raise ValidationError(
            "Периодичность должна быть от 1 до 7 дней (нельзя выполнять реже 1 раза в 7 дней)."
        )
