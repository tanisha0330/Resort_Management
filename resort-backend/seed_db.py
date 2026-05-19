# seed_db.py
from django.db import transaction
from api.models import Room, Guest, Booking, DailyRoomLog, RoomStatus, BookingStatus
from datetime import date, timedelta

print("[INFO] Starting seed...")

with transaction.atomic():
    # 🔹 Step 0: Purana data safe tareeke se delete karo (FK order matter karta hai)
    Booking.objects.all().delete()
    DailyRoomLog.objects.all().delete()
    Guest.objects.all().delete()
    Room.objects.all().delete()
    print("[OK] Cleared existing data.")

    # 🔹 Step 1: Rooms (20)
    rooms = []
    for i in range(1, 21):
        rooms.append(Room(
            room_number=f"{i:03d}",
            floor=(i-1)//5 + 1,
            capacity=2,
            status=RoomStatus.AVAILABLE
        ))
    Room.objects.bulk_create(rooms)
    print(f"[OK] {len(rooms)} rooms created.")

    # 🔹 Step 2: Guests (15)
    guests = []
    for i in range(1, 16):
        guests.append(Guest(
            full_name=f"Guest {i} Sharma",
            email=f"guest{i}@resort.test",
            phone=f"98765432{i:02d}"
        ))
    Guest.objects.bulk_create(guests)
    print(f"[OK] {len(guests)} guests created.")

    # 🔹 Step 3: Bookings (10)
    today = date.today()
    bookings = []
    for i, guest in enumerate(guests[:10]):
        room = rooms[i % len(rooms)]
        check_in = today + timedelta(days=i*4)
        check_out = check_in + timedelta(days=3)
        bookings.append(Booking(
            guest=guest,
            room=room,
            check_in=check_in,
            check_out=check_out,
            status=BookingStatus.CONFIRMED,
            total_amount=2500.00 * 3
        ))
    
    Booking.objects.bulk_create(bookings)
    print(f"[OK] {len(bookings)} bookings created.")

    # 🔹 Step 4: Room status update
    booked_room_ids = [b.room_id for b in bookings]
    Room.objects.filter(id__in=booked_room_ids).update(status=RoomStatus.BOOKED)

print("[DONE] Mock data successfully inserted. Runserver & check admin.")