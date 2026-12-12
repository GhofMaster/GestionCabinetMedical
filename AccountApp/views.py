from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import (DoctorForm, DoctorUpdateForm, PatientForm, PatientUpdateForm,
                    SpecialtyForm)
from .models import Doctor, Patient, Specialty


class ProtectedDeleteMixin:
    """Affiche un message au lieu d'une erreur 500 quand l'objet est encore
    référencé par un rendez-vous (on_delete=PROTECT)."""
    protected_message = "Suppression impossible : cet élément est lié à des rendez-vous."

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.protected_message)
            return HttpResponseRedirect(self.request.path)
        messages.success(self.request, f'« {self.object} » a été supprimé.')
        return response


# =====================================================================
# Médecins (Doctor)
# =====================================================================

# READ (liste) — version fonction
def doctors_list(request):
    doctors = Doctor.objects.prefetch_related('specialties')
    return render(request, 'doctor/doctors_list.html', {'doctors': doctors})


# READ (liste) — version classe
class DoctorListView(ListView):
    model = Doctor
    template_name = 'doctor/doctors_list.html'
    context_object_name = 'doctors'

    def get_queryset(self):
        return Doctor.objects.prefetch_related('specialties')


# READ (détail) — version fonction
def doctors_details(request, id):
    doctor = get_object_or_404(Doctor, id=id)
    return render(request, 'doctor/doctors_details.html', {'doctor': doctor})


# READ (détail) — version classe
class DoctorDetailsView(DetailView):
    model = Doctor
    template_name = 'doctor/doctors_details.html'
    context_object_name = 'doctor'


# CREATE
class DoctorCreateView(SuccessMessageMixin, CreateView):
    model = Doctor
    template_name = 'doctor/doctor_form.html'
    form_class = DoctorForm
    success_url = reverse_lazy('account:doctors_list')
    success_message = 'Le médecin « %(first_name)s %(last_name)s » a été ajouté.'


# UPDATE
class DoctorUpdateView(SuccessMessageMixin, UpdateView):
    model = Doctor
    template_name = 'doctor/doctor_form.html'
    form_class = DoctorUpdateForm
    success_url = reverse_lazy('account:doctors_list')
    success_message = 'Le médecin « %(first_name)s %(last_name)s » a été modifié.'


# DELETE
class DoctorDeleteView(ProtectedDeleteMixin, DeleteView):
    model = Doctor
    template_name = 'doctor/doctor_confirm_delete.html'
    success_url = reverse_lazy('account:doctors_list')
    protected_message = 'Suppression impossible : ce médecin a des rendez-vous.'


# =====================================================================
# Patients (Patient)
# =====================================================================

# READ (liste) — version fonction
def patients_list(request):
    patients = Patient.objects.all()
    return render(request, 'patient/patients_list.html', {'patients': patients})


class PatientListView(ListView):
    model = Patient
    template_name = 'patient/patients_list.html'
    context_object_name = 'patients'


class PatientDetailView(DetailView):
    model = Patient
    template_name = 'patient/patient_details.html'
    context_object_name = 'patient'


class PatientCreateView(SuccessMessageMixin, CreateView):
    model = Patient
    template_name = 'patient/patient_form.html'
    form_class = PatientForm
    success_url = reverse_lazy('account:patients_list')
    success_message = 'Le patient « %(first_name)s %(last_name)s » a été ajouté.'


class PatientUpdateView(SuccessMessageMixin, UpdateView):
    model = Patient
    template_name = 'patient/patient_form.html'
    form_class = PatientUpdateForm
    success_url = reverse_lazy('account:patients_list')
    success_message = 'Le patient « %(first_name)s %(last_name)s » a été modifié.'


class PatientDeleteView(ProtectedDeleteMixin, DeleteView):
    model = Patient
    template_name = 'patient/patient_confirm_delete.html'
    success_url = reverse_lazy('account:patients_list')
    protected_message = 'Suppression impossible : ce patient a des rendez-vous.'


# =====================================================================
# Spécialités (Specialty)
# =====================================================================

class SpecialtyListView(ListView):
    model = Specialty
    template_name = 'specialty/specialties_list.html'
    context_object_name = 'specialties'

    def get_queryset(self):
        return Specialty.objects.prefetch_related('doctors')


class SpecialtyDetailView(DetailView):
    model = Specialty
    template_name = 'specialty/specialty_details.html'
    context_object_name = 'specialty'


class SpecialtyCreateView(SuccessMessageMixin, CreateView):
    model = Specialty
    template_name = 'specialty/specialty_form.html'
    form_class = SpecialtyForm
    success_url = reverse_lazy('account:specialties_list')
    success_message = 'La spécialité « %(name)s » a été ajoutée.'


class SpecialtyUpdateView(SuccessMessageMixin, UpdateView):
    model = Specialty
    template_name = 'specialty/specialty_form.html'
    form_class = SpecialtyForm
    success_url = reverse_lazy('account:specialties_list')
    success_message = 'La spécialité « %(name)s » a été modifiée.'


class SpecialtyDeleteView(ProtectedDeleteMixin, DeleteView):
    model = Specialty
    template_name = 'specialty/specialty_confirm_delete.html'
    success_url = reverse_lazy('account:specialties_list')
