from rest_framework import serializers
from .models import Room, DailyRoomLog

class DailyRoomLogSerializer(serializers.ModelSerializer):
    # Foreign key se room number nikalne ke liye
    room_number = serializers.CharField(source='room.room_number', read_only=True)

    class Meta:
        model = DailyRoomLog
        # React ko kya-kya bhejna hai, woh yahan define karenge
        fields = ['room_number', 'date', 'status', 'guest_name', 'details', 'last_updated']