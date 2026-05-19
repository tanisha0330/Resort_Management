from django.http import JsonResponse
from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Room, DailyRoomLog
from .serializers import DailyRoomLogSerializer
from datetime import datetime
import json
from django.shortcuts import get_object_or_404
from django.utils import timezone

def get_rooms(request):
    rooms = Room.objects.all().values('id', 'room_number', 'status', 'capacity')
    return JsonResponse(list(rooms), safe=False)


# 1. API: Ek specific date ka data fetch karne ke liye (GET Request)
@api_view(['GET'])
def get_rooms_by_date(request):
    date_str = request.GET.get('date') # Frontend e.g. '2026-05-16' bhejega
    
    if not date_str:
        return Response({"error": "Please provide a date"}, status=400)

    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return Response({"error": "Invalid date format"}, status=400)

    # Database se us date ke saare rooms nikalna
    logs = DailyRoomLog.objects.filter(date=query_date)
    
    # Agar past date hai aur data nahi hai (Aapka "No Data Available" logic)
    if not logs.exists() and query_date < datetime.today().date():
        return Response([])

    # Data ko JSON mein convert karke bhejna
    serializer = DailyRoomLogSerializer(logs, many=True)
    return Response(serializer.data)



# 2. API: Room ka status aur time update karne ke liye (POST Request)
@api_view(['POST'])
def update_room(request):
    data = request.data # DRF ka use kar rahi hain toh .data best hai
    room_number = data.get('room_number')
    new_status = data.get('status')
    new_guest = data.get('guest_name', "")

    room = get_object_or_404(Room, room_number=room_number)
    
    # 1. Room Status Update
    room.status = new_status
    if new_status in ['AVAILABLE', 'MAINTENANCE', 'CLEANING']:
        room.guest_name = "" 
    else:
        room.guest_name = new_guest
    room.save()

    # 2. DailyRoomLog Update (Har update ka record rakho)
    today = timezone.now().date()
    log, created = DailyRoomLog.objects.update_or_create(
        room=room, 
        date=today,
        defaults={
            'status': new_status,
            'guest_name': new_guest if new_status not in ['AVAILABLE', 'MAINTENANCE', 'CLEANING'] else "",
            'last_updated': timezone.now().strftime('%H:%M:%S')
        }
    )
    
    return Response({'message': 'Room and Log updated successfully!'}, status=200)
    if request.method == 'POST':
        data = json.loads(request.body)
        room_number = data.get('room_number')
        new_status = data.get('status')
        new_guest = data.get('guest_name')

        try:
            room = Room.objects.get(room_number=room_number)
            room.status = new_status
            # Agar maintenance/cleaning hai, toh guest_name apne aap None ho jayega model ke save() method se
            if new_status not in ['AVAILABLE', 'MAINTENANCE', 'CLEANING']:
                room.guest_name = new_guest
            
            room.save()
            return JsonResponse({'message': 'Room updated successfully!'}, status=200)
        except Room.DoesNotExist:
            return JsonResponse({'error': 'Room not found'}, status=404)