from flask import Flask, request, jsonify, render_template_string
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

# ============= ADMIN WEB PANEL =============

ADMIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>KeyAuth - Admin Panel</title>
    <meta charset="utf-8">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: Arial, sans-serif; 
            background: #1a1a1a; 
            color: white;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { margin-bottom: 30px; }
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        .tab {
            padding: 10px 20px;
            background: #2a2a2a;
            border: none;
            color: white;
            cursor: pointer;
            border-radius: 5px;
        }
        .tab.active { background: #007bff; }
        .tab-content { display: none; }
        .tab-content.active { display: block; }
        .btn {
            padding: 10px 20px;
            margin: 5px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
        }
        .btn-success { background: #28a745; color: white; }
        .btn-danger { background: #dc3545; color: white; }
        .btn-primary { background: #007bff; color: white; }
        input, textarea {
            padding: 10px;
            margin: 5px 0;
            background: #2a2a2a;
            border: 1px solid #444;
            color: white;
            border-radius: 5px;
            width: 100%;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #444;
        }
        th { background: #2a2a2a; }
        .modal {
            display: none;
            position: fixed;
            top: 0; left: 0;
            width: 100%; height: 100%;
            background: rgba(0,0,0,0.8);
            justify-content: center;
            align-items: center;
        }
        .modal.active { display: flex; }
        .modal-content {
            background: #2a2a2a;
            padding: 30px;
            border-radius: 10px;
            max-width: 500px;
            width: 90%;
        }
        .stats {
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: #2a2a2a;
            padding: 20px;
            border-radius: 10px;
            flex: 1;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔑 KeyAuth - Admin Panel</h1>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('keys')">License Keys</button>
            <button class="tab" onclick="showTab('fivem')">FiveM Stock</button>
            <button class="tab" onclick="showTab('steam')">Steam Stock</button>
            <button class="tab" onclick="showTab('history')">History</button>
        </div>
        
        <!-- Keys Tab -->
        <div id="keys" class="tab-content active">
            <button class="btn btn-success" onclick="showAddKeyModal()">+ Add Key</button>
            <button class="btn btn-primary" onclick="generateRandomKey()">Generate Random Key</button>
            <button class="btn btn-primary" onclick="loadKeys()">🔄 Refresh</button>
            
            <div class="stats" id="keysStats"></div>
            <table id="keysTable"></table>
        </div>
        
        <!-- FiveM Tab -->
        <div id="fivem" class="tab-content">
            <button class="btn btn-success" onclick="showAddAccountModal('FiveM')">+ Add Account</button>
            <button class="btn btn-primary" onclick="showBulkImportModal('FiveM')">Bulk Import</button>
            <button class="btn btn-primary" onclick="loadAccounts('FiveM')">🔄 Refresh</button>
            
            <div class="stats" id="fivemStats"></div>
            <table id="fivemTable"></table>
        </div>
        
        <!-- Steam Tab -->
        <div id="steam" class="tab-content">
            <button class="btn btn-success" onclick="showAddAccountModal('Steam')">+ Add Account</button>
            <button class="btn btn-primary" onclick="showBulkImportModal('Steam')">Bulk Import</button>
            <button class="btn btn-primary" onclick="loadAccounts('Steam')">🔄 Refresh</button>
            
            <div class="stats" id="steamStats"></div>
            <table id="steamTable"></table>
        </div>
        
        <!-- History Tab -->
        <div id="history" class="tab-content">
            <button class="btn btn-primary" onclick="loadHistory()">🔄 Refresh</button>
            <table id="historyTable"></table>
        </div>
    </div>
    
    <!-- Modal Add Key -->
    <div id="addKeyModal" class="modal">
        <div class="modal-content">
            <h2>Add License Key</h2>
            <input type="text" id="keyInput" placeholder="Enter key">
            <input type="number" id="durationInput" placeholder="Duration (days)" value="30">
            <button class="btn btn-success" onclick="addKey()">Save</button>
            <button class="btn btn-danger" onclick="closeModal('addKeyModal')">Cancel</button>
        </div>
    </div>
    
    <!-- Modal Add Account -->
    <div id="addAccountModal" class="modal">
        <div class="modal-content">
            <h2>Add Account</h2>
            <input type="text" id="emailInput" placeholder="Email/Username">
            <input type="text" id="passwordInput" placeholder="Password">
            <button class="btn btn-success" onclick="addAccount()">Save</button>
            <button class="btn btn-danger" onclick="closeModal('addAccountModal')">Cancel</button>
        </div>
    </div>
    
    <!-- Modal Bulk Import -->
    <div id="bulkImportModal" class="modal">
        <div class="modal-content">
            <h2>Bulk Import</h2>
            <p>Format: email:password (one per line)</p>
            <textarea id="bulkInput" rows="10" placeholder="email1@example.com:senha123&#10;email2@example.com:senha456"></textarea>
            <button class="btn btn-success" onclick="bulkImport()">Import</button>
            <button class="btn btn-danger" onclick="closeModal('bulkImportModal')">Cancel</button>
        </div>
    </div>
    
    <script>
        let currentApp = '';
        
        function showTab(tab) {
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.getElementById(tab).classList.add('active');
            event.target.classList.add('active');
            
            if (tab === 'keys') loadKeys();
            else if (tab === 'fivem') loadAccounts('FiveM');
            else if (tab === 'steam') loadAccounts('Steam');
            else if (tab === 'history') loadHistory();
        }
        
        function showAddKeyModal() {
            document.getElementById('addKeyModal').classList.add('active');
        }
        
        function showAddAccountModal(app) {
            currentApp = app;
            document.getElementById('addAccountModal').classList.add('active');
        }
        
        function showBulkImportModal(app) {
            currentApp = app;
            document.getElementById('bulkImportModal').classList.add('active');
        }
        
        function closeModal(id) {
            document.getElementById(id).classList.remove('active');
        }
        
        async function generateRandomKey() {
            const response = await fetch('/admin/generate_key', { method: 'POST' });
            const data = await response.json();
            alert('Key generated:\\n\\n' + data.key);
            loadKeys();
        }
        
        async function addKey() {
            const key = document.getElementById('keyInput').value;
            const duration = document.getElementById('durationInput').value;
            
            const response = await fetch('/admin/add_key', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ key, duration: parseInt(duration) })
            });
            
            const data = await response.json();
            alert(data.message);
            closeModal('addKeyModal');
            loadKeys();
        }
        
        async function addAccount() {
            const email = document.getElementById('emailInput').value;
            const password = document.getElementById('passwordInput').value;
            
            const response = await fetch('/admin/add_account', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ app: currentApp, email, password })
            });
            
            const data = await response.json();
            alert(data.message);
            closeModal('addAccountModal');
            loadAccounts(currentApp);
        }
        
        async function bulkImport() {
            const text = document.getElementById('bulkInput').value;
            const lines = text.split('\\n').filter(l => l.includes(':'));
            const accounts = lines.map(l => {
                const [email, password] = l.split(':');
                return { email: email.trim(), password: password.trim() };
            });
            
            const response = await fetch('/admin/bulk_import', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ app: currentApp, accounts })
            });
            
            const data = await response.json();
            alert(data.message);
            closeModal('bulkImportModal');
            loadAccounts(currentApp);
        }
        
        async function loadKeys() {
            const response = await fetch('/admin/get_keys');
            const data = await response.json();
            
            const stats = `
                <div class="stat-card">
                    <h3>Total Keys</h3>
                    <h2>${data.total}</h2>
                </div>
                <div class="stat-card">
                    <h3>Used</h3>
                    <h2>${data.used}</h2>
                </div>
                <div class="stat-card">
                    <h3>Available</h3>
                    <h2>${data.available}</h2>
                </div>
            `;
            document.getElementById('keysStats').innerHTML = stats;
            
            let table = '<tr><th>Key</th><th>Status</th><th>User</th><th>Created</th><th>Expires</th></tr>';
            data.keys.forEach(k => {
                table += `<tr>
                    <td>${k.key}</td>
                    <td>${k.status.toUpperCase()}</td>
                    <td>${k.user || 'N/A'}</td>
                    <td>${k.created_at}</td>
                    <td>${k.expires_at}</td>
                </tr>`;
            });
            document.getElementById('keysTable').innerHTML = table;
        }
        
        async function loadAccounts(app) {
            const response = await fetch('/admin/get_accounts?app=' + app);
            const data = await response.json();
            
            const stats = `
                <div class="stat-card">
                    <h3>Total Accounts</h3>
                    <h2>${data.total}</h2>
                </div>
                <div class="stat-card">
                    <h3>Used</h3>
                    <h2>${data.used}</h2>
                </div>
                <div class="stat-card">
                    <h3>Available</h3>
                    <h2>${data.available}</h2>
                </div>
            `;
            document.getElementById(app.toLowerCase() + 'Stats').innerHTML = stats;
            
            let table = '<tr><th>Email</th><th>Password</th><th>Status</th><th>Generated By</th><th>Generated At</th></tr>';
            data.accounts.forEach(a => {
                table += `<tr>
                    <td>${a.email}</td>
                    <td>${a.password}</td>
                    <td>${a.status.toUpperCase()}</td>
                    <td>${a.generated_by || 'N/A'}</td>
                    <td>${a.generated_at || 'N/A'}</td>
                </tr>`;
            });
            document.getElementById(app.toLowerCase() + 'Table').innerHTML = table;
        }
        
        async function loadHistory() {
            const response = await fetch('/admin/get_history');
            const data = await response.json();
            
            let table = '<tr><th>User</th><th>App</th><th>Account</th><th>Generated At</th><th>Next Available</th></tr>';
            data.history.forEach(h => {
                table += `<tr>
                    <td>${h.user}</td>
                    <td>${h.app}</td>
                    <td>${h.account}</td>
                    <td>${h.generated_at}</td>
                    <td>${h.next_available}</td>
                </tr>`;
            });
            document.getElementById('historyTable').innerHTML = table;
        }
        
        // Load initial data
        loadKeys();
    </script>
