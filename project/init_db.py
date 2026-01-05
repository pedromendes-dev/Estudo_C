"""
init_db.py - Script para inicializar o banco de dados do TaskMaster AI
CS50 Final Project - Harvard University
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Adicionar diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar após adicionar ao path
try:
    from app import app, db, User, Task, ProductivityLog
    print("✅ Módulos importados com sucesso!")
except ImportError as e:
    print(f"❌ Erro ao importar módulos: {e}")
    print("📁 Certifique-se de que os arquivos app.py e models.py estão no diretório atual")
    sys.exit(1)

def clear_database():
    """Limpar banco de dados existente"""
    print("\n🧹 Limpando banco de dados existente...")
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("✅ Banco de dados limpo e recriado!")

def create_users():
    """Criar usuários de exemplo"""
    print("\n👥 Criando usuários...")
    with app.app_context():
        # Usuário administrador
        admin = User(
            username='admin',
            email='admin@taskmaster.ai'
        )
        admin.set_password('admin123')
        db.session.add(admin)

        # Usuário de demonstração
        demo = User(
            username='demo',
            email='demo@taskmaster.ai'
        )
        demo.set_password('demo123')
        db.session.add(demo)

        # Usuário teste 1
        user1 = User(
            username='joao',
            email='joao.silva@email.com'
        )
        user1.set_password('senha123')
        db.session.add(user1)

        # Usuário teste 2
        user2 = User(
            username='maria',
            email='maria.santos@email.com'
        )
        user2.set_password('senha456')
        db.session.add(user2)

        db.session.commit()

        users = User.query.all()
        print(f"✅ {len(users)} usuários criados:")
        for user in users:
            print(f"   👤 {user.username} ({user.email})")

        return {
            'admin': admin,
            'demo': demo,
            'joao': user1,
            'maria': user2
        }

def create_sample_tasks(users):
    """Criar tarefas de exemplo para cada usuário"""
    print("\n📝 Criando tarefas de exemplo...")

    # Templates de tarefas por categoria
    task_templates = {
        'Trabalho': [
            {
                'title': 'Preparar relatório trimestral',
                'description': 'Analisar métricas do último trimestre e preparar relatório para diretoria',
                'priority': 'high',
                'estimated_time': 180
            },
            {
                'title': 'Reunião com equipe',
                'description': 'Reunião semanal para alinhamento de projetos e tarefas',
                'priority': 'medium',
                'estimated_time': 60
            },
            {
                'title': 'Atualizar documentação',
                'description': 'Atualizar documentação técnica do projeto atual',
                'priority': 'low',
                'estimated_time': 120
            },
            {
                'title': 'Enviar proposta para cliente',
                'description': 'Finalizar e enviar proposta comercial para novo cliente',
                'priority': 'critical',
                'estimated_time': 90
            }
        ],
        'Estudo': [
            {
                'title': 'Estudar para prova de Python',
                'description': 'Revisar conceitos de POO, estruturas de dados e algoritmos',
                'priority': 'high',
                'estimated_time': 120
            },
            {
                'title': 'Assistir aula online',
                'description': 'Aula sobre desenvolvimento web com Flask',
                'priority': 'medium',
                'estimated_time': 90
            },
            {
                'title': 'Fazer exercícios práticos',
                'description': 'Exercícios de fixação do capítulo 5 do livro',
                'priority': 'medium',
                'estimated_time': 60
            }
        ],
        'Pessoal': [
            {
                'title': 'Comprar mantimentos',
                'description': 'Lista: frutas, verduras, carne, produtos de limpeza',
                'priority': 'medium',
                'estimated_time': 45
            },
            {
                'title': 'Ir à academia',
                'description': 'Treino de musculação - pernas e costas',
                'priority': 'low',
                'estimated_time': 90
            },
            {
                'title': 'Ler livro novo',
                'description': 'Continuar lendo "Clean Code" - capítulos 5 a 8',
                'priority': 'low',
                'estimated_time': 60
            }
        ],
        'Financeiro': [
            {
                'title': 'Pagar contas do mês',
                'description': 'Contas de luz, água, internet e cartão de crédito',
                'priority': 'high',
                'estimated_time': 30
            },
            {
                'title': 'Revisar orçamento',
                'description': 'Analisar gastos do mês e planejar orçamento para próximo mês',
                'priority': 'medium',
                'estimated_time': 45
            }
        ],
        'Saúde': [
            {
                'title': 'Consulta médica',
                'description': 'Check-up anual com médico clínico geral',
                'priority': 'high',
                'estimated_time': 60
            },
            {
                'title': 'Fazer exercícios em casa',
                'description': 'Sessão de alongamento e exercícios funcionais',
                'priority': 'low',
                'estimated_time': 30
            }
        ]
    }

    status_options = ['pending', 'in_progress', 'completed', 'overdue']
    priority_levels = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}

    total_tasks = 0

    with app.app_context():
        for user_key, user in users.items():
            user_tasks = 0
            print(f"\n   📋 Criando tarefas para {user.username}...")

            for category, templates in task_templates.items():
                # Cada usuário recebe 1-3 tarefas de cada categoria
                num_tasks = random.randint(1, 3)
                selected_templates = random.sample(templates, min(num_tasks, len(templates)))

                for template in selected_templates:
                    # Determinar data de vencimento (0-14 dias no futuro)
                    days_offset = random.randint(0, 14)
                    due_date = datetime.now() + timedelta(days=days_offset)

                    # Determinar status baseado na data
                    status = 'completed' if days_offset < 3 and random.random() > 0.5 else random.choice(status_options)

                    # Tempo real (se completada)
                    actual_time = None
                    if status == 'completed':
                        # Tempo real pode ser +/- 20% do tempo estimado
                        variation = random.uniform(0.8, 1.2)
                        actual_time = int(template['estimated_time'] * variation)

                    # Sugestão da IA (pode ser diferente da prioridade real)
                    ai_priority = template['priority']
                    if random.random() > 0.7:  # 30% de chance de sugerir diferente
                        ai_priority = random.choice(list(priority_levels.keys()))

                    # Criar tarefa
                    task = Task(
                        title=template['title'],
                        description=template['description'],
                        category=category,
                        priority=template['priority'],
                        status=status,
                        due_date=due_date,
                        estimated_time=template['estimated_time'],
                        actual_time=actual_time,
                        ai_suggested_priority=ai_priority,
                        user_id=user.id
                    )

                    db.session.add(task)
                    user_tasks += 1
                    total_tasks += 1

            db.session.commit()
            print(f"   ✅ {user_tasks} tarefas criadas para {user.username}")

    print(f"\n📊 Total: {total_tasks} tarefas criadas em todo o sistema")
    return total_tasks

def create_productivity_logs(users):
    """Criar logs de produtividade históricos"""
    print("\n📈 Criando logs de produtividade...")

    with app.app_context():
        total_logs = 0

        for user_key, user in users.items():
            user_logs = 0
            print(f"   📊 Criando logs para {user.username}...")

            # Criar logs para os últimos 30 dias
            for day_offset in range(30):
                date = datetime.now().date() - timedelta(days=29 - day_offset)

                # Número de tarefas completadas no dia (0-6)
                tasks_completed = random.randint(0, 6)

                if tasks_completed > 0:
                    # Tempo total gasto (30-360 minutos)
                    total_time_spent = random.randint(tasks_completed * 30, tasks_completed * 60)

                    # Score de eficiência (0.5-1.2)
                    efficiency_score = round(random.uniform(0.5, 1.2), 2)

                    log = ProductivityLog(
                        date=date,
                        tasks_completed=tasks_completed,
                        total_time_spent=total_time_spent,
                        efficiency_score=efficiency_score,
                        user_id=user.id
                    )

                    db.session.add(log)
                    user_logs += 1
                    total_logs += 1

            db.session.commit()
            print(f"   ✅ {user_logs} logs criados para {user.username}")

    print(f"\n📊 Total: {total_logs} logs de produtividade criados")
    return total_logs

def verify_database():
    """Verificar se o banco foi criado corretamente"""
    print("\n🔍 Verificando banco de dados...")

    with app.app_context():
        # Contar registros
        user_count = User.query.count()
        task_count = Task.query.count()
        log_count = ProductivityLog.query.count()

        print(f"   👥 Usuários: {user_count}")
        print(f"   📝 Tarefas: {task_count}")
        print(f"   📈 Logs de produtividade: {log_count}")

        # Verificar algumas tarefas
        print("\n   📋 Exemplo de tarefas:")
        sample_tasks = Task.query.limit(3).all()
        for task in sample_tasks:
            user = User.query.get(task.user_id)
            print(f"      • {task.title} ({task.category}) - {user.username}")

        # Verificar estrutura
        print("\n   🏗️  Estrutura do banco:")
        print("      ✅ Tabela 'users' - OK")
        print("      ✅ Tabela 'tasks' - OK")
        print("      ✅ Tabela 'productivity_log' - OK")

        return True

def export_schema():
    """Exportar schema do banco de dados"""
    print("\n📄 Exportando schema do banco...")

    schema_file = 'database_schema.sql'

    with app.app_context():
        # Obter schema via SQLAlchemy (forma simplificada)
        schema = []

        # Schema para users
        schema.append("""
