
from django.contrib import admin
from django.utils import timezone

from .models import Appointment


# Filtre personnalisé : rendez-vous selon leur période
class AppointmentPeriodFilter(admin.SimpleListFilter):
    title = 'Période du rendez-vous'
    parameter_name = 'period'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('upcoming', 'À venir'),
            ('past', 'Passés'),
        )

    def queryset(self, request, queryset):
        now = timezone.now()

        if self.value() == 'today':
            return queryset.filter(
                appointment_date__date=timezone.localdate()
            )

        if self.value() == 'upcoming':
            return queryset.filter(
                appointment_date__gt=now
            )

        if self.value() == 'past':
            return queryset.filter(
                appointment_date__lt=now
            )

        return queryset


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    # Colonnes affichées dans la liste
    list_display = (
        'id',
        'patient',
        'doctor',
        'appointment_date',
        'status',
        'duration_minutes',
        'has_prescription',
    )

    # Filtres standards et personnalisés
    list_filter = (
        'status',
        'doctor',
        AppointmentPeriodFilter,
    )

    # Recherche
    search_fields = (
        'patient__username',
        'patient__first_name',
        'patient__last_name',
        'doctor__username',
        'doctor__first_name',
        'doctor__last_name',
        'reason',
    )

    # Organisation et tri
    ordering = ('appointment_date',)
    date_hierarchy = 'appointment_date'

    # Nombre de rendez-vous par page
    list_per_page = 20

    # Champs modifiables directement dans la liste
    list_editable = ('status',)

    # Champs en lecture seule
    readonly_fields = (
        'created_at',
        'updated_at',
    )

    # Organisation du formulaire
    fieldsets = (
        ('Informations du rendez-vous', {
            'fields': (
                'patient',
                'doctor',
                'appointment_date',
                'duration_minutes',
                'status',
            ),
        }),
        ('Détails du rendez-vous', {
            'fields': (
                'reason',
                'prescription',
            ),
        }),
        ('Informations système', {
            'classes': ('collapse',),
            'fields': (
                'created_at',
                'updated_at',
            ),
        }),
    )

    @admin.display(description='Ordonnance', boolean=True)
    def has_prescription(self, obj):
        return bool(obj.prescription)
