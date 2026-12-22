# Online Library Management System

A Django-based library circulation application with an inventory catalog, member records, issue/return workflows and overdue fine calculation. This is a newly developed educational portfolio version with fictional demo data.

## Features

- Authenticated librarian dashboard with inventory, active members, open loans and overdue loans.
- Add and edit book records and track available copies; search title, author, ISBN and category.
- Add, edit, search and deactivate members.
- Issue books for 14 days when a copy is available and the member is active.
- Return books, automatically restore availability and calculate overdue fines.
- Filter active, overdue, returned and all loans; Django administration for master data and read-only loan history.
- Responsive HTML/CSS, SQLite, Django authentication and CSRF protection.

## Technology

Python 3.12, Django 5.2, SQLite, HTML and CSS.

## Run locally (Windows)

Extract the project ZIP, open PowerShell or Command Prompt in the project folder containing `manage.py`, and run:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py seed_demo
.venv\Scripts\python.exe manage.py runserver
```

The demo seed command asks you to choose a password of at least eight characters. Open http://127.0.0.1:8000/ and sign in with **demo_librarian** and the password you selected. The command creates three fictional books, two fictional members and one overdue loan. It does not reset an existing password.

On macOS/Linux, use `python3 -m venv .venv` and replace `.venv\Scripts\python.exe` with `.venv/bin/python`.

To start without demo data, run `manage.py createsuperuser` after migration instead of seeding, then create books and members in the portal or Django admin. Staff accounts can access circulation workflows; non-staff accounts cannot.

## Workflow

1. Open **Catalog** and create a book with an ISBN, title, author, category and copy count.
2. Open **Members** and create an active member.
3. Select **Issue book**, choose an available book and active member, then save. The loan is due 14 days from the issue date.
4. Open **Loans**, filter by status and mark a book returned. Repeating a return does not create another loan.
5. Fines are ₹5 per overdue day: max(0, return date or today's date minus due date) × 5. Return date freezes the final fine. The app does not collect or record payment.

All dates use the configured Asia/Kolkata timezone, and the loan period and fine rate are demonstration rules, not official library policy.

## Tests

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
```

Automated tests cover dashboard and search, book creation, issue capacity, duplicate return prevention, fines and authorization.

## Project structure

```text
online-library-management-system/
├── manage.py
├── requirements.txt
├── library_portal/     # settings, routes, WSGI
├── core/               # models, views, forms, migrations, tests
├── templates/          # responsive HTML pages
├── static/             # CSS
└── README.md
```

## GitHub upload

1. Extract the ZIP and open the project folder.
2. Create a repository at https://github.com/new named `online-library-management-system`.
3. Choose the visibility you want (Public allows recruiters to see the code). Leave the auto-generated README unchecked if using this included README.
4. Upload the **contents** of the project folder, not the ZIP file, using GitHub's upload-files option. Include the hidden `.gitignore`.
5. Do not upload `.venv`, `db.sqlite3`, real member records, passwords, API keys or secret configuration. Commit changes and copy the repository URL for your portfolio.

## Scope and limitations

This is a local educational application, not a production circulation system. Use only fictional member data. SQLite and the built-in development server are intended for local use; a multi-user production system needs a database with appropriate locking, stronger authorization and password controls, HTTPS, audit logging, backups, a production WSGI server, deployment static-file configuration and proper concurrency testing. Set `DJANGO_DEBUG=0`, a strong private `DJANGO_SECRET_KEY`, and `DJANGO_ALLOWED_HOSTS` for any production deployment.
