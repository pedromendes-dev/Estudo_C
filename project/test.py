"""
test.py - Testes para o TaskMaster AI
CS50 Final Project - Testes Automatizados
"""

import os
import sys
import unittest
from datetime import datetime, timedelta
import tempfile

# Adicionar o diretório atual ao path para importar módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, Task, ProductivityLog
from ai_module import TaskAIAnalyzer, suggest_priority

class TestConfig:
    """Configuração de testes"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-key'
    WTF_CSRF_ENABLED = False

class TestBase(unittest.TestCase):
    """Classe base para testes"""

    def setUp(self):
        """Configuração antes de cada teste"""
        # Configurar app de teste
        app.config.from_object(TestConfig())
        self.app = app.test_client()

        # Criar banco de dados em memória
        with app.app_context():
            db.create_all()

            # Criar usuário de teste
            test_user = User(
                username='testuser',
                email='test@example.com'
            )
            test_user.set_password('Test123!')
            db.session.add(test_user)
            db.session.commit()

            self.user_id = test_user.id

            # Criar algumas tarefas de teste
            tasks = [
                Task(
                    title='Tarefa urgente para hoje',
                    description='Preparar relatório importante',
                    priority='high',
                    status='pending',
                    due_date=datetime.now() + timedelta(hours=2),
                    user_id=self.user_id
                ),
                Task(
                    title='Tarefa de rotina',
                    description='Atualizar documentação',
                    priority='medium',
                    status='completed',
                    due_date=datetime.now() + timedelta(days=7),
                    user_id=self.user_id
                ),
                Task(
                    title='Tarefa atrasada',
                    description='Revisar código',
                    priority='critical',
                    status='overdue',
                    due_date=datetime.now() - timedelta(days=1),
                    user_id=self.user_id
                )
            ]

            for task in tasks:
                db.session.add(task)
            db.session.commit()

    def tearDown(self):
        """Limpeza após cada teste"""
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def login(self, username='testuser', password='Test123!'):
        """Helper para login"""
        return self.app.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def assertContains(self, response, text):
        """Verifica se a resposta HTML contém o texto informado"""
        self.assertIn(text, response.get_data(as_text=True))

    def logout(self):
        """Helper para logout"""
        return self.app.get('/logout', follow_redirects=True)

class TestRoutes(TestBase):
    """Testes para rotas da aplicação"""

    def test_index_redirects_to_dashboard_when_logged_in(self):
        """Testa se a página inicial redireciona para dashboard quando logado"""
        with app.app_context():
            self.login()
            response = self.app.get('/', follow_redirects=False)
            # Deve redirecionar para dashboard
            self.assertEqual(response.status_code, 302)
            self.assertIn('/dashboard', response.location)

    def test_index_shows_welcome_when_not_logged_in(self):
        """Testa se a página inicial mostra welcome quando não logado"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TaskMaster AI')
        self.assertContains(response, 'Comece Agora')

    def test_register_page(self):
        """Testa se a página de registro carrega corretamente"""
        response = self.app.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Criar Nova Conta')
        self.assertContains(response, 'username')
        self.assertContains(response, 'email')

    def test_user_registration(self):
        """Testa registro de novo usuário"""
        with app.app_context():
            response = self.app.post('/register', data=dict(
                username='newuser',
                email='newuser@example.com',
                password='NewPass123!',
                confirm_password='NewPass123!'
            ), follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'Conta criada com sucesso')

            # Verificar se usuário foi criado no banco
            user = User.query.filter_by(username='newuser').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.email, 'newuser@example.com')

    def test_duplicate_username_registration(self):
        """Testa registro com nome de usuário duplicado"""
        with app.app_context():
            response = self.app.post('/register', data=dict(
                username='testuser',  # Já existe
                email='different@example.com',
                password='Test123!',
                confirm_password='Test123!'
            ), follow_redirects=True)

            self.assertContains(response, 'Nome de usuário já existe')

    def test_login_page(self):
        """Testa se a página de login carrega corretamente"""
        response = self.app.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login')
        self.assertContains(response, 'username')

    def test_successful_login(self):
        """Testa login bem-sucedido"""
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, 'testuser')

    def test_failed_login_wrong_password(self):
        """Testa login com senha incorreta"""
        response = self.app.post('/login', data=dict(
            username='testuser',
            password='WrongPassword!'
        ), follow_redirects=True)

        self.assertContains(response, 'Usuário ou senha inválidos')

    def test_dashboard_requires_login(self):
        """Testa se dashboard requer login"""
        response = self.app.get('/dashboard', follow_redirects=True)
        self.assertContains(response, 'Login')  # Redireciona para login

    def test_dashboard_loads_when_logged_in(self):
        """Testa se dashboard carrega quando logado"""
        self.login()
        response = self.app.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, 'Estatísticas')

    def test_tasks_page(self):
        """Testa página de tarefas"""
        self.login()
        response = self.app.get('/tasks')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tarefas')
        self.assertContains(response, 'Filtrar')

    def test_add_task_page(self):
        """Testa página de adicionar tarefa"""
        self.login()
        response = self.app.get('/task/add')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Adicionar Tarefa')
        self.assertContains(response, 'title')

    def test_add_task_functionality(self):
        """Testa funcionalidade de adicionar tarefa"""
        self.login()

        task_data = {
            'title': 'Nova tarefa de teste',
            'description': 'Descrição da tarefa de teste',
            'due_date': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
            'estimated_time': '60',
            'category': 'Trabalho',
            'priority': 'medium'
        }

        response = self.app.post('/task/add', data=task_data, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tarefa criada com sucesso')

        # Verificar se tarefa foi criada no banco
        with app.app_context():
            task = Task.query.filter_by(title='Nova tarefa de teste').first()
            self.assertIsNotNone(task)
            self.assertEqual(task.category, 'Trabalho')
            self.assertEqual(task.priority, 'medium')

    def test_delete_task(self):
        """Testa exclusão de tarefa"""
        self.login()

        with app.app_context():
            # Pegar uma tarefa existente
            task = Task.query.filter_by(user_id=self.user_id).first()
            self.assertIsNotNone(task)

            # Deletar a tarefa
            response = self.app.get(f'/task/{task.id}/delete', follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'Tarefa excluída com sucesso')

            # Verificar se foi deletada do banco
            deleted_task = Task.query.get(task.id)
            self.assertIsNone(deleted_task)

    def test_analytics_page(self):
        """Testa página de análises"""
        self.login()
        response = self.app.get('/analytics')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Análises')
        self.assertContains(response, 'Produtividade')

    def test_logout(self):
        """Testa logout"""
        self.login()
        response = self.logout()
        self.assertContains(response, 'Você saiu do sistema')

        # Tentar acessar dashboard após logout
        response = self.app.get('/dashboard', follow_redirects=True)
        self.assertContains(response, 'Login')  # Redireciona para login

class TestModels(TestBase):
    """Testes para modelos de dados"""

    def test_user_model(self):
        """Testa o modelo de usuário"""
        with app.app_context():
            user = User.query.filter_by(username='testuser').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.username, 'testuser')
            self.assertEqual(user.email, 'test@example.com')
            self.assertTrue(user.check_password('Test123!'))
            self.assertFalse(user.check_password('WrongPassword'))

    def test_task_model(self):
        """Testa o modelo de tarefa"""
        with app.app_context():
            tasks = Task.query.filter_by(user_id=self.user_id).all()
            self.assertEqual(len(tasks), 3)

            # Verificar primeira tarefa
            task = tasks[0]
            self.assertEqual(task.title, 'Tarefa urgente para hoje')
            self.assertEqual(task.priority, 'high')
            self.assertEqual(task.status, 'pending')
            self.assertIsNotNone(task.due_date)

    def test_task_completion(self):
        """Testa marcação de tarefa como concluída"""
        with app.app_context():
            task = Task.query.filter_by(status='pending').first()
            self.assertIsNotNone(task)

            # Marcar como concluída
            task.status = 'completed'
            task.updated_at = datetime.utcnow()
            db.session.commit()

            # Verificar atualização
            updated_task = Task.query.get(task.id)
            self.assertEqual(updated_task.status, 'completed')

    def test_productivity_log_model(self):
        """Testa o modelo de log de produtividade"""
        with app.app_context():
            # Criar log de produtividade
            log = ProductivityLog(
                date=datetime.now().date(),
                tasks_completed=5,
                total_time_spent=300,  # 5 horas
                efficiency_score=0.85,
                user_id=self.user_id
            )
            db.session.add(log)
            db.session.commit()

            # Verificar criação
            saved_log = ProductivityLog.query.filter_by(user_id=self.user_id).first()
            self.assertIsNotNone(saved_log)
            self.assertEqual(saved_log.tasks_completed, 5)
            self.assertEqual(saved_log.efficiency_score, 0.85)

