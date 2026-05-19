# models.py
from django.db import models
from django.core.exceptions import ValidationError

# 🔹 Status Enums (Type-safe & IDE-friendly)
class RoomStatus(models.TextChoices):
    AVAILABLE = 'AVAILABLE', 'Available'
    BOOKED = 'BOOKED', 'Booked'
    CHECKED_IN = 'CHECKED_IN', 'Checked In'
    CHECKED_OUT = 'CHECKED_OUT', 'Checked Out'
    MAINTENANCE = 'MAINTENANCE', 'Maintenance'
    CLEANING = 'CLEANING', 'Cleaning'

class BookingStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    CHECKED_IN = 'CHECKED_IN', 'Checked In'
    CHECKED_OUT = 'CHECKED_OUT', 'Checked Out'
    CANCELLED = 'CANCELLED', 'Cancelled'


# 🔹 Guest Model
class Guest(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True)
    id_proof_number = models.CharField(max_length=50, blank=True, default="")
    address = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


# 🔹 Room Model
class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True, db_index=True)
    floor = models.PositiveIntegerField(default=1)
    capacity = models.PositiveIntegerField(default=2)
    status = models.CharField(
        max_length=20,
        choices=RoomStatus.choices,
        default=RoomStatus.AVAILABLE,
        db_index=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['room_number']

    def __str__(self):
        return f"Room {self.room_number} ({self.get_status_display()})"

    @property
    def current_guest_name(self):
        """Template-friendly: returns name of currently checked-in guest"""
        active_booking = self.bookings.filter(status=BookingStatus.CHECKED_IN).first()
        return active_booking.guest.full_name if active_booking else None


# 🔹 Booking Model
class Booking(models.Model):
    guest = models.ForeignKey(Guest, on_delete=models.PROTECT, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='bookings')
    check_in = models.DateField(db_index=True)
    check_out = models.DateField(db_index=True)
    status = models.CharField(
        max_length=20,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        # ✅ CheckConstraint hata diya taaki migration error solve ho
        # clean() method already strict validation kar raha hai

    def __str__(self):
        return f"#{self.id} | {self.guest.full_name} @ {self.room.room_number}"

    def clean(self):
        super().clean()
        if self.check_out <= self.check_in:
            raise ValidationError({"check_out": "Check-out date must be after check-in date."})

        # 🚫 Double-booking prevention
        overlapping = Booking.objects.filter(
            room=self.room,
            status__in=[BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN],
            check_in__lt=self.check_out,
            check_out__gt=self.check_in
        ).exclude(pk=self.pk)

        if overlapping.exists():
            raise ValidationError({"room": "Room is already booked for these dates."})

    def save(self, *args, **kwargs):
        self.full_clean()  # ✅ Validation ko force trigger karega
        super().save(*args, **kwargs)


        
# 🔹 Daily Room Log (Audit Trail)
class DailyRoomLog(models.Model):
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='daily_logs')
    date = models.DateField(db_index=True)
    status = models.CharField(max_length=20, choices=RoomStatus.choices)
    guest_name = models.CharField(max_length=100, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    logged_by = models.CharField(max_length=100, blank=True, default="System")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['room', 'date'],
                name='unique_room_date_log'
            )
        ]
        ordering = ['-date']

    def __str__(self):
        return f"{self.room.room_number} Log | {self.date}"