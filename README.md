# Job Application Portal

A DBMS lab project built with Flask and MariaDB to collect and view job applications.

## Features
- Registration and login
- 4-stage application form
- Admin panel

## Tech Stack
Python, Flask, PyMySQL, MariaDB, HTML, CSS, JavaScript

## Setup
You need Git, Python 3 with pip, and a running MariaDB server.

```bash
git clone https://github.com/hussain2k4/Takemee.git
cd Takemee
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo mariadb < db_schema.sql
```

Set your own database username and password in `app.py`, then run:

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Screenshots
### Login / Registration
![Login](screenshots/login.png)

### Application Form
![Form](screenshots/form.png)

### Admin Panel
![Admin](screenshots/admin.png)

## Author
**Md. Emam Hussain**
GitHub: [@hussain2k4](https://github.com/hussain2k4)