</body>
</html>
"""

@app.route('/admin')
def admin_panel():
    return render_template_string(ADMIN_HTML)

@app.route('/admin/generate_key', methods=['POST'])
def admin_generate_key():
    import random, string
    key = ''.join(random.choices(string.ascii_uppercase + string.digits, k=20))
    formatted_key = '-'.join([key[i:i+5] for i in range(0, 20, 5)])
    
    database = load_database()
    expires = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    
    database["keys"].append({
        "key": formatted_key,
        "status": "unused",
        "user": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "expires_at": expires
    })
    
    save_database(database)
    return jsonify({"success": True, "key": formatted_key})

@app.route('/admin/add_key', methods=['POST'])
def admin_add_key():
    data = request.json
    database = load_database()
    
    expires = (datetime.now() + timedelta(days=data['duration'])).strftime("%Y-%m-%d %H:%M:%S")
    
    database["keys"].append({
        "key": data['key'],
        "status": "unused",
        "user": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "expires_at": expires
    })
    
    save_database(database)
    return jsonify({"success": True, "message": "Key added!"})

@app.route('/admin/add_account', methods=['POST'])
def admin_add_account():
    data = request.json
    database = load_database()
    
    database["accounts"][data['app']].append({
        "email": data['email'],
        "password": data['password'],
        "status": "available",
        "generated_by": "",
        "generated_at": ""
    })
    
    save_database(database)
    return jsonify({"success": True, "message": "Account added!"})

@app.route('/admin/bulk_import', methods=['POST'])
def admin_bulk_import():
    data = request.json
    database = load_database()
    
    for acc in data['accounts']:
        database["accounts"][data['app']].append({
            "email": acc['email'],
            "password": acc['password'],
            "status": "available",
            "generated_by": "",
            "generated_at": ""
        })
    
    save_database(database)
    return jsonify({"success": True, "message": f"{len(data['accounts'])} accounts imported!"})

@app.route('/admin/get_keys')
def admin_get_keys():
    database = load_database()
    keys = database["keys"]
    return jsonify({
        "keys": keys,
        "total": len(keys),
        "used": sum(1 for k in keys if k["status"] == "used"),
        "available": sum(1 for k in keys if k["status"] == "unused")
    })

@app.route('/admin/get_accounts')
def admin_get_accounts():
    app = request.args.get('app')
    database = load_database()
    accounts = database["accounts"][app]
    return jsonify({
        "accounts": accounts,
        "total": len(accounts),
        "used": sum(1 for a in accounts if a["status"] == "used"),
        "available": sum(1 for a in accounts if a["status"] == "available")
    })

@app.route('/admin/get_history')
def admin_get_history():
    database = load_database()
    return jsonify({"history": database["generated_history"]})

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
