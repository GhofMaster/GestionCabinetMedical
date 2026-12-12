from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AppointmentTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(username='d1', license_number='123456')
        self.patient = Patient.objects.create(
            username='p1', national_id='12345678', phone='20123456',
            birth_date=date(1990, 1, 1))
        self.future = timezone.now() + timedelta(days=1)

    def make(self, **kw):
        data = dict(doctor=self.doctor, patient=self.patient,
                    appointment_date=self.future, reason='Consultation')
        data.update(kw)
        return Appointment(**data)

    def test_defaults(self):
        a = self.make(); a.full_clean(); a.save()
        self.assertEqual(a.status, Appointment.Status.PENDING)
        self.assertEqual(a.duration_minutes, 30)
        self.assertIsNotNone(a.created_at)
        self.assertIsNotNone(a.updated_at)

    def test_past_date_rejected_on_creation(self):
        with self.assertRaises(ValidationError) as ctx:
            self.make(appointment_date=timezone.now() - timedelta(hours=1)).full_clean()
        self.assertIn('appointment_date', ctx.exception.message_dict)

    def test_past_appointment_remains_editable(self):
        a = self.make(); a.save()
        Appointment.objects.filter(pk=a.pk).update(
            appointment_date=timezone.now() - timedelta(days=3))
        a = Appointment.objects.get(pk=a.pk)
        a.status = Appointment.Status.CONFIRMED
        a.full_clean()  # ne doit pas lever d'erreur : la date n'a pas changé
        a.appointment_date = timezone.now() - timedelta(days=1)
        with self.assertRaises(ValidationError):  # date modifiée vers le passé
            a.full_clean()

    def test_doctor_cannot_have_two_appointments_at_same_time(self):
        self.make().save()
        with self.assertRaises(ValidationError):
            self.make().full_clean()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make().save()

    def test_prescription_must_be_pdf(self):
        a = self.make(prescription=SimpleUploadedFile('o.txt', b'x'))
        with self.assertRaises(ValidationError) as ctx:
            a.full_clean()
        self.assertIn('prescription', ctx.exception.message_dict)
        self.make(prescription=SimpleUploadedFile('o.pdf', b'%PDF')).full_clean()

    def test_ordering_by_date(self):
        later = self.make(appointment_date=self.future + timedelta(days=5)); later.save()
        sooner = self.make(); sooner.save()
        self.assertEqual(list(Appointment.objects.all()), [sooner, later])


class AdminTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_superuser('root', 'r@r.tn', 'pass12345!')
        self.client.login(username='root', password='pass12345!')
        self.doctor = Doctor.objects.create(username='d1', license_number='123456')
        self.patient = Patient.objects.create(
            username='p1', national_id='12345678', phone='20123456',
            birth_date=date(1990, 1, 1))

    def test_admin_pages_load(self):
        for url in ('admin:AccountApp_doctor_changelist', 'admin:AccountApp_doctor_add',
                    'admin:AccountApp_patient_changelist', 'admin:AccountApp_patient_add',
                    'admin:AccountApp_specialty_changelist',
                    'admin:AppointmentApp_appointment_changelist',
                    'admin:AppointmentApp_appointment_add'):
            self.assertEqual(self.client.get(reverse(url)).status_code, 200, url)

    def test_business_ids_readonly_after_creation(self):
        r = self.client.get(reverse('admin:AccountApp_doctor_change', args=[self.doctor.pk]))
        self.assertNotContains(r, 'name="license_number"')
        r = self.client.get(reverse('admin:AccountApp_patient_change', args=[self.patient.pk]))
        self.assertNotContains(r, 'name="national_id"')

    def test_create_doctor_through_admin(self):
        r = self.client.post(reverse('admin:AccountApp_doctor_add'), {
            'username': 'newdoc', 'password1': 'Str0ngPass!9', 'password2': 'Str0ngPass!9',
            'first_name': 'A', 'last_name': 'B', 'email': 'a@b.tn', 'license_number': '654321'})
        self.assertEqual(r.status_code, 302, getattr(r, 'context', None) and r.context['adminform'].form.errors)
        self.assertTrue(Doctor.objects.filter(license_number='654321').exists())
