# Mini CRM (Django)

A small CRM to manage leads and move deals through a sales pipeline.

## Features
- Sign up, log in, log out (Django auth). Each user sees only their own data.
- Leads: add, edit, delete, live search and status filter (HTMX, no page reload).
- Convert a lead into a deal with one click.
- Deals pipeline board: change a deal's stage from a dropdown and the board updates instantly (HTMX).
- Dashboard: lead counts, open deals, won value, deals by stage, recent leads.
- Django admin for all records.
- `seed_demo` command to fill in sample data.

## Tech
Django 5, SQLite (Django's default database), Bootstrap 5, HTMX.

## Run it
```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo <your-username>   # optional sample data
python manage.py runserver
```
Open http://127.0.0.1:8000

## Structure
- `crm/models.py` - Lead and Deal tables.
- `crm/views.py` - pages and the HTMX endpoints.
- `crm/forms.py` - forms with Bootstrap styling.
- `crm/templates/` - pages; files starting with `_` are partials HTMX swaps in.
