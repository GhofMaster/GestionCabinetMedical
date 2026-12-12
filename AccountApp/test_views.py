from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty


class SpecialtyCrudTests(TestCase):
    def test_full_crud(self):
        # CREATE
        r = self.client.post(reverse('account:specialty_create'), {'name': 'Cardiologie'})
        self.assertRedirects(r, reverse('account:specialties_list'))
        s = Specialty.objects.get(name='Cardiologie')
        # READ
        self.assertContains(self.client.get(reverse('account:specialties_list')), 'Cardiologie')
        self.assertContains(self.client.get(reverse('account:specialty_details', args=[s.pk])), 'Cardiologie')
        # UPDATE
        self.client.post(reverse('account:specialty_update', args=[s.pk]), {'name': 'Neurologie'})
        s.refresh_from_db()
        self.assertEqual(s.name, 'Neurologie')
        # DELETE
        self.client.post(reverse('account:specialty_delete', args=[s.pk]))
        self.assertFalse(Specialty.objects.exists())


class DoctorCrudTests(TestCase):
    def setUp(self):
        self.spec = Specialty.objects.create(name='Pédiatrie')

    def test_full_crud(self):
        # CREATE
        r = self.client.post(reverse('account:doctor_create'), {
            'username': 'dr.test', 'first_name': 'Sami', 'last_name': 'Haddad',
            'email': 's@h.tn', 'license_number': '111222', 'specialties': [self.spec.pk],
            'password1': 'Str0ngPass!9', 'password2': 'Str0ngPass!9'})
        self.assertRedirects(r, reverse('account:doctors_list'))
        d = Doctor.objects.get(username='dr.test')
        self.assertTrue(d.check_password('Str0ngPass!9'))
        self.assertIn(self.spec, d.specialties.all())
        # READ
        self.assertContains(self.client.get(reverse('account:doctors_list')), '111222')
        self.assertContains(self.client.get(reverse('account:doctors_list_view')), '111222')
        self.assertContains(self.client.get(reverse('account:doctor_details', args=[d.pk])), 'Haddad')
        self.assertContains(self.client.get(reverse('account:doctor_details_view', args=[d.pk])), 'Haddad')
        # UPDATE (license_number est désactivé : la valeur postée est ignorée)
        r = self.client.post(reverse('account:doctor_update', args=[d.pk]), {
            'username': 'dr.test', 'first_name': 'Samir', 'last_name': 'Haddad',
            'email': 's@h.tn', 'license_number': '999999', 'specialties': []})
        self.assertRedirects(r, reverse('account:doctors_list'))
        d.refresh_from_db()
        self.assertEqual(d.first_name, 'Samir')
        self.assertEqual(d.license_number, '111222')
        self.assertFalse(d.specialties.exists())
        # DELETE
        self.client.post(reverse('account:doctor_delete', args=[d.pk]))
        self.assertFalse(Doctor.objects.exists())

    def test_details_404(self):
        self.assertEqual(self.client.get(reverse('account:doctor_details', args=[999])).status_code, 404)


class PatientCrudTests(TestCase):
    data = {'username': 'p.test', 'first_name': 'Ali', 'last_name': 'Trabelsi',
            'email': 'a@t.tn', 'national_id': '87654321', 'phone': '22111333',
            'birth_date': '1990-04-12'}

    def test_full_crud(self):
        # CREATE
        r = self.client.post(reverse('account:patient_create'),
                             {**self.data, 'password1': 'Str0ngPass!9', 'password2': 'Str0ngPass!9'})
        self.assertRedirects(r, reverse('account:patients_list'))
        p = Patient.objects.get(username='p.test')
        # READ
        self.assertContains(self.client.get(reverse('account:patients_list')), '87654321')
        self.assertContains(self.client.get(reverse('account:patient_details', args=[p.pk])), '22111333')
        # UPDATE
        self.client.post(reverse('account:patient_update', args=[p.pk]), {**self.data, 'phone': '55000111'})
        p.refresh_from_db()
        self.assertEqual(p.phone, '55000111')
        # DELETE
        self.client.post(reverse('account:patient_delete', args=[p.pk]))
        self.assertFalse(Patient.objects.exists())

    def test_invalid_data_shows_errors(self):
        r = self.client.post(reverse('account:patient_create'),
                             {**self.data, 'national_id': '12', 'password1': 'Str0ngPass!9',
                              'password2': 'Str0ngPass!9'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Le CIN doit contenir exactement 8 chiffres.')

    def test_delete_protected_by_appointment(self):
        p = Patient.objects.create(username='p', national_id='12345678', phone='20123456',
                                   birth_date=date(1990, 1, 1))
        d = Doctor.objects.create(username='d', license_number='123456')
        Appointment.objects.create(doctor=d, patient=p, reason='x',
                                   appointment_date=timezone.now() + timedelta(days=1))
        r = self.client.post(reverse('account:patient_delete', args=[p.pk]), follow=True)
        self.assertContains(r, 'Suppression impossible')
        self.assertTrue(Patient.objects.filter(pk=p.pk).exists())
