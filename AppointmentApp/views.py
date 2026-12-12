from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Doctor, Patient, Specialty

from .forms import AppointmentForm
from .models import Appointment


def home(request):
    """Tableau de bord : nombre d'éléments par modèle + prochains rendez-vous."""
    context = {
        'nb_doctors': Doctor.objects.count(),
        'nb_patients': Patient.objects.count(),
        'nb_specialties': Specialty.objects.count(),
        'nb_appointments': Appointment.objects.count(),
        'next_appointments': Appointment.objects.select_related('doctor', 'patient')
                                                .filter(appointment_date__gte=timezone.now())[:5],
    }
    return render(request, 'home.html', context)


# READ (liste)
class AppointmentListView(ListView):
    model = Appointment
    template_name = 'appointment/appointments_list.html'
    context_object_name = 'appointments'

    def get_queryset(self):
        qs = Appointment.objects.select_related('doctor', 'patient')
        status = self.request.GET.get('status')
        if status in Appointment.Status.values:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = Appointment.Status.choices
        context['current_status'] = self.request.GET.get('status', '')
        return context


# READ (détail)
class AppointmentDetailView(DetailView):
    model = Appointment
    template_name = 'appointment/appointment_details.html'
    context_object_name = 'appointment'


# CREATE
class AppointmentCreateView(SuccessMessageMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'appointment/appointment_form.html'
    success_url = reverse_lazy('appointment:appointments_list')
    success_message = 'Le rendez-vous a été ajouté.'


# UPDATE
class AppointmentUpdateView(SuccessMessageMixin, UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'appointment/appointment_form.html'
    success_url = reverse_lazy('appointment:appointments_list')
    success_message = 'Le rendez-vous a été modifié.'


# DELETE
class AppointmentDeleteView(DeleteView):
    model = Appointment
    template_name = 'appointment/appointment_confirm_delete.html'
    success_url = reverse_lazy('appointment:appointments_list')

    def form_valid(self, form):
        messages.success(self.request, 'Le rendez-vous a été supprimé.')
        return super().form_valid(form)
