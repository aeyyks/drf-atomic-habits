from rest_framework import serializers
from habits.models import Habit
from habits.validators import validate_habit


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("user",)

    def validate(self, attrs):
        # При PATCH-запросе подтягиваем текущие значения из instance, если они не переданы
        if self.instance:
            data = {
                "reward": attrs.get("reward", self.instance.reward),
                "related_habit": attrs.get("related_habit", self.instance.related_habit),
                "is_pleasant": attrs.get("is_pleasant", self.instance.is_pleasant),
                "duration": attrs.get("duration", self.instance.duration),
                "periodicity": attrs.get("periodicity", self.instance.periodicity),
            }
        else:
            data = attrs

        validate_habit(data)
        return attrs
