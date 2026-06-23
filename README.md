# Banking Management System

Simple Flask-based banking management system with a small CLI utility.

**Requirements:**
- Python 3.10+
- MySQL server
- Install dependencies: `pip install -r requirements.txt`

**Setup:**
1. Copy the example environment file and update credentials:

   cp .env.example .env

   Edit `.env` and set `DB_PASSWORD` (and other DB_* values if needed).

2. Create the database and schema. Example (adjust user/host as needed):

   ```bash
   mysql -u root -p
   CREATE DATABASE banking_system;
   USE banking_system;
   SOURCE schema.sql;
   ```

3. Run the app:

   ```bash
   pip install -r requirements.txt
   python app.py
   ```

   The web UI is available at http://127.0.0.1:5000

**CLI:**
- `python main.py` runs the command-line interface for admin actions.

**Notes:**
- The `.env` file contains sensitive credentials and is excluded from git via `.gitignore`.
- If you need to change DB connection details, edit the `DB_*` variables in `.env`.

**API Endpoints** (basic):
- `GET /api/accounts` — list accounts
- `GET /api/accounts/<id>` — get account
- `POST /api/accounts` — create account
- `POST /api/accounts/<id>/deposit` — deposit
- `POST /api/accounts/<id>/withdraw` — withdraw
- `POST /api/transfer` — transfer between accounts

**License & Contributing**
- Add a license and contribution guidelines as desired.
