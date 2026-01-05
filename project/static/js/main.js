// TaskMaster AI - JavaScript Principal

document.addEventListener('DOMContentLoaded', function() {
    // Inicializar tooltips do Bootstrap
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Configurar data atual em campos de data
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        if (!input.value) {
            const today = new Date().toISOString().split('T')[0];
            input.value = today;
        }
    });

    // Auto-sugestão de prioridade por IA
    const prioritySuggestBtn = document.getElementById('ai-priority-suggest');
    if (prioritySuggestBtn) {
        prioritySuggestBtn.addEventListener('click', async function() {
            const title = document.getElementById('title').value;
            const description = document.getElementById('description').value;
            const dueDate = document.getElementById('due_date').value;
            const category = document.getElementById('category').value;

            if (!title) {
                showAlert('Digite pelo menos um título para a IA analisar.', 'warning');
                return;
            }

            // Mostrar loading
            this.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Analisando...';
            this.disabled = true;

            try {
                const response = await fetch('/api/ai/suggest-priority', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        title: title,
                        description: description,
                        due_date: dueDate,
                        category: category
                    })
                });

                const data = await response.json();

                if (data.priority) {
                    // Atualizar select de prioridade
                    const prioritySelect = document.getElementById('priority');
                    prioritySelect.value = data.priority;

                    // Mostrar badge visual
                    showPriorityBadge(data.priority);

                    showAlert(`IA sugeriu prioridade: ${data.priority}`, 'success');
                }
            } catch (error) {
                console.error('Erro ao obter sugestão de IA:', error);
                showAlert('Erro ao conectar com a IA. Tente novamente.', 'danger');
            } finally {
                // Restaurar botão
                this.innerHTML = '<i class="fas fa-robot"></i> Sugerir Prioridade com IA';
                this.disabled = false;
            }
        });
    }

    // Função para mostrar badge de prioridade
    function showPriorityBadge(priority) {
        const badgeContainer = document.getElementById('priority-badge-container');
        if (!badgeContainer) return;

        const priorityNames = {
            'critical': 'Crítica',
            'high': 'Alta',
            'medium': 'Média',
            'low': 'Baixa'
        };

        const priorityClasses = {
            'critical': 'bg-priority-critical',
            'high': 'bg-priority-high',
            'medium': 'bg-priority-medium',
            'low': 'bg-priority-low'
        };

        badgeContainer.innerHTML = `
            <span class="badge ${priorityClasses[priority]} fs-6">
                <i class="fas fa-bolt"></i> ${priorityNames[priority]}
            </span>
        `;
    }

    // Validação de formulário
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Confirmação para exclusões
    const deleteButtons = document.querySelectorAll('.btn-delete');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Tem certeza que deseja excluir esta tarefa?')) {
                e.preventDefault();
            }
        });
    });

    // Completa tarefa via AJAX
    const completeButtons = document.querySelectorAll('.btn-complete');
    completeButtons.forEach(button => {
        button.addEventListener('click', async function(e) {
            e.preventDefault();
            const taskId = this.dataset.taskId;

            try {
                const response = await fetch(`/task/${taskId}/complete`);
                const data = await response.json();

                if (data.success) {
                    // Atualizar interface
                    const taskItem = this.closest('.task-item');
                    taskItem.style.opacity = '0.5';
                    taskItem.style.textDecoration = 'line-through';

                    // Atualizar badge
                    const statusBadge = taskItem.querySelector('.status-badge');
                    if (statusBadge) {
                        statusBadge.className = 'badge bg-status-completed';
                        statusBadge.textContent = 'Concluída';
                    }

                    // Remover botão
                    this.remove();

                    showAlert('Tarefa marcada como concluída!', 'success');

                    // Atualizar contador no dashboard (se existir)
                    updateTaskCounters();
                }
            } catch (error) {
                console.error('Erro ao completar tarefa:', error);
                showAlert('Erro ao completar tarefa.', 'danger');
            }
        });
    });

    // Filtros de tarefas
    const statusFilter = document.getElementById('status-filter');
    const priorityFilter = document.getElementById('priority-filter');

    if (statusFilter) {
        statusFilter.addEventListener('change', function() {
            applyFilters();
        });
    }

    if (priorityFilter) {
        priorityFilter.addEventListener('change', function() {
            applyFilters();
        });
    }

    // Função para aplicar filtros
    function applyFilters() {
        const status = statusFilter ? statusFilter.value : 'all';
        const priority = priorityFilter ? priorityFilter.value : 'all';

        // Redirecionar com parâmetros de filtro
        window.location.href = `/tasks?status=${status}&priority=${priority}`;
    }

    // Sistema de notificações
    function checkForNotifications() {
        // Verificar tarefas próximas do prazo
        const now = new Date();
        const tasks = document.querySelectorAll('.task-due-date');

        tasks.forEach(taskElement => {
            const dueDate = new Date(taskElement.dataset.dueDate);
            const timeDiff = dueDate - now;
            const daysDiff = Math.ceil(timeDiff / (1000 * 60 * 60 * 24));

            if (daysDiff <= 1 && daysDiff >= 0) {
                taskElement.classList.add('text-warning', 'fw-bold');
                taskElement.innerHTML += ' <i class="fas fa-exclamation-circle"></i>';
            } else if (daysDiff < 0) {
                taskElement.classList.add('text-danger', 'fw-bold');
                taskElement.innerHTML += ' <i class="fas fa-exclamation-triangle"></i>';
            }
        });
    }

    // Executar verificação de notificações
    setTimeout(checkForNotifications, 1000);

    // Atualizar contadores de tarefas
    function updateTaskCounters() {
        const counterElements = document.querySelectorAll('[data-counter]');

        counterElements.forEach(element => {
            const counterType = element.dataset.counter;
            const currentValue = parseInt(element.textContent);

            // Animar contador
            animateCounter(element, currentValue, currentValue + 1);
        });
    }

    // Animação de contador
    function animateCounter(element, start, end) {
        let current = start;
        const increment = end > start ? 1 : -1;
        const stepTime = Math.abs(Math.floor(50 / (end - start)));

        const timer = setInterval(() => {
            current += increment;
            element.textContent = current;

            if (current === end) {
                clearInterval(timer);
            }
        }, stepTime);
    }

    // Sistema de busca em tempo real
    const searchInput = document.getElementById('task-search');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const taskItems = document.querySelectorAll('.task-item');

            taskItems.forEach(item => {
                const title = item.querySelector('.task-title').textContent.toLowerCase();
                const description = item.querySelector('.task-description')?.textContent.toLowerCase() || '';

                if (title.includes(searchTerm) || description.includes(searchTerm)) {
                    item.style.display = 'flex';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    }

    // Função utilitária para mostrar alertas
    window.showAlert = function(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = `
            top: 20px;
            right: 20px;
            z-index: 9999;
            min-width: 300px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        `;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(alertDiv);

        // Remover automaticamente após 5 segundos
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    };

    // Inicializar gráficos se Chart.js estiver disponível
    if (typeof Chart !== 'undefined') {
        initializeCharts();
    }

    // Configuração de tema claro/escuro
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        const currentTheme = localStorage.getItem('theme') || 'light';
        document.body.setAttribute('data-theme', currentTheme);

        themeToggle.addEventListener('click', function() {
            const newTheme = document.body.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
            document.body.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);

            // Atualizar ícone
            const icon = this.querySelector('i');
            icon.className = newTheme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
        });
    }
});

// Inicializar gráficos
function initializeCharts() {
    // Gráfico de produtividade
    const productivityCtx = document.getElementById('productivityChart');
    if (productivityCtx) {
        new Chart(productivityCtx, {
            type: 'line',
            data: {
                labels: ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'],
                datasets: [{
                    label: 'Tarefas Concluídas',
                    data: [12, 19, 8, 15, 22, 10, 7],
                    borderColor: '#4361ee',
                    backgroundColor: 'rgba(67, 97, 238, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Tarefas'
                        }
                    }
                }
            }
        });
    }

    // Gráfico de distribuição de tarefas
    const distributionCtx = document.getElementById('distributionChart');
    if (distributionCtx) {
        new Chart(distributionCtx, {
            type: 'doughnut',
            data: {
                labels: ['Trabalho', 'Estudo', 'Pessoal', 'Outros'],
                datasets: [{
                    data: [40, 25, 20, 15],
                    backgroundColor: [
                        '#4361ee',
                        '#4cc9f0',
                        '#7209b7',
                        '#f72585'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'right',
                    }
                }
            }
        });
    }
}

// Exportar funções para uso global
window.TaskMasterAI = {
    showAlert: window.showAlert,
    initializeCharts: initializeCharts
};
