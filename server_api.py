from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

DATABASE_FILE = "database.json"

def load_database():
    if os.path.exists(DATABASE_FILE):
        with open(DATABASE_FILE, 'r') as f:
            return json.load(f)
    return {
        "keys": [],
        "accounts": {
            "FiveM": [],
            "Steam": []
        },
        "generated_history": []
    }

def save_database(data):
    with open(DATABASE_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/api/validate_key', methods=['POST'])
def validate_key():
    data = request.json
    key = data.get('key')
    
    database = load_database()
    
    for key_data in database["keys"]:
        if key_data["key"] == key:
            if key_data["status"] == "used":
                return jsonify({"success": False, "message": "Key already in use!"})
            
            expires = datetime.strptime(key_data["expires_at"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() > expires:
                return jsonify({"success": False, "message": "Key expired!"})
            
            # Marca como usada
            key_data["status"] = "used"
            key_data["user"] = data.get('user', 'User')
            save_database(database)
            
            return jsonify({
                "success": True,
                "expires_at": key_data["expires_at"]
            })
    
    return jsonify({"success": False, "message": "Invalid key!"})

@app.route('/api/check_session', methods=['POST'])
def check_session():
    data = request.json
    key = data.get('key')
    
    database = load_database()
    
    for key_data in database["keys"]:
        if key_data["key"] == key and key_data["status"] == "used":
            expires = datetime.strptime(key_data["expires_at"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() > expires:
                return jsonify({"valid": False})
            return jsonify({"valid": True, "expires_at": key_data["expires_at"]})
    
    return jsonify({"valid": False})

@app.route('/api/get_available_count', methods=['POST'])
def get_available_count():
    data = request.json
    app_name = data.get('app')
    
    database = load_database()
    accounts = database["accounts"].get(app_name, [])
    count = sum(1 for a in accounts if a["status"] == "available")
    
    return jsonify({"count": count})

@app.route('/api/generate_account', methods=['POST'])
def generate_account():
    data = request.json
    key = data.get('key')
    app_name = data.get('app')
    last_generated = data.get('last_generated')
    
    # Verifica cooldown
    if last_generated:
        last_time = datetime.strptime(last_generated, "%Y-%m-%d %H:%M:%S")
        next_time = last_time + timedelta(hours=2)
        if datetime.now() < next_time:
            diff = next_time - datetime.now()
            hours = diff.seconds // 3600
            minutes = (diff.seconds % 3600) // 60
            return jsonify({
                "success": False,
                "message": f"Wait {hours}h {minutes}m"
            })
    
    database = load_database()
    
    # Busca conta disponível
    accounts = database["accounts"].get(app_name, [])
    available = [a for a in accounts if a["status"] == "available"]
    
    if not available:
        return jsonify({
            "success": False,
            "message": f"No {app_name} accounts available!"
        })
    
    # Pega primeira conta
    account = available[0]
    account["status"] = "used"
    account["generated_by"] = key
    account["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Adiciona ao histórico
    next_available = (datetime.now() + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    
    database["generated_history"].append({
        "user": key,
        "app": app_name,
        "account": account["email"],
        "generated_at": account["generated_at"],
        "next_available": next_available
    })
    
    save_database(database)
    
    return jsonify({
        "success": True,
        "email": account["email"],
        "password": account["password"],
        "generated_at": account["generated_at"]
    })

@app.route('/api/admin/stats', methods=['GET'])
def admin_stats():
    database = load_database()
    
    return jsonify({
        "keys": {
            "total": len(database["keys"]),
            "used": sum(1 for k in database["keys"] if k["status"] == "used")
        },
        "fivem": {
            "total": len(database["accounts"]["FiveM"]),
            "available": sum(1 for a in database["accounts"]["FiveM"] if a["status"] == "available")
        },
        "steam": {
            "total": len(database["accounts"]["Steam"]),
            "available": sum(1 for a in database["accounts"]["Steam"] if a["status"] == "available")
        },
        "history": len(database["generated_history"])
    })

if __name__ == '__main__':
    # Cria database se não existir
    if not os.path.exists(DATABASE_FILE):
        save_database(load_database())
    
    # Porta 5000 para local, ou use variável de ambiente para deploy
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