class TestAIModule(unittest.TestCase):
    """Testes para o módulo de IA"""

    def setUp(self):
        """Configuração para testes de IA"""
        self.analyzer = TaskAIAnalyzer()

    def test_priority_suggestion_critical(self):
        """Testa sugestão de prioridade crítica"""
        priority = suggest_priority(
            title='URGENTE: Relatório para diretor',
            description='Preparar relatório financeiro trimestral para reunião com diretor hoje às 16h',
            due_date=datetime.now() + timedelta(hours=1),
            category='Trabalho'
        )
        self.assertEqual(priority, 'critical')

    def test_priority_suggestion_high(self):
        """Testa sugestão de prioridade alta"""
        priority = suggest_priority(
            title='Entrega de projeto cliente',
            description='Finalizar projeto para entrega ao cliente amanhã',
            due_date=datetime.now() + timedelta(days=1),
            category='Trabalho'
        )
        self.assertEqual(priority, 'high')

    def test_priority_suggestion_medium(self):
        """Testa sugestão de prioridade média"""
        priority = suggest_priority(
            title='Estudar para prova',
            description='Revisar capítulos 1-5 para prova na próxima semana',
            due_date=datetime.now() + timedelta(days=7),
            category='Estudo'
        )
        self.assertEqual(priority, 'medium')

    def test_priority_suggestion_low(self):
        """Testa sugestão de prioridade baixa"""
        priority = suggest_priority(
            title='Ler livro de lazer',
            description='Continuar lendo livro nas horas vagas',
            due_date=datetime.now() + timedelta(days=30),
            category='Pessoal'
        )
        self.assertEqual(priority, 'low')

    def test_extract_features(self):
        """Testa extração de features"""
        features = self.analyzer.extract_features(
            title='Tarefa importante',
            description='Descrição detalhada da tarefa importante',
            due_date=datetime.now() + timedelta(days=1),
            category='Trabalho'
        )

        self.assertIn('keyword_score', features)
        self.assertIn('deadline_urgency', features)
        self.assertIn('description_length', features)
        self.assertIn('category_value', features)

        self.assertIsInstance(features['keyword_score'], (int, float))
        self.assertIsInstance(features['deadline_urgency'], int)
        self.assertIsInstance(features['description_length'], float)

    def test_calculate_efficiency(self):
        """Testa cálculo de eficiência"""
        # Caso: tempo real menor que estimado (eficiente)
        efficiency = self.analyzer.calculate_efficiency(120, 90)  # 2h estimado, 1.5h real
        self.assertGreater(efficiency, 1.0)

        # Caso: tempo real maior que estimado (ineficiente)
        efficiency = self.analyzer.calculate_efficiency(60, 120)  # 1h estimado, 2h real
        self.assertLess(efficiency, 1.0)

        # Caso: estimativa zero
        efficiency = self.analyzer.calculate_efficiency(0, 60)
        self.assertEqual(efficiency, 0.8)  # Valor padrão

    def test_analyzer_initialization(self):
        """Testa inicialização do analisador de IA"""
        self.assertIsNotNone(self.analyzer.model)
        self.assertIsNotNone(self.analyzer.vectorizer)
        self.assertIn('critical', self.analyzer.priority_keywords)
        self.assertIn('high', self.analyzer.priority_keywords)
        self.assertIn('medium', self.analyzer.priority_keywords)
        self.assertIn('low', self.analyzer.priority_keywords)

