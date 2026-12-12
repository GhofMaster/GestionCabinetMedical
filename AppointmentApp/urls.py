from django.urls import path

from . import views

app_name = 'appointment'

urlpatterns = [
    path('', views.home, name='home'),
    path('list/', views.AppointmentListView.as_view(), name='appointments_list'),
    path('details/<int:pk>/', views.AppointmentDetailView.as_view(), name='appointment_details'),
    path('create/', views.AppointmentCreateView.as_view(), name='appointment_create'),
    path('update/<int:pk>/', views.AppointmentUpdateView.as_view(), name='appointment_update'),
    path('delete/<int:pk>/', views.AppointmentDeleteView.as_view(), name='appointment_delete'),
]
