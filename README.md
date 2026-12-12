# GestionCabinetMedical — Étude de cas Models (Django 5.2 / Python 3.12)

Gestion des rendez-vous d'un cabinet médical : modèles, migrations, base de données et back-office (admin).

## Lancer le projet

```bash
python3.12 -m venv env            # (déjà créé ici : dossier env/)
source env/bin/activate           # Windows : env\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations AccountApp AppointmentApp
python manage.py migrate
python manage.py seed_demo        # données de démonstration (facultatif)
python manage.py createsuperuser
python manage.py runserver        # http://127.0.0.1:8000/  (admin : /admin/)
python manage.py test             # 27 tests
```

## CRUD (front-office)

| Modèle | Liste | Détails | Ajouter | Modifier | Supprimer |
|---|---|---|---|---|---|
| Médecin (`Doctor`) | `/account/list/` | `/account/details/<id>/` | `/account/create/` | `/account/update/<id>/` | `/account/delete/<id>/` |
| Patient (`Patient`) | `/account/patients/` | `/account/patients/details/<id>/` | `/account/patients/create/` | `/account/patients/update/<id>/` | `/account/patients/delete/<id>/` |
| Spécialité (`Specialty`) | `/account/specialties/` | `/account/specialties/details/<id>/` | `/account/specialties/create/` | `/account/specialties/update/<id>/` | `/account/specialties/delete/<id>/` |
| Rendez-vous (`Appointment`) | `/appointment/list/` | `/appointment/details/<id>/` | `/appointment/create/` | `/appointment/update/<id>/` | `/appointment/delete/<id>/` |

- Vues génériques `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView` (+ versions fonctions pour la liste et le détail des médecins).
- Formulaires dans `AccountApp/forms.py` et `AppointmentApp/forms.py` : mot de passe à la création, `license_number` / `national_id` non modifiables après création.
- Suppression d'un médecin ou d'un patient ayant des rendez-vous (`on_delete=PROTECT`) : message d'erreur au lieu d'une erreur 500.
- Templates : `templates/base.html` (menu + messages), `templates/includes/` (formulaire et confirmation réutilisables).

## Captures d'écran

```bash
pip install playwright && python -m playwright install chromium
python manage.py runserver        # dans un autre terminal
python scripts/screenshots.py --nom "VotreNom" --prenom "VotrePrénom"
```

## Structure
- `AccountApp/models.py` : `User` (AbstractUser), `Specialty`, `Doctor(User)`, `Patient(User)`
- `AppointmentApp/models.py` : `Appointment` (+ `Status(TextChoices)`)
- `settings.py` : `AUTH_USER_MODEL`, `MEDIA_URL/MEDIA_ROOT`, base SQLite nommée d'après la classe (`CLASS_NAME`)

## Base de données
Le fichier SQLite s'appelle `<CLASS_NAME>.sqlite3` (`4TWIN1.sqlite3` par défaut).
Changer `CLASS_NAME` dans `settings.py` pour mettre le nom de votre classe, puis relancer `migrate`.