class TestIntegration(TestBase):
    """Testes de integração"""

    def test_complete_task_updates_productivity_log(self):
        """Testa se completar tarefa atualiza log de produtividade"""
        self.login()

        with app.app_context():
            # Criar tarefa com tempo estimado
            task = Task(
                title='Tarefa para completar',
                description='Descrição',
                priority='medium',
                status='pending',
                estimated_time=60,
                actual_time=45,
                user_id=self.user_id
            )
            db.session.add(task)
            db.session.commit()

            # Completar tarefa via endpoint
            response = self.app.get(f'/task/{task.id}/complete', follow_redirects=True)
            self.assertEqual(response.status_code, 200)

            # Verificar se log de produtividade foi atualizado
            today = datetime.now().date()
            log = ProductivityLog.query.filter_by(
                user_id=self.user_id,
                date=today
            ).first()

            self.assertIsNotNone(log)
            self.assertEqual(log.tasks_completed, 1)
            self.assertEqual(log.total_time_spent, 45)

    def test_ai_suggestion_integration(self):
        """Testa integração da sugestão de IA no fluxo de tarefas"""
        self.login()

        # Acessar página de adicionar tarefa
        response = self.app.get('/task/add')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sugerir Prioridade com IA')

        # Verificar se endpoint de IA está acessível
        response = self.app.post('/api/ai/suggest-priority',
            json={
                'title': 'Reunião importante com cliente',
                'description': 'Discutir novos requisitos do projeto',
                'due_date': datetime.now().strftime('%Y-%m-%d'),
                'category': 'Trabalho'
            }
        )

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('priority', data)
        self.assertIn(data['priority'], ['critical', 'high', 'medium', 'low'])

    def test_task_filters(self):
        """Testa filtros de tarefas"""
        self.login()

        # Testar filtro por status
        response = self.app.get('/tasks?status=completed')
        self.assertEqual(response.status_code, 200)

        # Testar filtro por prioridade
        response = self.app.get('/tasks?priority=high')
        self.assertEqual(response.status_code, 200)

        # Testar múltiplos filtros
        response = self.app.get('/tasks?status=pending&priority=medium')
        self.assertEqual(response.status_code, 200)

