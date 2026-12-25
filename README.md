# Banking Management System

A simple **Banking Management System** developed as a class project using Python, Flask, and MySQL. The application provides basic banking operations through a web-based dashboard as well as a command-line interface.

## Features

- **Account Management:** Create, view, update, and delete bank accounts.
- **Deposits:** Add money to an account and maintain deposit records.
- **Withdrawals:** Withdraw money with balance validation.
- **Fund Transfers:** Transfer money between accounts.
- **Transaction History:** View recorded deposits, withdrawals, and transfers.
- **Web Dashboard:** Manage banking operations through a simple Flask-based interface.
- **CLI Support:** Perform banking operations through a terminal menu.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Flask | Web application and REST APIs |
| MySQL | Relational database |
| SQL | Database operations |
| HTML, CSS, JavaScript | Frontend dashboard |
| python-dotenv | Environment configuration |

## Project Structure

```text
Banking-system/
│
├── app.py
├── banking_service.py
├── config.py
├── database.py
├── main.py
├── schema.sql
├── requirements.txt
├── .env.example
│
└── templates/
    └── dashboard.html
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Savn-says/Banking-system.git
cd Banking-system
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure MySQL

- Create a MySQL database.
- Execute the SQL commands in `schema.sql`.
- Create a `.env` file using `.env.example` as a reference.
- Add your MySQL host, port, username, password, and database name.

### 4. Run the application

**Web Dashboard:**

```bash
python app.py
```

Open `http://localhost:5000` in your browser.

**Command-Line Interface:**

```bash
python main.py
```

## Learning Outcomes

Through this project, I gained practical exposure to:

- Python application development.
- Connecting Python applications with MySQL.
- Writing SQL queries and working with relational databases.
- Building basic REST APIs using Flask.
- Implementing CRUD operations and basic banking workflows.
- Organizing backend code into separate modules.

## Disclaimer

This project was developed for academic and learning purposes. It is a basic demonstration of banking operations and is not intended for real-world financial transactions.
