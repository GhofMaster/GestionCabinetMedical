from django.urls import path

from . import views

app_name = 'account'

urlpatterns = [
    # ---------------- Médecins
    path('list/', views.doctors_list, name='doctors_list'),
    path('listView/', views.DoctorListView.as_view(), name='doctors_list_view'),
    path('details/<int:id>/', views.doctors_details, name='doctor_details'),
    path('detailsView/<int:pk>/', views.DoctorDetailsView.as_view(), name='doctor_details_view'),
    path('create/', views.DoctorCreateView.as_view(), name='doctor_create'),
    path('update/<int:pk>/', views.DoctorUpdateView.as_view(), name='doctor_update'),
    path('delete/<int:pk>/', views.DoctorDeleteView.as_view(), name='doctor_delete'),

    # ---------------- Patients
    path('patients/', views.patients_list, name='patients_list'),
    path('patients/listView/', views.PatientListView.as_view(), name='patients_list_view'),
    path('patients/details/<int:pk>/', views.PatientDetailView.as_view(), name='patient_details'),
    path('patients/create/', views.PatientCreateView.as_view(), name='patient_create'),
    path('patients/update/<int:pk>/', views.PatientUpdateView.as_view(), name='patient_update'),
    path('patients/delete/<int:pk>/', views.PatientDeleteView.as_view(), name='patient_delete'),

    # ---------------- Spécialités
    path('specialties/', views.SpecialtyListView.as_view(), name='specialties_list'),
    path('specialties/details/<int:pk>/', views.SpecialtyDetailView.as_view(), name='specialty_details'),
    path('specialties/create/', views.SpecialtyCreateView.as_view(), name='specialty_create'),
    path('specialties/update/<int:pk>/', views.SpecialtyUpdateView.as_view(), name='specialty_update'),
    path('specialties/delete/<int:pk>/', views.SpecialtyDeleteView.as_view(), name='specialty_delete'),
]
