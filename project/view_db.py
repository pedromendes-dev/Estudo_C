"""
view_db.py - Visualizador do banco de dados TaskMaster AI
"""

import sqlite3
import json
from datetime import datetime
import sys

def print_header(title):
    """Imprime cabeçalho formatado"""
    print("\n" + "="*60)
    print(f"📊 {title}")
    print("="*60)

def view_database_summary(db_path='database.db'):
    """Visualizar resumo do banco de dados"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print_header("TASKMASTER AI - VISUALIZADOR DO BANCO DE DADOS")

        # 1. Ver tabelas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        print("\n📁 TABELAS NO BANCO:")
        for table in tables:
            table_name = table[0]

            # Contar registros
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]

            # Ver colunas
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()

            print(f"\n  📋 {table_name.upper()} ({count} registros)")
            print("  ├─ Colunas:")
            for col in columns:
                col_id, col_name, col_type, not_null, default_val, pk = col
                print(f"  │  • {col_name} ({col_type})")

        # 2. Estatísticas detalhadas
        print_header("ESTATÍSTICAS DETALHADAS")

        # Usuários
        print("\n👥 USUÁRIOS:")
        cursor.execute("SELECT id, username, email, created_at FROM users;")
        users = cursor.fetchall()
        for user in users:
            user_id, username, email, created_at = user
            print(f"  • {username} ({email}) - ID: {user_id}")

        # Tarefas por status
        print("\n📝 TAREFAS POR STATUS:")
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM tasks
            GROUP BY status
            ORDER BY count DESC;
        """)
        tasks_by_status = cursor.fetchall()
        for status, count in tasks_by_status:
            print(f"  • {status}: {count} tarefas")

        # Tarefas por prioridade
        print("\n🚨 TAREFAS POR PRIORIDADE:")
        cursor.execute("""
            SELECT priority, COUNT(*) as count
            FROM tasks
            GROUP BY priority
            ORDER BY
                CASE priority
                    WHEN 'critical' THEN 1
                    WHEN 'high' THEN 2
                    WHEN 'medium' THEN 3
                    WHEN 'low' THEN 4
                END;
        """)
        tasks_by_priority = cursor.fetchall()
        for priority, count in tasks_by_priority:
            print(f"  • {priority}: {count} tarefas")

        # Tarefas por categoria
        print("\n🏷️  TAREFAS POR CATEGORIA:")
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM tasks
            WHERE category IS NOT NULL
            GROUP BY category
            ORDER BY count DESC;
        """)
        tasks_by_category = cursor.fetchall()
        for category, count in tasks_by_category:
            print(f"  • {category}: {count} tarefas")

        # 3. Exemplos de dados
        print_header("EXEMPLOS DE DADOS")

        # Tarefas recentes
        print("\n📋 TAREFAS RECENTES (últimas 5):")
        cursor.execute("""
            SELECT t.id, t.title, t.status, t.priority, u.username, t.created_at
            FROM tasks t
            JOIN users u ON t.user_id = u.id
            ORDER BY t.created_at DESC
            LIMIT 5;
        """)
        recent_tasks = cursor.fetchall()
        for task in recent_tasks:
            task_id, title, status, priority, username, created_at = task
            created_str = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S').strftime('%d/%m %H:%M')
            print(f"  • [{task_id}] {title}")
            print(f"    👤 {username} | 🚨 {priority} | 📊 {status} | 📅 {created_str}")

        # Logs recentes
        print("\n📈 LOGS DE PRODUTIVIDADE (últimos 3 dias):")
        cursor.execute("""
            SELECT p.date, p.tasks_completed, p.total_time_spent, p.efficiency_score, u.username
            FROM productivity_log p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.date DESC
            LIMIT 5;
        """)
        recent_logs = cursor.fetchall()
        for log in recent_logs:
            date, tasks, time_spent, efficiency, username = log
            print(f"  • {date}: {username} completou {tasks} tarefas em {time_spent}min")
            print(f"    ⚡ Eficiência: {efficiency:.2f}")

        # 4. Informações do banco
        print_header("INFORMAÇÕES TÉCNICAS")

        # Tamanho do banco
        import os
        size_bytes = os.path.getsize(db_path)
        size_mb = size_bytes / (1024 * 1024)
        print(f"\n💾 Tamanho do arquivo: {size_mb:.2f} MB")

        # Data de modificação
        mtime = os.path.getmtime(db_path)
        mtime_str = datetime.fromtimestamp(mtime).strftime('%d/%m/%Y %H:%M:%S')
        print(f"📅 Última modificação: {mtime_str}")

        # Número total de registros
        total_records = 0
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]};")
            count = cursor.fetchone()[0]
            total_records += count

        print(f"📊 Total de registros: {total_records}")

        conn.close()

        print("\n" + "="*60)
        print("✅ Visualização concluída!")

    except sqlite3.Error as e:
        print(f"❌ Erro ao acessar o banco de dados: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"❌ Arquivo {db_path} não encontrado!")
        print("💡 Execute primeiro: python init_db.py")
        sys.exit(1)

def export_to_json(db_path='database.db', output_file='database_export.json'):
    """Exportar banco de dados para JSON"""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Obter todas as tabelas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        data = {
            'export_date': datetime.now().isoformat(),
            'tables': {}
        }

        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT * FROM {table_name};")
            rows = cursor.fetchall()

            # Converter rows para dicionários
            table_data = []
            for row in rows:
                table_data.append(dict(row))

            data['tables'][table_name] = table_data

        conn.close()

        # Salvar em JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        print(f"✅ Banco exportado para: {output_file}")
        print(f"📊 Estatísticas:")
        for table_name, table_data in data['tables'].items():
            print(f"   • {table_name}: {len(table_data)} registros")

    except Exception as e:
        print(f"❌ Erro ao exportar: {e}")

def interactive_shell(db_path='database.db'):
    """Shell interativo para consultar o banco"""
    import readline  # Para histórico de comandos

    print_header("SHELL INTERATIVA SQLITE")
    print("\n💡 Comandos disponíveis:")
    print("  .tables              - Listar todas as tabelas")
    print("  .schema <table>      - Ver estrutura de uma tabela")
    print("  .quit               - Sair")
    print("  <sql query>         - Executar consulta SQL")
    print("\n📝 Exemplos:")
    print("  SELECT * FROM users LIMIT 3;")
    print("  SELECT status, COUNT(*) FROM tasks GROUP BY status;")
    print("  .schema tasks")

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        while True:
            try:
                command = input("\nSQL> ").strip()

                if command.lower() in ['quit', 'exit', '.quit', '.exit']:
                    break
                elif command.lower() == '.tables':
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tables = cursor.fetchall()
                    for table in tables:
                        print(f"  {table[0]}")
                elif command.lower().startswith('.schema'):
                    parts = command.split()
                    if len(parts) > 1:
                        table_name = parts[1]
                        cursor.execute(f"PRAGMA table_info({table_name});")
                        columns = cursor.fetchall()
                        print(f"\nEstrutura da tabela '{table_name}':")
                        for col in columns:
                            col_id, col_name, col_type, not_null, default_val, pk = col
                            pk_str = " PRIMARY KEY" if pk else ""
                            not_null_str = " NOT NULL" if not_null else ""
                            default_str = f" DEFAULT {default_val}" if default_val else ""
                            print(f"  {col_name} {col_type}{not_null_str}{default_str}{pk_str}")
                    else:
                        print("❌ Uso: .schema <nome_da_tabela>")
                elif command:
                    # Executar consulta SQL
                    cursor.execute(command)

                    # Verificar se é uma consulta SELECT
                    if command.strip().upper().startswith('SELECT'):
                        rows = cursor.fetchall()
                        if rows:
                            # Obter nomes das colunas
                            column_names = [description[0] for description in cursor.description]

                            # Imprimir cabeçalho
                            print("\n" + " | ".join(column_names))
                            print("-" * (len(" | ".join(column_names)) + 10))

                            # Imprimir dados
                            for row in rows:
                                print(" | ".join(str(value) if value is not None else "NULL" for value in row))

                            print(f"\n✅ {len(rows)} linha(s) retornada(s)")
                        else:
                            print("ℹ️  Nenhum resultado encontrado")
                    else:
                        # Comando DML (INSERT, UPDATE, DELETE)
                        conn.commit()
                        print(f"✅ Comando executado. Linhas afetadas: {cursor.rowcount}")

            except sqlite3.Error as e:
                print(f"❌ Erro SQL: {e}")
            except KeyboardInterrupt:
                print("\n\n👋 Saindo...")
                break
            except Exception as e:
                print(f"❌ Erro: {e}")

        conn.close()
        print("✅ Conexão fechada")

    except FileNotFoundError:
        print(f"❌ Arquivo {db_path} não encontrado!")

def main():
    """Menu principal"""
    print_header("VISUALIZADOR DO BANCO TASKMASTER AI")

    print("\n🔧 Opções disponíveis:")
    print("  1. Ver resumo do banco")
    print("  2. Exportar para JSON")
    print("  3. Shell interativa SQL")
    print("  4. Sair")

    while True:
        try:
            choice = input("\nEscolha uma opção (1-4): ").strip()

            if choice == '1':
                view_database_summary()
            elif choice == '2':
                export_to_json()
            elif choice == '3':
                interactive_shell()
            elif choice == '4':
                print("\n👋 Até logo!")
                break
            else:
                print("❌ Opção inválida. Escolha 1-4")

        except KeyboardInterrupt:
            print("\n\n👋 Saindo...")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")

if __name__ == '__main__':
    # Verificar se o banco existe
    if not os.path.exists('database.db'):
        print("❌ database.db não encontrado!")
        print("💡 Execute primeiro: python init_db.py")

        # Perguntar se quer criar
        create = input("\nDeseja criar o banco agora? (s/n): ").strip().lower()
        if create == 's':
            # Executar init_db.py
            print("\n🔨 Criando banco de dados...")
            os.system('python init_db.py')
        else:
            sys.exit(1)

    main()
