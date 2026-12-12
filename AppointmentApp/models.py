from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    """Rendez-vous entre un patient et un médecin (entité associative autonome)."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.PROTECT,
        related_name='appointments',
        verbose_name='Praticien',
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.PROTECT,
        related_name='appointments',
        verbose_name='Demandeur',
    )
    appointment_date = models.DateTimeField('Date et heure du rendez-vous')
    reason = models.TextField('Motif')
    prescription = models.FileField(
        'Ordonnance (PDF)',
        upload_to='prescriptions/',
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
    )
    status = models.CharField(
        'Statut',
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    duration_minutes = models.PositiveIntegerField('Durée (minutes)', default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Rendez-vous'
        verbose_name_plural = 'Rendez-vous'
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date',
                violation_error_message='Ce médecin a déjà un rendez-vous à cette date et heure.',
            ),
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mémorise la date chargée pour ne contrôler « futur » que si elle change.
        self._original_appointment_date = self.__dict__.get('appointment_date')

    def clean(self):
        super().clean()
        # Règle valable à la création ou si la date est modifiée : un rendez-vous
        # passé reste modifiable (ex. ajout de l'ordonnance).
        date = self.appointment_date
        if date and (self._state.adding or date != self._original_appointment_date):
            if date <= timezone.now():
                raise ValidationError({
                    'appointment_date': 'La date du rendez-vous doit être postérieure à la date et l\'heure actuelles.'
                })

    def __str__(self):
        return f'{self.patient} → {self.doctor} le {timezone.localtime(self.appointment_date):%d/%m/%Y %H:%M}'
