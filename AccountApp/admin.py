from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import Doctor, Patient, Specialty, User


admin.site.register(User, UserAdmin)


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


class DoctorCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Doctor
        fields = ('username', 'first_name', 'last_name', 'email', 'license_number')


class PatientCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Patient
        fields = ('username', 'first_name', 'last_name', 'email',
                  'national_id', 'phone', 'birth_date')


@admin.register(Doctor)
class DoctorAdmin(UserAdmin):
    add_form = DoctorCreationForm
    list_display = ('username', 'last_name', 'first_name', 'license_number', 'list_specialties')
    list_filter = ('specialties', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'license_number')
    filter_horizontal = ('specialties', 'groups', 'user_permissions')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations professionnelles', {'fields': ('license_number', 'specialties')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'first_name', 'last_name',
                       'email', 'license_number'),
        }),
    )

    @admin.display(description='Spécialités')
    def list_specialties(self, obj):
        return ', '.join(s.name for s in obj.specialties.all())

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:  # identifiant métier non modifiable après la création
            readonly.append('license_number')
        return readonly


@admin.register(Patient)
class PatientAdmin(UserAdmin):
    add_form = PatientCreationForm
    list_display = ('username', 'last_name', 'first_name', 'national_id', 'phone', 'birth_date')
    search_fields = ('username', 'first_name', 'last_name', 'national_id', 'phone')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations patient', {'fields': ('national_id', 'phone', 'birth_date')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'first_name', 'last_name',
                       'email', 'national_id', 'phone', 'birth_date'),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj:
            readonly.append('national_id')
        return readonly
