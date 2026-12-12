from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment


class Command(BaseCommand):
    help = "Insère des données de démonstration (médecins, patients, rendez-vous)."

    def handle(self, *args, **options):
        cardio, _ = Specialty.objects.get_or_create(name='Cardiologie')
        derma, _ = Specialty.objects.get_or_create(name='Dermatologie')
        pedia, _ = Specialty.objects.get_or_create(name='Pédiatrie')

        doctor = Doctor.objects.filter(username='dr.ben.salah').first()
        if not doctor:
            doctor = Doctor(username='dr.ben.salah', first_name='Karim', last_name='Ben Salah',
                            email='karim@cabinet.tn', license_number='123456')
            doctor.set_password('Demo1234!')
            doctor.save()
        doctor.specialties.set([cardio, pedia])

        patient = Patient.objects.filter(username='ali.trabelsi').first()
        if not patient:
            patient = Patient(username='ali.trabelsi', first_name='Ali', last_name='Trabelsi',
                              email='ali@mail.tn', national_id='12345678', phone='20123456',
                              birth_date=date(1995, 5, 17))
            patient.set_password('Demo1234!')
            patient.save()

        when = (timezone.now() + timedelta(days=2)).replace(minute=0, second=0, microsecond=0)
        Appointment.objects.get_or_create(
            doctor=doctor, appointment_date=when,
            defaults={'patient': patient, 'reason': 'Contrôle cardiaque annuel'},
        )
        self.stdout.write(self.style.SUCCESS(
            'Données de démonstration créées (mot de passe : Demo1234!).'))
