"""Génère les captures d'écran de toutes les interfaces CRUD avec VOTRE nom et prénom.

Prérequis (une seule fois) :
    pip install playwright
    python -m playwright install chromium

Utilisation (le serveur doit tourner : python manage.py runserver) :
    python scripts/screenshots.py --nom "Ben Ali" --prenom "Mohamed"

Les images sont créées dans le dossier screenshots/.
"""
import argparse
import os
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright


def slug(text):
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '.', text.lower()).strip('.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--nom', required=True)
    parser.add_argument('--prenom', required=True)
    parser.add_argument('--url', default='http://127.0.0.1:8000')
    parser.add_argument('--out', default='screenshots')
    args = parser.parse_args()

    nom, prenom, base = args.nom, args.prenom, args.url.rstrip('/')
    login = slug(f'{prenom}.{nom}')
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    n = 0

    def shot(page, name):
        nonlocal n
        n += 1
        path = out / f'{n:02d}_{name}.png'
        page.screenshot(path=str(path), full_page=True)
        print('  ✓', path)

    when = (datetime.now() + timedelta(days=7)).replace(hour=10, minute=30)

    with sync_playwright() as p:
        # CHROME_PATH (facultatif) : utiliser un Chrome déjà installé
        browser = p.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or None)
        page = browser.new_page(viewport={'width': 1280, 'height': 800})

        page.goto(base + '/appointment/')
        shot(page, 'accueil')

        # ---------------- Spécialités
        page.goto(base + '/account/specialties/create/')
        page.fill('#id_name', f'Médecine générale ({prenom} {nom})')
        shot(page, 'specialite_ajout')
        page.click('button[type=submit]')
        shot(page, 'specialites_liste')
        page.click('tr:has-text("Médecine générale") >> text=Détails')
        shot(page, 'specialite_details')
        page.click('main >> text=Modifier')
        page.fill('#id_name', f'Médecine générale - {prenom} {nom}')
        shot(page, 'specialite_modification')
        page.click('button[type=submit]')

        # ---------------- Médecins
        page.goto(base + '/account/create/')
        page.fill('#id_username', f'dr.{login}')
        page.fill('#id_first_name', prenom)
        page.fill('#id_last_name', nom)
        page.fill('#id_email', f'{login}@cabinet.tn')
        page.fill('#id_license_number', '654321')
        page.check('label:has-text("Médecine générale") >> input')
        page.fill('#id_password1', 'Zx9#kLm42Qp')
        page.fill('#id_password2', 'Zx9#kLm42Qp')
        shot(page, 'medecin_ajout')
        page.click('button[type=submit]')
        shot(page, 'medecins_liste')
        page.click('tr:has-text("654321") >> text=Détails')
        shot(page, 'medecin_details')
        page.click('main >> text=Modifier')
        page.fill('#id_email', f'dr.{login}@cabinet.tn')
        shot(page, 'medecin_modification')
        page.click('button[type=submit]')
        page.click('tr:has-text("654321") >> text=Supprimer')
        shot(page, 'medecin_suppression_confirmation')

        # ---------------- Patients
        page.goto(base + '/account/patients/create/')
        page.fill('#id_username', login)
        page.fill('#id_first_name', prenom)
        page.fill('#id_last_name', nom)
        page.fill('#id_email', f'{login}@mail.tn')
        page.fill('#id_national_id', '11223344')
        page.fill('#id_phone', '98765432')
        page.fill('#id_birth_date', '2003-06-15')
        page.fill('#id_password1', 'Zx9#kLm42Qp')
        page.fill('#id_password2', 'Zx9#kLm42Qp')
        shot(page, 'patient_ajout')
        page.click('button[type=submit]')
        shot(page, 'patients_liste')
        page.click('tr:has-text("11223344") >> text=Détails')
        shot(page, 'patient_details')
        page.click('main >> text=Modifier')
        page.fill('#id_phone', '98765400')
        shot(page, 'patient_modification')
        page.click('button[type=submit]')
        page.click('tr:has-text("11223344") >> text=Supprimer')
        shot(page, 'patient_suppression_confirmation')

        # ---------------- Rendez-vous
        page.goto(base + '/appointment/create/')
        page.select_option('#id_patient', label=f'{prenom} {nom}')
        page.select_option('#id_doctor', label=f'Dr {prenom} {nom}')
        page.fill('#id_appointment_date', when.strftime('%Y-%m-%dT%H:%M'))
        page.fill('#id_reason', f'Consultation de {prenom} {nom}')
        shot(page, 'rendezvous_ajout')
        page.click('button[type=submit]')
        shot(page, 'rendezvous_liste')
        page.click(f'tr:has-text("Consultation de {prenom}") >> text=Détails')
        shot(page, 'rendezvous_details')
        page.click('main >> text=Modifier')
        page.select_option('#id_status', 'CONFIRMED')
        shot(page, 'rendezvous_modification')
        page.click('button[type=submit]')
        shot(page, 'rendezvous_liste_apres_modification')
        page.click(f'tr:has-text("Consultation de {prenom}") >> text=Supprimer')
        shot(page, 'rendezvous_suppression_confirmation')
        page.click('button[type=submit]')
        shot(page, 'rendezvous_liste_apres_suppression')

        # Suppression protégée : le médecin du rendez-vous de démonstration
        page.goto(base + '/account/list/')
        page.click('tr:has-text("123456") >> text=Supprimer')
        page.click('button[type=submit]')
        shot(page, 'suppression_protegee_message')

        page.goto(base + '/appointment/')
        shot(page, 'accueil_final')
        browser.close()
    print(f'{n} captures enregistrées dans {out}/')


if __name__ == '__main__':
    main()
