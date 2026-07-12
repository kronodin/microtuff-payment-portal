from flask import Flask, render_template_string, redirect
app = Flask(__name__)

@app.route('/')
def index():
    return redirect('/login')

@app.route('/login')
def login():
    return render_template_string(open('/home/kronos/payment-portal/index.html').read())

@app.route('/client/<phone>')
def client(phone):
    return render_template_string(open('/home/kronos/payment-portal/index.html').read())

@app.route('/admin')
def admin():
    return render_template_string(open('/home/kronos/payment-portal/index.html').read())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