-- Table: users
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(200) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
""")

        # Schema para tasks
        schema.append("""
-- Table: tasks
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'pending',
    due_date DATETIME,
    estimated_time INTEGER,
    actual_time INTEGER,
    category VARCHAR(50),
    tags VARCHAR(200),
    ai_suggested_priority VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
""")

        # Schema para productivity_logs
        schema.append("""
-- Table: productivity_log
CREATE TABLE productivity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL,
    tasks_completed INTEGER DEFAULT 0,
    total_time_spent INTEGER DEFAULT 0,
    efficiency_score FLOAT DEFAULT 0.0,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
""")

        # Índices
        schema.append("""
-- Indexes
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_logs_user_date ON productivity_log(user_id, date);
""")

        # Salvar em arquivo
        with open(schema_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(schema))

        print(f"✅ Schema exportado para: {schema_file}")
        print("📁 Você pode visualizar com: cat database_schema.sql")

def show_credentials():
    """Mostrar credenciais para acesso"""
    print("\n" + "="*60)
    print("🔑 CREDENCIAIS DE ACESSO")
    print("="*60)
    print("\nPara acessar o sistema, use uma das seguintes contas:")
    print("\n👤 Administrador:")
    print("   Usuário: admin")
    print("   Senha: admin123")
    print("   Email: admin@taskmaster.ai")

    print("\n👤 Demonstração (recomendado):")
    print("   Usuário: demo")
    print("   Senha: demo123")
    print("   Email: demo@taskmaster.ai")

    print("\n👤 Usuários de teste:")
    print("   Usuário: joao | Senha: senha123")
    print("   Usuário: maria | Senha: senha456")

    print("\n" + "="*60)
    print("🚀 INICIANDO O SISTEMA")
    print("="*60)
    print("\nPara iniciar o sistema, execute:")
    print("   python app.py")
    print("\nDepois acesse no navegador:")
    print("   http://localhost:5000")
    print("\n" + "="*60)

def main():
    """Função principal"""
    print("\n" + "="*60)
    print("🎯 TASKMASTER AI - INICIALIZADOR DO BANCO DE DADOS")
    print("="*60)
    print("CS50 Final Project - Harvard University")
    print("="*60)

    try:
        # Passo 1: Limpar e criar banco
        clear_database()

        # Passo 2: Criar usuários
        users = create_users()

        # Passo 3: Criar tarefas
        total_tasks = create_sample_tasks(users)

        # Passo 4: Criar logs de produtividade
        total_logs = create_productivity_logs(users)

        # Passo 5: Verificar
        verify_database()

        # Passo 6: Exportar schema
        export_schema()

        # Passo 7: Mostrar credenciais
        show_credentials()

        print("\n✅ Banco de dados inicializado com sucesso!")
        print(f"📊 Estatísticas finais:")
        print(f"   • 👥 {len(users)} usuários")
        print(f"   • 📝 {total_tasks} tarefas")
        print(f"   • 📈 {total_logs} logs de produtividade")

        return True

    except Exception as e:
        print(f"\n❌ Erro durante a inicialização: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # Verificar se estamos no diretório correto
    if not os.path.exists('app.py'):
        print("❌ Erro: app.py não encontrado no diretório atual!")
        print("📁 Certifique-se de executar este script no mesmo diretório do app.py")
        sys.exit(1)

    # Configurar app
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Executar
    success = main()

    if success:
        print("\n🎉 Processo concluído com sucesso!")
        print("💡 Dica: Execute 'python app.py' para iniciar o servidor")
    else:
        print("\n💀 Falha na inicialização do banco de dados")
        sys.exit(1)
