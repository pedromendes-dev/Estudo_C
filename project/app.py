"""
TaskMaster AI - Sistema Inteligente de Gerenciamento de Tarefas
CS50 Final Project - Harvard University
Autor: [Seu Nome]
GitHub: [Seu GitHub]
"""

import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from ai_module import suggest_priority, analyze_productivity, generate_insights

# Configuração do Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'taskmaster-ai-cs50-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicialização de extensões
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ==================== MODELOS ====================

class User(UserMixin, db.Model):
    """Modelo de Usuário"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamentos
    tasks = db.relationship('Task', backref='user', lazy=True)
    productivity_logs = db.relationship('ProductivityLog', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Task(db.Model):
    """Modelo de Tarefa"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    status = db.Column(db.String(20), default='pending')   # pending, in_progress, completed, overdue
    due_date = db.Column(db.DateTime)
    estimated_time = db.Column(db.Integer)  # em minutos
    actual_time = db.Column(db.Integer)     # em minutos
    category = db.Column(db.String(50))
    tags = db.Column(db.String(200))
    ai_suggested_priority = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Chaves estrangeiras
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class ProductivityLog(db.Model):
    """Log de Produtividade"""
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    tasks_completed = db.Column(db.Integer, default=0)
    total_time_spent = db.Column(db.Integer, default=0)  # em minutos
    efficiency_score = db.Column(db.Float, default=0.0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# ==================== ROTAS ====================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    """Página inicial"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de novo usuário"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        # Verificar se usuário já existe
        if User.query.filter_by(username=username).first():
            flash('Nome de usuário já existe!', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email já cadastrado!', 'error')
            return redirect(url_for('register'))

        # Criar novo usuário
        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash('Conta criada com sucesso! Faça login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login de usuário"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = 'remember' in request.form

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos!', 'error')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout de usuário"""
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal"""
    date_today = datetime.utcnow().date()

    # Estatísticas do usuário
    total_tasks = Task.query.filter_by(user_id=current_user.id).count()
    completed_tasks = Task.query.filter_by(user_id=current_user.id, status='completed').count()
    pending_tasks = Task.query.filter_by(user_id=current_user.id, status='pending').count()
    overdue_tasks = Task.query.filter_by(user_id=current_user.id, status='overdue').count()

    # Tarefas recentes
    recent_tasks = Task.query.filter_by(user_id=current_user.id)\
        .order_by(Task.created_at.desc()).limit(5).all()

    # Insights da IA
    insights = generate_insights(current_user.id)

    return render_template('dashboard.html',
                         date_today=date_today,
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         pending_tasks=pending_tasks,
                         overdue_tasks=overdue_tasks,
                         recent_tasks=recent_tasks,
                         insights=insights)

@app.route('/tasks')
@login_required
def tasks():
    """Lista de tarefas"""
    date_today = datetime.utcnow().date()
    filter_status = request.args.get('status', 'all')
    filter_priority = request.args.get('priority', 'all')

    query = Task.query.filter_by(user_id=current_user.id)

    if filter_status != 'all':
        query = query.filter_by(status=filter_status)
    if filter_priority != 'all':
        query = query.filter_by(priority=filter_priority)

    tasks_list = query.order_by(Task.due_date).all()

    return render_template('tasks.html',
                         date_today=date_today,
                         tasks=tasks_list,
                         filter_status=filter_status,
                         filter_priority=filter_priority)

@app.route('/task/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """Adicionar nova tarefa"""
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        due_date_str = request.form['due_date']
        estimated_time = request.form.get('estimated_time', 0)
        category = request.form.get('category', 'Geral')
        tags = request.form.get('tags', '')
        priority = request.form.get('priority', 'medium')

        # Converter data
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d') if due_date_str else None

        # Criar nova tarefa
        new_task = Task(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            estimated_time=int(estimated_time) if estimated_time else None,
            category=category,
            tags=tags,
            user_id=current_user.id
        )

        # Usar IA para sugerir prioridade
        ai_priority = suggest_priority(
            title=title,
            description=description,
            due_date=due_date,
            category=category
        )
        new_task.ai_suggested_priority = ai_priority

        db.session.add(new_task)
        db.session.commit()

        flash('Tarefa criada com sucesso!', 'success')
        return redirect(url_for('tasks'))

    return render_template('add_task.html')

@app.route('/task/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """Editar tarefa"""
    task = Task.query.get_or_404(task_id)

    # Verificar se tarefa pertence ao usuário
    if task.user_id != current_user.id:
        flash('Acesso negado!', 'error')
        return redirect(url_for('tasks'))

    if request.method == 'POST':
        task.title = request.form['title']
        task.description = request.form['description']
        task.priority = request.form['priority']
        task.status = request.form['status']

        due_date_str = request.form['due_date']
        task.due_date = datetime.strptime(due_date_str, '%Y-%m-%d') if due_date_str else None

        estimated_time = request.form.get('estimated_time')
        actual_time = request.form.get('actual_time')
        task.estimated_time = int(estimated_time) if estimated_time else None
        task.actual_time = int(actual_time) if actual_time else None
        task.category = request.form.get('category', 'Geral')
        task.tags = request.form.get('tags', '')

        db.session.commit()
        flash('Tarefa atualizada com sucesso!', 'success')
        return redirect(url_for('tasks'))

    return render_template('edit_task.html', task=task)

@app.route('/task/<int:task_id>/delete')
@login_required
def delete_task(task_id):
    """Excluir tarefa"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        flash('Acesso negado!', 'error')
        return redirect(url_for('tasks'))

    db.session.delete(task)
    db.session.commit()

    flash('Tarefa excluída com sucesso!', 'success')
    return redirect(url_for('tasks'))

@app.route('/task/<int:task_id>/complete')
@login_required
def complete_task(task_id):
    """Marcar tarefa como concluída"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        return jsonify({'error': 'Acesso negado'}), 403

    task.status = 'completed'
    task.updated_at = datetime.utcnow()

    # Registrar no log de produtividade
    today = datetime.utcnow().date()
    log = ProductivityLog.query.filter_by(
        user_id=current_user.id,
        date=today
    ).first()

    if not log:
        log = ProductivityLog(
            user_id=current_user.id,
            date=today,
            tasks_completed=0,
            total_time_spent=0
        )
        db.session.add(log)

    log.tasks_completed += 1
    if task.actual_time:
        log.total_time_spent += task.actual_time

    db.session.commit()

    return jsonify({'success': True})

@app.route('/api/ai/suggest-priority', methods=['POST'])
@login_required
def api_suggest_priority():
    """API para sugestão de prioridade por IA"""
    data = request.json
    due_date_val = data.get('due_date')
    parsed_due_date = None
    if due_date_val:
        try:
            parsed_due_date = datetime.fromisoformat(due_date_val)
        except (TypeError, ValueError):
            parsed_due_date = None

    priority = suggest_priority(
        title=data.get('title', ''),
        description=data.get('description', ''),
        due_date=parsed_due_date,
        category=data.get('category', '')
    )

    return jsonify({'priority': priority})

@app.route('/analytics')
@login_required
def analytics():
    """Análises e estatísticas"""
    # Dados para gráficos
    productivity_data = analyze_productivity(current_user.id)

    # Distribuição por categoria
    raw_tasks_by_category = db.session.query(
        Task.category,
        db.func.count(Task.id)
    ).filter_by(
        user_id=current_user.id
    ).group_by(Task.category).all()

    tasks_by_category = [
        {'category': category or 'Sem categoria', 'count': count}
        for category, count in raw_tasks_by_category
    ]

    # Tendências de produtividade
    logs = ProductivityLog.query.filter_by(
        user_id=current_user.id
    ).order_by(ProductivityLog.date.desc()).limit(30).all()

    dates = [log.date.strftime('%Y-%m-%d') for log in reversed(logs)]
    scores = [log.efficiency_score for log in reversed(logs)]

    return render_template('analytics.html',
                         productivity_data=productivity_data,
                         tasks_by_category=tasks_by_category,
                         dates=dates,
                         scores=scores)

# ==================== INICIALIZAÇÃO ====================

def create_tables():
    """Criar tabelas do banco de dados"""
    with app.app_context():
        db.create_all()
        print("✅ Banco de dados inicializado!")

if __name__ == '__main__':
    create_tables()
    app.run(debug=True, host='0.0.0.0', port=5000)
