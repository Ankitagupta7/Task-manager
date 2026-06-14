from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'taskmanager-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── MODELS ───────────────────────────────────────────────────────────────────

class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    tasks    = db.relationship('Task', backref='owner', lazy=True)

class Task(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status      = db.Column(db.Boolean, default=False)
    priority    = db.Column(db.String(20), default='medium')
    due_date    = db.Column(db.String(20), nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# ─── LOGIN REQUIRED DECORATOR ─────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip().lower()
        password = request.form['password']

        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(password)
        new_user  = User(username=username, email=email, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password']
        user     = User.query.filter_by(email=email).first()

        if not user:
            flash('No account found with this email. Please register first.', 'error')
        elif not check_password_hash(user.password, password):
            flash('Wrong password. Please try again.', 'error')
        else:
            session['user_id']   = user.id
            session['username']  = user.username
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    user   = User.query.get(session['user_id'])
    filter_status = request.args.get('filter', 'all')

    if filter_status == 'active':
        tasks = Task.query.filter_by(user_id=user.id, status=False).order_by(Task.created_at.desc()).all()
    elif filter_status == 'done':
        tasks = Task.query.filter_by(user_id=user.id, status=True).order_by(Task.created_at.desc()).all()
    else:
        tasks = Task.query.filter_by(user_id=user.id).order_by(Task.created_at.desc()).all()

    total    = Task.query.filter_by(user_id=user.id).count()
    done     = Task.query.filter_by(user_id=user.id, status=True).count()
    pending  = total - done

    return render_template('dashboard.html',
                           user=user,
                           tasks=tasks,
                           total=total,
                           done=done,
                           pending=pending,
                           filter_status=filter_status)


@app.route('/add_task', methods=['POST'])
@login_required
def add_task():
    title       = request.form['title'].strip()
    description = request.form.get('description', '').strip()
    priority    = request.form.get('priority', 'medium')
    due_date    = request.form.get('due_date', '')

    if not title:
        flash('Task title is required.', 'error')
        return redirect(url_for('dashboard'))

    task = Task(
        title=title,
        description=description,
        priority=priority,
        due_date=due_date if due_date else None,
        user_id=session['user_id']
    )
    db.session.add(task)
    db.session.commit()
    flash('Task added successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/edit_task/<int:task_id>', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)

    if task.user_id != session['user_id']:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        task.title       = request.form['title'].strip()
        task.description = request.form.get('description', '').strip()
        task.priority    = request.form.get('priority', 'medium')
        task.due_date    = request.form.get('due_date', '')
        db.session.commit()
        flash('Task updated!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('edit_task.html', task=task)


@app.route('/toggle_task/<int:task_id>')
@login_required
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id == session['user_id']:
        task.status = not task.status
        db.session.commit()
    return redirect(url_for('dashboard'))


@app.route('/delete_task/<int:task_id>')
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id == session['user_id']:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted.', 'success')
    return redirect(url_for('dashboard'))


# ─── INIT ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
