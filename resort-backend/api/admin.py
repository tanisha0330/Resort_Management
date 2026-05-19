# admin.py
from django.contrib import admin
from .models import Room, DailyRoomLog, Guest, Booking, BookingStatus, RoomStatus

@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'created_at')
    search_fields = ('full_name', 'email', 'phone')
    ordering = ('-created_at',)

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    # ✅ guest_name hata diya, kyunki ab ye model mein nahi hai
    list_display = ('room_number', 'floor', 'status', 'is_active', 'updated_at')
    list_filter = ('status', 'floor', 'is_active')
    search_fields = ('room_number',)
    list_editable = ('status',)  # Admin se direct status change kar sakte ho
    ordering = ('room_number',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'guest', 'room', 'check_in', 'check_out', 'status', 'total_amount')
    list_filter = ('status', 'check_in', 'check_out')
    search_fields = ('guest__full_name', 'room__room_number')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-check_in',)

@admin.register(DailyRoomLog)
class DailyRoomLogAdmin(admin.ModelAdmin):
    # ✅ last_updated ko updated_at se replace kiya
    list_display = ('room', 'date', 'status', 'guest_name', 'logged_by', 'updated_at')
    list_filter = ('status', 'date')
    search_fields = ('room__room_number', 'guest_name')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-date', '-created_at')