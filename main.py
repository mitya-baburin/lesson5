from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'key17'
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class Notes(db.Model):    #Модель записи
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    subtitle = db.Column(db.String(255))
    text = db.Column(db.Text, nullable=False)

class User(db.Model):    #Модель пользователя
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

with app.app_context():
    db.create_all()

# Страница /home
@app.route('/home')
def home():
    return render_template('home.html')

#Страница /register
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            error = 'Данный логин уже занят'
        elif User.query.filter_by(email=email).first():
            error = 'Данный email уже зарегистрирован'
        else:
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            user = User(username=username, email=email, password=hashed_password)
            db.session.add(user)
            db.session.commit()
            return redirect(url_for('login'))
    return render_template('register.html', error=error)

#Страница /login
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect(url_for('personal'))
        else:
            error = 'Неверный логин или пароль'
    return render_template('login.html', error=error)

#Страница личного кабинета
@app.route('/personal')
def personal():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('personal.html', user=user)

#Выход
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('home'))

# Страница /
@app.route('/')
def index():
    return render_template('index.html')

# Страница дневника
@app.route('/diary', methods=['GET', 'POST'])
def diary():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        subtitle = request.form.get('subtitle')
        text = request.form['content']
        new_note = Notes(title=title, subtitle=subtitle, text=text)
        db.session.add(new_note)
        db.session.commit()
        return redirect(url_for('diary'))
    entries = Notes.query.all()
    return render_template('notes.html', entries=entries)

if __name__ == '__main__':
    app.run(debug=True)