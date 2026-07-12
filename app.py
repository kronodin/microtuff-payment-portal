import json, os, secrets
from datetime import datetime
from flask import Flask, request, redirect, url_for, render_template_string, flash

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

BASE = os.path.dirname(os.path.abspath(__file__))
CLIENTS_FILE = os.path.join(BASE, 'data', 'clients.json')


def load_data():
    with open(CLIENTS_FILE, 'r') as f:
        return json.load(f)


def save_data(data):
    with open(CLIENTS_FILE, 'w') as f:
        json.dump(data, f, indent=2)


@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)


@app.route('/client/<phone>')
def client_portal(phone):
    data = load_data()
    clients = {c['phone']: c for c in data['clients']}
    client = clients.get(phone)
    if not client:
        return make_not_found(phone)
    return render_template_string(CLIENT_TEMPLATE, client=client)


@app.route('/confirm', methods=['POST'])
def confirm():
    phone = request.form.get('phone', '').strip()
    method = request.form.get('method', '').strip()
    amount = request.form.get('amount', '').strip()
    note = request.form.get('note', '').strip()
    if not phone or not method or not amount:
        flash('Missing fields.')
        return redirect(url_for('home'))
    data = load_data()
    clients = {c['phone']: c for c in data['clients']}
    client = clients.get(phone)
    if not client:
        client = {'name': phone, 'phone': phone, 'balance': '0'}
        data['clients'].append(client)
    entry = {
        'phone': phone,
        'name': client.get('name', phone),
        'method': method,
        'amount': amount,
        'note': note,
        'time': datetime.now().isoformat(),
    }
    data['confirmations'].append(entry)
    save_data(data)
    return redirect(url_for('client_portal', phone=phone))


def make_not_found(phone):
    body = '''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Microtuff Solutions — Not Found</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Segoe UI,Tahoma,Geneva,Verdana,sans-serif;background:#f5f7fa;color:#1a2332}
.container{max-width:720px;margin:0 auto;padding:24px 16px;text-align:center}
.card{background:#fff;border-radius:10px;padding:20px;box-shadow:0 2px 6px rgba(0,0,0,.06);margin-top:40px}
.card h1{color:#0d3d8f;margin-bottom:8px}
.card a{color:#0d3d8f}
</style>
</head>
<body>
<div class="container">
<div class="card">
<h1>No account linked to this phone</h1>
<p>Please contact Microtuff Solutions to create an account.</p>
<br>
<a href="/">Back to login</a>
</div>
</div>
</body>
</html>
'''
    return render_template_string(body)


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    data = load_data()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        balance = request.form.get('balance', '0').strip()
        if not phone:
            flash('Phone required.')
        else:
            data['clients'].append({'name': name or phone, 'phone': phone, 'balance': balance})
            save_data(data)
            flash('Client added.')
    return render_template_string(ADMIN_TEMPLATE, clients=data['clients'], confirmations=list(reversed(data['confirmations']))[:50])


