"""
Models para o TaskMaster AI
Define a estrutura do banco de dados
"""

from datetime import datetime
from app import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    """Modelo de Usuário"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamentos
    tasks = db.relationship('Task', backref='user', lazy=True, cascade='all, delete-orphan')
    productivity_logs = db.relationship('ProductivityLog', backref='user', lazy=True, cascade='all, delete-orphan')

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

    # Chave estrangeira
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class ProductivityLog(db.Model):
    """Log de Produtividade"""
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    tasks_completed = db.Column(db.Integer, default=0)
    total_time_spent = db.Column(db.Integer, default=0)  # em minutos
    efficiency_score = db.Column(db.Float, default=0.0)

    # Chave estrangeira
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# Funções auxiliares para os modelos
def get_priority_color(priority):
    """Retorna cor CSS baseada na prioridade"""
    colors = {
        'critical': 'danger',
        'high': 'warning',
        'medium': 'info',
        'low': 'success'
    }
    return colors.get(priority, 'secondary')

def get_status_icon(status):
    """Retorna ícone baseado no status"""
    icons = {
        'pending': 'clock',
        'in_progress': 'sync-alt',
        'completed': 'check-circle',
        'overdue': 'exclamation-triangle'
    }
    return icons.get(status, 'question-circle')