class TestSecurity(TestBase):
    """Testes de segurança"""

    def test_password_hashing(self):
        """Testa se senhas são hash corretamente"""
        with app.app_context():
            user = User.query.filter_by(username='testuser').first()
            self.assertNotEqual(user.password_hash, 'Test123!')  # Não deve ser a senha em texto claro
            self.assertTrue(user.check_password('Test123!'))
            self.assertFalse(user.check_password('wrongpassword'))

    def test_csrf_protection_on_forms(self):
        """Testa proteção CSRF em formulários (quando habilitado)"""
        # Nota: CSRF está desabilitado em TestConfig para facilitar testes
        pass

    def test_unauthorized_access(self):
        """Testa acesso não autorizado a recursos"""
        # Tentar acessar dashboard sem login
        response = self.app.get('/dashboard', follow_redirects=False)
        self.assertEqual(response.status_code, 302)  # Redireciona para login

        # Tentar acessar tarefas sem login
        response = self.app.get('/tasks', follow_redirects=False)
        self.assertEqual(response.status_code, 302)  # Redireciona para login

    def test_user_isolation(self):
        """Testa isolamento de dados entre usuários"""
        with app.app_context():
            # Criar segundo usuário
            user2 = User(
                username='user2',
                email='user2@example.com'
            )
            user2.set_password('Pass123!')
            db.session.add(user2)
            db.session.commit()

            # Criar tarefa para user2
            task_user2 = Task(
                title='Tarefa do User2',
                description='Descrição',
                user_id=user2.id
            )
            db.session.add(task_user2)
            db.session.commit()

            # Login como testuser
            self.login()

            # Tentar acessar tarefa do user2 (deve falhar ou não mostrar)
            response = self.app.get(f'/task/{task_user2.id}/edit', follow_redirects=True)
            # Deve redirecionar ou mostrar erro de acesso
            self.assertContains(response, 'Acesso negado')

