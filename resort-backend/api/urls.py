from django.urls import path
from . import views

urlpatterns = [
    path('rooms/', views.get_rooms_by_date, name='get_rooms'),
    path('rooms/update/', views.update_room, name='update_room'),
   
  
]

