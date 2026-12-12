from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from .models import Doctor, Patient, Specialty, User


def make_patient(**kw):
    data = dict(username='p1', first_name='Ali', last_name='Trabelsi',
                national_id='12345678', phone='20123456', birth_date=date(1990, 1, 1))
    data.update(kw)
    return Patient(**data)


class UserModelTests(TestCase):
    def test_custom_user_model_is_used(self):
        self.assertIs(get_user_model(), User)

    def test_multi_table_inheritance(self):
        d = Doctor.objects.create(username='d1', license_number='ABC123')
        p = make_patient(); p.save()
        self.assertEqual(d.pk, d.user_ptr_id)
        self.assertEqual(p.pk, User.objects.get(username='p1').pk)


class DoctorTests(TestCase):
    def test_license_number_length(self):
        with self.assertRaises(ValidationError):
            Doctor(username='d', license_number='123').full_clean(exclude=['password'])

    def test_license_number_unique(self):
        Doctor.objects.create(username='d1', license_number='123456')
        with self.assertRaises(IntegrityError):
            Doctor.objects.create(username='d2', license_number='123456')

    def test_specialties_many_to_many(self):
        d = Doctor.objects.create(username='d1', license_number='123456')
        s = Specialty.objects.create(name='Cardiologie')
        d.specialties.add(s)
        self.assertIn(d, s.doctors.all())


class PatientTests(TestCase):
    def validate(self, **kw):
        make_patient(**kw).full_clean(exclude=['password'])

    def test_valid_patient(self):
        self.validate()

    def test_national_id_must_be_8_digits(self):
        for bad in ('1234567', '123456789', '1234567a'):
            with self.assertRaises(ValidationError, msg=bad):
                self.validate(national_id=bad)

    def test_phone_must_be_8_digits(self):
        with self.assertRaises(ValidationError):
            self.validate(phone='2012')

    def test_birth_date_must_be_past(self):
        with self.assertRaises(ValidationError):
            self.validate(birth_date=timezone.localdate())
        with self.assertRaises(ValidationError):
            self.validate(birth_date=timezone.localdate() + timedelta(days=1))
