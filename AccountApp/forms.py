from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Doctor, Patient, Specialty


# ---------------------------------------------------------------- Spécialité
class SpecialtyForm(forms.ModelForm):
    class Meta:
        model = Specialty
        fields = ('name',)


# ---------------------------------------------------------------- Médecin
class DoctorForm(UserCreationForm):
    """Création d'un médecin : identifiants + mot de passe + infos pro."""

    class Meta(UserCreationForm.Meta):
        model = Doctor
        fields = ('username', 'first_name', 'last_name', 'email',
                  'license_number', 'specialties')
        widgets = {'specialties': forms.CheckboxSelectMultiple}


class DoctorUpdateForm(forms.ModelForm):
    """Modification d'un médecin : le numéro d'inscription n'est plus modifiable."""

    class Meta:
        model = Doctor
        fields = ('username', 'first_name', 'last_name', 'email',
                  'license_number', 'specialties')
        widgets = {'specialties': forms.CheckboxSelectMultiple}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['license_number'].disabled = True


# ---------------------------------------------------------------- Patient
class PatientForm(UserCreationForm):
    """Création d'un patient : identifiants + mot de passe + infos patient."""

    class Meta(UserCreationForm.Meta):
        model = Patient
        fields = ('username', 'first_name', 'last_name', 'email',
                  'national_id', 'phone', 'birth_date')
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class PatientUpdateForm(forms.ModelForm):
    """Modification d'un patient : le CIN n'est plus modifiable."""

    class Meta:
        model = Patient
        fields = ('username', 'first_name', 'last_name', 'email',
                  'national_id', 'phone', 'birth_date')
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['national_id'].disabled = True
