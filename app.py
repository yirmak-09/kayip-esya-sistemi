from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os
from werkzeug.utils import secure_filename
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)

# --- AYARLAR ---
app.config['SECRET_KEY'] = 'cok-gizli-anahtar' 
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Veritabanı Bilgileri
db_config = {
    'user': 'root',
    'password': '',      
    'host': 'localhost',
    'database': 'kayip_esya_db', 
    'raise_on_warnings': True
}

# --- LOGIN AYARLARI ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email

@login_manager.user_loader
def load_user(user_id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM kullanicilar WHERE id = %s", (user_id,))
        user_data = cursor.fetchone()
        conn.close()
        if user_data:
            return User(id=user_data['id'], username=user_data['username'], email=user_data['email'])
    except:
        pass
    return None

# --- ÖNBELLEK TEMİZLEME ---
@app.context_processor
def override_url_for():
    return dict(url_for=dated_url_for)

def dated_url_for(endpoint, **values):
    if endpoint == 'static':
        filename = values.get('filename', None)
        if filename:
            try:
                file_path = os.path.join(app.root_path, endpoint, filename)
                values['q'] = int(os.path.getmtime(file_path))
            except OSError:
                pass
    return url_for(endpoint, **values)


# ==========================================
#               SAYFALAR (ROTALAR)
# ==========================================

@app.route('/')
def anasayfa():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM bulunan_esyalar WHERE status = 'Available' ORDER BY found_date DESC")
        items = cursor.fetchall()
        conn.close()
        return render_template('index.html', items=items)
    except Exception as e:
        return f"Veritabanı Hatası: {e}"

# --- DETAY SAYFASI (DÜZELTİLDİ: item_id) ---
@app.route('/detay/<int:id>')
def detay(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # DİKKAT: Burada 'id' yerine 'item_id' kullanıyoruz!
        cursor.execute("SELECT * FROM bulunan_esyalar WHERE item_id = %s", (id,))
        item = cursor.fetchone()
        
        username = "Bilinmiyor"
        if item:
            cursor.execute("SELECT username FROM kullanicilar WHERE id = %s", (item['user_id'],))
            user_row = cursor.fetchone()
            if user_row:
                username = user_row['username']
            item['username'] = username
            
        conn.close()
        
        if item:
            return render_template('detail.html', item=item)
        else:
            return "Bu eşya veritabanında bulunamadı.", 404
            
    except Exception as e:
        return f"Detay Sayfası Hatası: {e}"

@app.route('/add', methods=['GET', 'POST'])
@login_required 
def ilan_ekle():
    if request.method == 'GET':
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM kategoriler")
        kategoriler = cursor.fetchall()
        conn.close()
        return render_template('add.html', categories=kategoriler)
    
    if request.method == 'POST':
        try:
            title = request.form['title']
            desc = request.form['description']
            cat = request.form['category']
            city = request.form['city']
            dist = request.form['district']
            image_url = ""
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = url_for('static', filename='uploads/' + filename)

            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            sql = "INSERT INTO bulunan_esyalar (user_id, title, description, category, city, district, image_url, status, found_date) VALUES (%s, %s, %s, %s, %s, %s, %s, 'Available', NOW())"
            cursor.execute(sql, (current_user.id, title, desc, cat, city, dist, image_url))
            conn.commit()
            conn.close()
            flash("İlan eklendi!", "success")
            return redirect('/')
        except Exception as e:
            flash(f"Hata: {e}", "danger")
            return redirect('/add')

@app.route('/ilanlarim')
@login_required
def ilanlarim():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM bulunan_esyalar WHERE user_id = %s ORDER BY found_date DESC", (current_user.id,))
    ilanlar = cursor.fetchall()
    conn.close()
    return render_template('ilanlarim.html', ilanlar=ilanlar)

# --- SİLME İŞLEMİ (DÜZELTİLDİ: item_id) ---
@app.route('/delete/<int:id>')
@login_required
def delete_ilan(id):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        
        # DİKKAT: id -> item_id oldu
        cursor.execute("SELECT * FROM bulunan_esyalar WHERE item_id = %s AND user_id = %s", (id, current_user.id))
        ilan = cursor.fetchone()
        
        if ilan:
            cursor.execute("DELETE FROM bulunan_esyalar WHERE item_id = %s", (id,))
            conn.commit()
            flash("İlan silindi.", "success")
        else:
            flash("Bu ilanı silmeye yetkiniz yok.", "danger")
            
        conn.close()
        return redirect(url_for('ilanlarim'))
        
    except Exception as e:
        return f"Silme Hatası: {e}"

# --- LOGIN / REGISTER ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM kullanicilar WHERE email = %s", (email,))
        user_data = cursor.fetchone()
        conn.close()
        if user_data and user_data['password'] == password:
            user_obj = User(id=user_data['id'], username=user_data['username'], email=user_data['email'])
            login_user(user_obj)
            return redirect(url_for('anasayfa'))
        else:
            flash("Hatalı giriş.", "danger")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO kullanicilar (username, email, password) VALUES (%s, %s, %s)", (username, email, password))
            conn.commit()
            conn.close()
            flash("Kayıt oldunuz.", "success")
            return redirect(url_for('login'))
        except:
            flash("Hata.", "danger")
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('anasayfa'))

if __name__ == '__main__':
    app.run(debug=True)