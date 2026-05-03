#!/usr/bin/env python3
"""
# MarketLens — Flask Backend
Academic Project — University
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sqlite3, hashlib, os, json, datetime

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'marketlens_academic_2025_secret'
CORS(app)

DB_PATH = 'data/marketlens.db'

# ─── DATABASE INIT ───────────────────────────────────────────

def init_db():
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            plan TEXT DEFAULT 'free',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_login TEXT
        );
        CREATE TABLE IF NOT EXISTS blog_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            excerpt TEXT,
            author TEXT,
            category TEXT,
            tags TEXT,
            views INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            user_name TEXT,
            rating INTEGER,
            text TEXT,
            plan TEXT,
            helpful INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS watchlists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            symbol TEXT,
            added_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS terminal_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            command TEXT,
            output TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    # Seed demo users
    for email, name, plan, pw in [
        ('free@marketlens.in', 'Demo Free User', 'free', 'demo123'),
        ('pro@marketlens.in',  'Demo Pro User',  'pro', 'demo123'),
        ('max@marketlens.in',  'Demo Max User',  'max', 'demo123'),
        ('admin@gmail.com',    'Admin',          'admin', 'admin123'),
    ]:
        ph = hashlib.sha256(pw.encode()).hexdigest()
        try:
            c.execute('INSERT INTO users (name,email,password_hash,plan) VALUES (?,?,?,?)', (name,email,ph,plan))
        except: pass
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ─── ROUTES — PUBLIC PAGES ────────────────────────────────────

@app.route('/')
def index(): return render_template('index.html')

@app.route('/pricing.html')
def pricing(): return render_template('pricing.html')

@app.route('/about.html')
def about(): return render_template('about.html')

@app.route('/blog.html')
def blog(): return render_template('blog.html')

@app.route('/login.html')
def login_page(): return render_template('login.html')

@app.route('/signup.html')
def signup_page(): return render_template('signup.html')

@app.route('/reviews.html')
def reviews(): return render_template('reviews.html')

# ─── ROUTES — AUTH PAGES ──────────────────────────────────────

@app.route('/dashboard.html')
def dashboard(): return render_template('dashboard.html')

@app.route('/terminal.html')
def terminal(): return render_template('terminal.html')

@app.route('/markets.html')
def markets(): return render_template('markets.html')

@app.route('/valuation.html')
def valuation(): return render_template('valuation.html')

@app.route('/montecarlo.html')
def montecarlo(): return render_template('montecarlo.html')

@app.route('/projection.html')
def projection(): return render_template('projection.html')

@app.route('/derivatives.html')
def derivatives(): return render_template('derivatives.html')

@app.route('/currency.html')
def currency(): return render_template('currency.html')

@app.route('/commodities.html')
def commodities(): return render_template('commodities.html')

@app.route('/admin.html')
def admin_page(): return render_template('admin.html')

# ─── API — ADMIN ─────────────────────────────────────────────

@app.route('/api/admin/data')
def api_admin_data():
    if session.get('user_email') != 'admin@gmail.com':
        return jsonify({'ok': False, 'msg': 'Unauthorized'}), 401
    
    db = get_db()
    users = db.execute('SELECT id, name, email, plan, created_at, last_login FROM users ORDER BY id DESC').fetchall()
    reviews = db.execute('SELECT * FROM reviews ORDER BY id DESC').fetchall()
    watchlists = db.execute('SELECT * FROM watchlists ORDER BY id DESC').fetchall()
    terminal_history = db.execute('SELECT * FROM terminal_history ORDER BY id DESC').fetchall()
    db.close()
    
    return jsonify({
        'ok': True,
        'data': {
            'users': [dict(u) for u in users],
            'reviews': [dict(r) for r in reviews],
            'watchlists': [dict(w) for w in watchlists],
            'terminal_history': [dict(t) for t in terminal_history]
        }
    })

# ─── API — AUTH ──────────────────────────────────────────────

@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json()
    name  = data.get('name','').strip()
    email = data.get('email','').strip().lower()
    pw    = data.get('password','')
    plan  = data.get('plan','free')

    if not all([name, email, pw]):
        return jsonify({'ok': False, 'msg': 'All fields required'}), 400
    if len(pw) < 6:
        return jsonify({'ok': False, 'msg': 'Password too short'}), 400

    db = get_db()
    try:
        db.execute('INSERT INTO users (name,email,password_hash,plan) VALUES (?,?,?,?)',
                   (name, email, hash_pw(pw), plan))
        db.commit()
        user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        session['user_id']   = user['id']
        session['user_name'] = user['name']
        session['user_plan'] = user['plan']
        session['user_email']= user['email']
        return jsonify({'ok': True, 'user': {'name':user['name'], 'plan':user['plan'], 'email':user['email']}})
    except sqlite3.IntegrityError:
        return jsonify({'ok': False, 'msg': 'Email already registered'}), 409
    finally:
        db.close()

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data  = request.get_json()
    email = data.get('email','').strip().lower()
    pw    = data.get('password','')
    db    = get_db()
    user  = db.execute('SELECT * FROM users WHERE email=? AND password_hash=?', (email, hash_pw(pw))).fetchone()
    db.close()
    if not user:
        return jsonify({'ok': False, 'msg': 'Invalid credentials'}), 401
    session['user_id']   = user['id']
    session['user_name'] = user['name']
    session['user_plan'] = user['plan']
    session['user_email']= user['email']
    return jsonify({'ok': True, 'user': {'name':user['name'], 'plan':user['plan'], 'email':user['email']}})

@app.route('/api/auth/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'ok': True})

@app.route('/api/auth/me')
def api_me():
    if 'user_id' not in session:
        return jsonify({'ok': False}), 401
    return jsonify({'ok': True, 'user': {'name':session['user_name'], 'plan':session['user_plan'], 'email':session['user_email']}})

# ─── API — WATCHLIST ─────────────────────────────────────────

@app.route('/api/watchlist', methods=['GET','POST','DELETE'])
def api_watchlist():
    if 'user_id' not in session:
        return jsonify({'ok':False,'msg':'Not authenticated'}), 401
    uid = session['user_id']
    db = get_db()
    if request.method == 'GET':
        rows = db.execute('SELECT symbol FROM watchlists WHERE user_id=?', (uid,)).fetchall()
        db.close()
        return jsonify({'ok':True, 'symbols':[r['symbol'] for r in rows]})
    elif request.method == 'POST':
        sym = request.get_json().get('symbol','').upper()
        try:
            db.execute('INSERT INTO watchlists (user_id,symbol) VALUES (?,?)', (uid,sym))
            db.commit()
        except: pass
        db.close()
        return jsonify({'ok':True})
    elif request.method == 'DELETE':
        sym = request.get_json().get('symbol','').upper()
        db.execute('DELETE FROM watchlists WHERE user_id=? AND symbol=?', (uid,sym))
        db.commit()
        db.close()
        return jsonify({'ok':True})

# ─── API — REVIEWS ───────────────────────────────────────────

@app.route('/api/reviews', methods=['GET','POST'])
def api_reviews():
    db = get_db()
    if request.method == 'GET':
        rows = db.execute('SELECT * FROM reviews ORDER BY created_at DESC').fetchall()
        db.close()
        return jsonify({'ok':True, 'reviews':[dict(r) for r in rows]})
    elif request.method == 'POST':
        if 'user_id' not in session:
            return jsonify({'ok':False,'msg':'Login required'}), 401
        data = request.get_json()
        db.execute('INSERT INTO reviews (user_id,user_name,rating,text,plan) VALUES (?,?,?,?,?)',
                   (session['user_id'], session['user_name'], data.get('rating',5), data.get('text',''), session.get('user_plan','free')))
        db.commit()
        db.close()
        return jsonify({'ok':True})

# ─── API — TERMINAL HISTORY ──────────────────────────────────

@app.route('/api/terminal', methods=['POST'])
def api_terminal_log():
    if 'user_id' not in session:
        return jsonify({'ok':False}), 401
    data = request.get_json()
    db = get_db()
    db.execute('INSERT INTO terminal_history (user_id,command,output) VALUES (?,?,?)',
               (session['user_id'], data.get('command',''), data.get('output','')))
    db.commit()
    db.close()
    return jsonify({'ok':True})

# ─── API — MARKET DATA (simulated) ───────────────────────────

import random, math

@app.route('/api/market/indices')
def api_indices():
    indices = [
        {'name':'NIFTY 50',    'price':24856.40, 'change':0.84,  'up':True},
        {'name':'SENSEX',      'price':81543.22, 'change':0.76,  'up':True},
        {'name':'BANK NIFTY',  'price':53210.15, 'change':-0.32, 'up':False},
        {'name':'NIFTY IT',    'price':37842.60, 'change':1.24,  'up':True},
        {'name':'INDIA VIX',   'price':13.42,    'change':-6.1,  'up':False},
        {'name':'NIFTY MIDCAP','price':56712.30, 'change':1.32,  'up':True},
    ]
    # add small random noise
    for idx in indices:
        noise = random.uniform(-0.1, 0.1)
        idx['price'] = round(idx['price'] * (1 + noise/100), 2)
    return jsonify({'ok':True, 'data':indices})

@app.route('/api/market/chart/<symbol>')
def api_chart(symbol):
    period = request.args.get('period', '1M')
    days_map = {'1D':1, '1W':7, '1M':30, '3M':90, '1Y':365}
    days = days_map.get(period, 30)
    prices = []
    p = 24200.0
    for i in range(days * (24 if period == '1D' else 1)):
        p += p * 0.012 * (random.random() - 0.47)
        prices.append(round(p, 2))
    return jsonify({'ok':True, 'symbol':symbol, 'period':period, 'prices':prices})

# ─── STATIC HTML FALLBACKS ───────────────────────────────────

@app.route('/index.html')
def index_html(): return render_template('index.html')

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html'), 404

# ─── RUN ─────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    print("""
╔══════════════════════════════════════════╗
║  MarketLens — AI Equity Research Platform  ║
║  Academic Project — University Demo      ║
╠══════════════════════════════════════════╣
║  Starting server at: http://127.0.0.1:5001  ║
║                                          ║
║  Demo accounts:                          ║
║  free@marketlens.in / demo123              ║
║  pro@marketlens.in  / demo123              ║
║  max@marketlens.in  / demo123              ║
╚══════════════════════════════════════════╝
    """)
    app.run(debug=True, port=5001)
