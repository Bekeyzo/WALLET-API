from flask import Flask, request, jsonify
import random

app = Flask(__name__)

wallets = {}

def generate_account_number():
    while True:
        number = ''.join([str(random.randint(0,9)) for _ in range(10)])
        if number not in [w['account_number'] for w in wallets.values()]:
            return number

def get_wallet_by_account(account_number):
    for wallet in wallets.values():
        if wallet['account_number'] == account_number:
            return wallet
    return None

@app.route('/wallet/create', methods=['POST'])
def create_wallet():
    data = request.get_json()
    name = data.get('name')

    if not name:
        return jsonify({"error": "Name is required"}), 400

    user_id = str(len(wallets) + 1)
    account_number = generate_account_number()

    wallets[user_id] = {
        "user_id": user_id,
        "name": name,
        "account_number": account_number,
        "balance": 0.0
    }

    return jsonify({
        "message": "Wallet created successfully",
        "user_id": user_id,
        "account_number": account_number,
        "name": name,
        "balance": 0.0
    }), 201

@app.route('/wallet/<user_id>/fund', methods=['POST']) 
def fund_wallet(user_id):
    data = request.get_json()
    action = data.get('action')
    amount = data.get('amount')
    
    if user_id not in wallets:
        return jsonify({"error": "Wallet not found"}), 404

    if not action or action not in ['credit', 'debit']:
        return jsonify({"error": "Action must be either 'credit' or 'debit'"}), 400

    if not amount or float(amount) <= 0:
        return jsonify({"error": "Amount must be greater than 0"}), 400

    amount = float(amount)
    wallet = wallets[user_id]

    if action == 'credit':
        wallet['balance'] += amount
        return jsonify({
            "message": f"Wallet credited with {amount}",
            "new_balance": wallet['balance']
        })
    
    if action == 'debit':
        if wallet['balance'] < amount:
            return jsonify({"error": "Insufficient funds"}), 400
        wallet['balance'] -= amount
        return jsonify({
            "message": f"Wallet debited by {amount}",
            "new_balance": wallet['balance']
        })

@app.route('/wallet/transfer', methods=['POST'])
def transfer_money():
    data = request.get_json() or {}
    from_acc = data.get('from_account')
    to_acc = data.get('to_account')
    amount = float(data.get('amount', 0))

    if not from_acc or not to_acc or amount <= 0:
        return jsonify({"error": "Invalid transfer details"}), 400

    sender = get_wallet_by_account(from_acc)
    receiver = get_wallet_by_account(to_acc)

    if not sender or not receiver:
        return jsonify({"error": "Invalid account number"}), 404

    if sender['balance'] < amount:
        return jsonify({"error": "Insufficient funds"}), 400

    sender['balance'] -= amount
    receiver['balance'] += amount

    return jsonify({
        "message": "Transfer successful",
        "sender_balance": sender['balance'],
        "receiver_balance": receiver['balance']
    }), 200

if __name__ == '__main__':
    app.run(debug=True)