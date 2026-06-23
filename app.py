from decimal import Decimal

from flask import Flask, jsonify, render_template, request

import banking_service as service
from banking_service import BankingError

app = Flask(__name__)


def serialize_row(row: dict) -> dict:
    result = {}
    for key, value in row.items():
        if isinstance(value, Decimal):
            result[key] = float(value)
        elif hasattr(value, "isoformat"):
            result[key] = value.isoformat()
        else:
            result[key] = value
    return result


@app.errorhandler(BankingError)
def handle_banking_error(exc: BankingError):
    return jsonify({"error": str(exc)}), 400


@app.errorhandler(Exception)
def handle_unexpected_error(exc: Exception):
    return jsonify({"error": str(exc)}), 500


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/accounts", methods=["GET"])
def list_accounts():
    accounts = [serialize_row(a) for a in service.get_all_accounts()]
    return jsonify(accounts)


@app.route("/api/accounts/<int:account_id>", methods=["GET"])
def get_account(account_id: int):
    return jsonify(serialize_row(service.get_account(account_id)))


@app.route("/api/accounts", methods=["POST"])
def create_account():
    data = request.get_json(force=True)
    account = service.create_account(
        name=data["name"],
        email=data["email"],
        phone=data["phone"],
        balance=float(data.get("balance", 0)),
    )
    return jsonify(serialize_row(account)), 201


@app.route("/api/accounts/<int:account_id>", methods=["PUT"])
def update_account(account_id: int):
    data = request.get_json(force=True)
    account = service.update_account(
        account_id,
        name=data.get("name"),
        email=data.get("email"),
        phone=data.get("phone"),
    )
    return jsonify(serialize_row(account))


@app.route("/api/accounts/<int:account_id>", methods=["DELETE"])
def delete_account(account_id: int):
    service.delete_account(account_id)
    return jsonify({"message": f"Account {account_id} deleted."})


@app.route("/api/accounts/<int:account_id>/deposit", methods=["POST"])
def deposit(account_id: int):
    data = request.get_json(force=True)
    account = service.deposit(account_id, float(data["amount"]))
    return jsonify(serialize_row(account))


@app.route("/api/accounts/<int:account_id>/withdraw", methods=["POST"])
def withdraw(account_id: int):
    data = request.get_json(force=True)
    account = service.withdraw(account_id, float(data["amount"]))
    return jsonify(serialize_row(account))


@app.route("/api/transfer", methods=["POST"])
def transfer():
    data = request.get_json(force=True)
    result = service.transfer(
        int(data["from_account_id"]),
        int(data["to_account_id"]),
        float(data["amount"]),
    )
    return jsonify(
        {
            "from_account": serialize_row(result["from_account"]),
            "to_account": serialize_row(result["to_account"]),
            "amount": result["amount"],
        }
    )


@app.route("/api/transactions", methods=["GET"])
def transactions():
    account_id = request.args.get("account_id", type=int)
    rows = [serialize_row(r) for r in service.get_transactions(account_id)]
    return jsonify(rows)


@app.route("/api/deposits", methods=["GET"])
def deposits():
    account_id = request.args.get("account_id", type=int)
    rows = [serialize_row(r) for r in service.get_deposits(account_id)]
    return jsonify(rows)


@app.route("/api/withdrawals", methods=["GET"])
def withdrawals():
    account_id = request.args.get("account_id", type=int)
    rows = [serialize_row(r) for r in service.get_withdrawals(account_id)]
    return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
