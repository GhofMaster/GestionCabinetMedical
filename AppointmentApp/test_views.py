from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AppointmentCrudTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(username='d1', license_number='123456')
        self.patient = Patient.objects.create(username='p1', national_id='12345678',
                                              phone='20123456', birth_date=date(1990, 1, 1))
        self.when = timezone.localtime(timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)

    def post_data(self, **kw):
        data = {'patient': self.patient.pk, 'doctor': self.doctor.pk,
                'appointment_date': self.when.strftime('%Y-%m-%dT%H:%M'),
                'duration_minutes': 30, 'status': 'PENDING', 'reason': 'Consultation'}
        data.update(kw)
        return data

    def test_home_page(self):
        self.assertEqual(self.client.get('/').status_code, 302)
        self.assertContains(self.client.get(reverse('appointment:home')), 'Gestion du cabinet médical')

    def test_full_crud(self):
        # CREATE
        r = self.client.post(reverse('appointment:appointment_create'), self.post_data())
        self.assertRedirects(r, reverse('appointment:appointments_list'))
        a = Appointment.objects.get()
        self.assertEqual(a.appointment_date, self.when)
        # READ
        self.assertContains(self.client.get(reverse('appointment:appointments_list')), 'Consultation')
        self.assertContains(self.client.get(reverse('appointment:appointment_details', args=[a.pk])), 'Consultation')
        # UPDATE
        self.client.post(reverse('appointment:appointment_update', args=[a.pk]),
                         self.post_data(status='CONFIRMED', reason='Contrôle'))
        a.refresh_from_db()
        self.assertEqual((a.status, a.reason), ('CONFIRMED', 'Contrôle'))
        # filtre par statut
        r = self.client.get(reverse('appointment:appointments_list') + '?status=CANCELLED')
        self.assertNotContains(r, 'Contrôle')
        # DELETE
        self.client.post(reverse('appointment:appointment_delete', args=[a.pk]))
        self.assertFalse(Appointment.objects.exists())

    def test_past_date_rejected(self):
        past = timezone.localtime(timezone.now() - timedelta(days=1))
        r = self.client.post(reverse('appointment:appointment_create'),
                             self.post_data(appointment_date=past.strftime('%Y-%m-%dT%H:%M')))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'postérieure à la date')
        self.assertFalse(Appointment.objects.exists())