HOME_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Microtuff Solutions — Payment Portal</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; color: #1a2332; }
.container { max-width: 720px; margin: 0 auto; padding: 24px 16px; }
.header { text-align: center; margin-bottom: 22px; }
.header h1 { color: #0d3d8f; font-size: 1.6rem; margin-bottom: 6px; }
.header p { color: #4a5568; }
.card { background: #fff; border-radius: 10px; padding: 18px; box-shadow: 0 2px 6px rgba(0,0,0,.06); margin-bottom: 16px; }
.card h2 { color: #0d3d8f; margin-bottom: 10px; font-size: 1.1rem; }
.field { margin-bottom: 10px; }
.field label { display: block; font-weight: 600; margin-bottom: 6px; color: #2d3748; }
.field input, .field select { width: 100%; padding: 12px; border: 2px solid #cbd5e0; border-radius: 6px; font-size: 1rem; }
.bank-card { max-width: 320px; margin: 0 auto 18px; text-align: center; background: #fff; border-radius: 10px; padding: 16px; border: 2px solid #e2e8f0; box-shadow: 0 2px 6px rgba(0,0,0,.06); }
.bank-card strong { color: #0d3d8f; }
.detail-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f1f5f9; }
.detail-row .label { color: #64748b; }
.detail-row .value { font-weight: 600; color: #0d3d8f; text-align: right; }
.btn { display: block; width: 100%; padding: 14px; background: #0d3d8f; color: #fff; border: none; border-radius: 8px; font-size: 1rem; font-weight: 700; cursor: pointer; }
.btn:disabled { background: #94a3b8; cursor: not-allowed; }
.link { text-align: center; margin-top: 14px; }
.link a { color: #0d3d8f; }
.footer { text-align: center; margin-top: 18px; color: #718096; font-size: .85rem; }
.alert { background: #fff1f0; color: #9b1c1c; padding: 10px; border-radius: 6px; margin-bottom: 12px; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Microtuff Solutions</h1>
    <p>Secure Payment Portal — Phone-based client accounts</p>
  </div>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for message in messages %}
        <div class="alert">{{ message }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <div class="card">
    <h2>Client Login</h2>
    <form method="get" action="/client/">
      <div class="field">
        <label>Phone Number</label>
        <input type="tel" name="phone" placeholder="e.g. +1XXXXXXXXXX" required>
      </div>
      <div class="field">
        <label>Password / PIN</label>
        <input type="password" name="pin" placeholder="Use your phone number as PIN">
      </div>
      <button class="btn" type="submit">Open My Account</button>
    </form>
    <div class="link"><a href="/admin">Admin</a></div>
  </div>
</div>
</body>
</html>
'''

CLIENT_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Microtuff Solutions — Client Account</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; color: #1a2332; }
.container { max-width: 720px; margin: 0 auto; padding: 24px 16px; }
.header { text-align: center; margin-bottom: 22px; }
.header h1 { color: #0d3d8f; font-size: 1.6rem; margin-bottom: 6px; }
.header p { color: #4a5568; }
.card { background: #fff; border-radius: 10px; padding: 18px; box-shadow: 0 2px 6px rgba(0,0,0,.06); margin-bottom: 16px; }
.card h2 { color: #0d3d8f; margin-bottom: 10px; font-size: 1.1rem; }
.row { display: grid; grid-template-columns: 1fr; gap: 12px; margin-bottom: 16px; }
.bank-card { background: #fff; border-radius: 10px; padding: 16px; border: 2px solid #e2e8f0; box-shadow: 0 2px 6px rgba(0,0,0,.06); }
.bank-card strong { color: #0d3d8f; }
.detail-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f1f5f9; }
.detail-row .label { color: #64748b; }
.detail-row .value { font-weight: 600; color: #0d3d8f; text-align: right; }
.field { margin-bottom: 10px; }
.field label { display: block; font-weight: 600; margin-bottom: 6px; color: #2d3748; }
.field input, .field select, .field textarea { width: 100%; padding: 12px; border: 2px solid #cbd5e0; border-radius: 6px; font-size: 1rem; }
.btn { display: block; width: 100%; padding: 14px; background: #0d3d8f; color: #fff; border: none; border-radius: 8px; font-size: 1rem; font-weight: 700; cursor: pointer; text-decoration: none; text-align: center; }
.whatsapp-btn { background: #128c7e; }
.footer { text-align: center; margin-top: 18px; color: #718096; font-size: .85rem; }
.alert { background: #fff1f0; color: #9b1c1c; padding: 10px; border-radius: 6px; margin-bottom: 12px; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Microtuff Solutions</h1>
    <p>Client Account: {{ client.name }}</p>
  </div>

  {% with messages = get_flashed_messages() %}
    {% if messages %}
      {% for message in messages %}
        <div class="alert">{{ message }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <div class="card">
    <h2>Account Summary</h2>
    <div class="detail-row"><span class="label">Phone</span><span class="value">{{ client.phone }}</span></div>
    <div class="detail-row"><span class="label">Balance Due</span><span class="value">{{ client.balance }}</span></div>
  </div>

  <div class="card">
    <h2>Bank Transfer</h2>
    <div class="row">
      <div class="bank-card">
        <strong>Scotiabank</strong>
        <div class="detail-row"><span class="label">Account Name</span><span class="value">ROY BECKFORD</span></div>
        <div class="detail-row"><span class="label">Account</span><span class="value">00125 000438731</span></div>
        <div class="detail-row"><span class="label">Currency</span><span class="value">JMD</span></div>
        <div class="detail-row"><span class="label">Type</span><span class="value">Savings</span></div>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Confirm Cash Payment</h2>
    <form method="post" action="/confirm">
      <input type="hidden" name="phone" value="{{ client.phone }}">
      <div class="field">
        <label>Payment Method</label>
        <select name="method">
          <option value="Cash">Cash</option>
          <option value="Scotiabank Transfer">Scotiabank Transfer</option>
        </select>
      </div>
      <div class="field">
        <label>Amount Paid (JMD)</label>
        <input type="number" name="amount" placeholder="Enter amount" required>
      </div>
      <div class="field">
        <label>Note / Reference</label>
        <textarea name="note" rows="3" placeholder="Transaction ID, teller, etc."></textarea>
      </div>
      <button class="btn" type="submit">Confirm Payment</button>
    </form>
  </div>

  <a class="btn whatsapp-btn" href="https://wa.me/18767836062?text={{ client.phone|urlencode }}%20payment%20confirmation" target="_blank">Chat with Microtuff</a>

  <div class="footer">
    Microtuff Solutions · info@microtuffsolutions.com · +1 (876) 803-6062
  </div>
</div>
</body>
</html>
'''

ADMIN_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Microtuff Solutions — Admin</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; color: #1a2332; padding: 24px; }
.container { max-width: 980px; margin: 0 auto; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
.header h1 { color: #0d3d8f; }
.card { background: #fff; border-radius: 10px; padding: 18px; box-shadow: 0 2px 6px rgba(0,0,0,.06); margin-bottom: 16px; }
.card h2 { color: #0d3d8f; margin-bottom: 10px; }
.field { margin-bottom: 10px; }
.field label { display: block; font-weight: 600; margin-bottom: 6px; }
.field input { padding: 10px; border: 2px solid #cbd5e0; border-radius: 6px; width: 100%; }
.btn { padding: 10px 14px; background: #0d3d8f; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-weight: 700; }
.btn-row { display: flex; gap: 10px; }
table { width: 100%; border-collapse: collapse; margin-top: 10px; }
th, td { text-align: left; padding: 10px; border-bottom: 1px solid #e2e8f0; font-size: .95rem; }
th { color: #4a5568; font-weight: 600; }
a { color: #0d3d8f; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Microtuff Solutions — Admin</h1>
    <a href="/">Portal Home</a>
  </div>

  <div class="card">
    <h2>Add Client</h2>
    <form method="post">
      <div class="field"><label>Name</label><input name="name" placeholder="Client name"></div>
      <div class="field"><label>Phone (login ID)</label><input name="phone" placeholder="+1XXXXXXXXXX" required></div>
      <div class="field"><label>Initial Balance</label><input name="balance" placeholder="0"></div>
      <button class="btn" type="submit">Create Client Account</button>
    </form>
  </div>

  <div class="card">
    <h2>Clients</h2>
    <table>
      <tr><th>Name</th><th>Phone</th><th>Balance</th><th>Portal</th></tr>
      {% for c in clients %}
        <tr>
          <td>{{ c.name }}</td>
          <td>{{ c.phone }}</td>
          <td>{{ c.balance }}</td>
          <td><a href="/client/{{ c.phone }}">Open</a></td>
        </tr>
      {% endfor %}
    </table>
  </div>

  <div class="card">
    <h2>Recent Confirmations</h2>
    <table>
      <tr><th>Time</th><th>Client</th><th>Method</th><th>Amount</th><th>Note</th></tr>
      {% for c in confirmations %}
        <tr>
          <td>{{ c.time[:19] }}</td>
          <td>{{ c.name }}</td>
          <td>{{ c.method }}</td>
          <td>{{ c.amount }}</td>
          <td>{{ c.note }}</td>
        </tr>
      {% endfor %}
    </table>
  </div>
</div>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
