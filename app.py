from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
import os
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # غيرها للأمان في الإنتاج
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db():
    conn = sqlite3.connect('gold.db')
    conn.row_factory = sqlite3.Row
    return conn

# إنشاء جدول لتخزين سعر الأونصة، سعر الغرام (عيار 18)، والصورة
with get_db() as conn:
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS gold_price (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ounce_price REAL NOT NULL,
            gram_18_price REAL NOT NULL,
            image_path TEXT
        )
    ''')
    conn.commit()

@app.route('/')
def index():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute('SELECT ounce_price, gram_18_price, image_path FROM gold_price ORDER BY id DESC LIMIT 1')
        data = cur.fetchone()
    ounce_price = data['ounce_price'] if data else 0
    gram_18_price = data['gram_18_price'] if data else 0
    image = data['image_path'] if data else ''
    return render_template('index.html', ounce_price=ounce_price, gram_18_price=gram_18_price, image=image)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # حساب واحد فقط لتسجيل الدخول (يجب تغييره في الإنتاج لأمان أعلى)
        if username == '1' and password == '1':
            session['logged_in'] = True
            flash('تم تسجيل الدخول بنجاح!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيح!', 'danger')
    return render_template('login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            ounce_price = float(request.form['ounce_price'])
            gram_18_price = float(request.form['gram_18_price'])
            image_path = ''
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    image_path = 'uploads/' + filename
            with get_db() as conn:
                cur = conn.cursor()
                cur.execute('INSERT INTO gold_price (ounce_price, gram_18_price, image_path) VALUES (?, ?, ?)', 
                           (ounce_price, gram_18_price, image_path))
                conn.commit()
            flash('تم تحديث الأسعار بنجاح!', 'success')
        except ValueError:
            flash('يرجى إدخال أسعار صحيحة!', 'danger')
        return redirect(url_for('admin'))
    
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute('SELECT ounce_price, gram_18_price, image_path FROM gold_price ORDER BY id DESC LIMIT 1')
        data = cur.fetchone()
    current_ounce_price = data['ounce_price'] if data else 0
    current_gram_18_price = data['gram_18_price'] if data else 0
    current_image = data['image_path'] if data else ''
    return render_template('admin.html', current_ounce_price=current_ounce_price, 
                          current_gram_18_price=current_gram_18_price, current_image=current_image)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('تم تسجيل الخروج!', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)