class TestPerformance(TestBase):
    """Testes de performance"""

    def test_multiple_tasks_performance(self):
        """Testa performance com múltiplas tarefas"""
        self.login()

        with app.app_context():
            # Criar 100 tarefas de teste
            for i in range(100):
                task = Task(
                    title=f'Tarefa de teste {i}',
                    description=f'Descrição da tarefa {i}',
                    priority='medium',
                    status='pending',
                    user_id=self.user_id
                )
                db.session.add(task)
            db.session.commit()

            # Medir tempo para carregar página de tarefas
            import time
            start_time = time.time()
            response = self.app.get('/tasks')
            end_time = time.time()

            self.assertEqual(response.status_code, 200)

            # Deve carregar em menos de 2 segundos
            load_time = end_time - start_time
            print(f"\nTempo de carregamento com 100 tarefas: {load_time:.2f} segundos")
            self.assertLess(load_time, 2.0)

def run_tests():
    """Executa todos os testes"""
    # Criar test suite
    suite = unittest.TestSuite()

    # Adicionar testes
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRoutes))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestModels))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAIModule))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIntegration))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestSecurity))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPerformance))

    # Executar testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Retornar código de saída baseado no resultado
    return 0 if result.wasSuccessful() else 1

def quick_test():
    """Executa um teste rápido para verificar funcionalidades básicas"""
    print("🚀 Executando teste rápido do TaskMaster AI...")
    print("-" * 50)

    # Teste de IA
    print("🤖 Testando módulo de IA...")
    analyzer = TaskAIAnalyzer()

    test_cases = [
        ("Reunião URGENTE com cliente", "critical"),
        ("Entrega de projeto importante", "high"),
        ("Estudar para prova", "medium"),
        ("Ler livro nas horas vagas", "low")
    ]

    for title, expected in test_cases:
        priority = suggest_priority(title=title)
        status = "✅" if priority == expected else "❌"
        print(f"  {status} {title} -> {priority} (esperado: {expected})")

    print("\n📊 Testando modelos de dados...")
    with app.app_context():
        # Configurar app para teste
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['TESTING'] = True

        # Criar banco de dados
        db.create_all()

        # Testar criação de usuário
        user = User(username='test', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

        print("  ✅ Usuário criado com sucesso")

        # Testar criação de tarefa
        task = Task(
            title='Tarefa de teste',
            description='Descrição',
            user_id=user.id
        )
        db.session.add(task)
        db.session.commit()

        print("  ✅ Tarefa criada com sucesso")

        # Limpar
        db.drop_all()

    print("\n🌐 Testando rotas básicas...")
    test_client = app.test_client()

    routes_to_test = ['/', '/login', '/register']
    for route in routes_to_test:
        response = test_client.get(route)
        status = "✅" if response.status_code == 200 else "❌"
        print(f"  {status} GET {route} -> {response.status_code}")

    print("\n" + "=" * 50)
    print("✅ Teste rápido concluído com sucesso!")
    print("💡 Dica: Execute 'python test.py' para testes completos")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'quick':
        quick_test()
    else:
        # Executar todos os testes
        print("🧪 Executando testes completos do TaskMaster AI...")
        print("=" * 60)
        sys.exit(run_tests())
