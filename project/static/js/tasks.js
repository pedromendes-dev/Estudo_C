// TaskMaster AI - Gerenciamento de Tarefas

document.addEventListener('DOMContentLoaded', function() {
    // Sistema de arrastar e soltar para prioridades
    initDragAndDrop();

    // Filtros avançados
    initAdvancedFilters();

    // Sistema de seleção em massa
    initBulkActions();

    // Editor de tarefas em linha
    initInlineEditor();

    // Sistema de lembretes
    initReminders();
});

// Sistema de arrastar e soltar
function initDragAndDrop() {
    const taskItems = document.querySelectorAll('.task-item[draggable="true"]');

    taskItems.forEach(item => {
        item.addEventListener('dragstart', handleDragStart);
        item.addEventListener('dragover', handleDragOver);
        item.addEventListener('drop', handleDrop);
        item.addEventListener('dragend', handleDragEnd);
    });

    let draggedItem = null;

    function handleDragStart(e) {
        draggedItem = this;
        this.style.opacity = '0.5';
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setData('text/html', this.innerHTML);
    }

    function handleDragOver(e) {
        if (e.preventDefault) {
            e.preventDefault();
        }
        e.dataTransfer.dropEffect = 'move';
        return false;
    }

    function handleDrop(e) {
        if (e.stopPropagation) {
            e.stopPropagation();
        }

        if (draggedItem !== this) {
            const taskList = this.parentNode;
            const items = Array.from(taskList.children);
            const fromIndex = items.indexOf(draggedItem);
            const toIndex = items.indexOf(this);

            // Reordenar no DOM
            if (fromIndex < toIndex) {
                taskList.insertBefore(draggedItem, this.nextSibling);
            } else {
                taskList.insertBefore(draggedItem, this);
            }

            // Atualizar prioridades no servidor
            updateTaskOrder();
        }

        return false;
    }

    function handleDragEnd() {
        this.style.opacity = '1';
        taskItems.forEach(item => {
            item.classList.remove('drag-over');
        });
    }

    async function updateTaskOrder() {
        const taskList = document.querySelector('.task-list');
        const tasks = Array.from(taskList.querySelectorAll('.task-item'));
        const orderData = tasks.map((item, index) => ({
            id: item.dataset.taskId,
            order: index + 1
        }));

        try {
            const response = await fetch('/api/tasks/reorder', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ order: orderData })
            });

            if (!response.ok) {
                throw new Error('Erro ao atualizar ordem');
            }

            showAlert('Ordem das tarefas atualizada!', 'success');
        } catch (error) {
            console.error('Erro:', error);
            showAlert('Erro ao salvar ordem das tarefas.', 'danger');
        }
    }
}

// Filtros avançados
function initAdvancedFilters() {
    const filterPanel = document.getElementById('advanced-filters');
    const filterToggle = document.getElementById('filter-toggle');

    if (filterToggle && filterPanel) {
        filterToggle.addEventListener('click', function() {
            filterPanel.classList.toggle('d-none');
            this.querySelector('i').classList.toggle('fa-chevron-down');
            this.querySelector('i').classList.toggle('fa-chevron-up');
        });
    }

    // Filtro por data
    const dateFilter = document.getElementById('date-filter');
    if (dateFilter) {
        dateFilter.addEventListener('change', function() {
            const filterValue = this.value;
            const taskItems = document.querySelectorAll('.task-item');

            taskItems.forEach(item => {
                const dueDate = item.dataset.dueDate;
                const createdDate = item.dataset.createdDate;

                let showItem = true;

                switch(filterValue) {
                    case 'today':
                        showItem = isToday(dueDate);
                        break;
                    case 'week':
                        showItem = isThisWeek(dueDate);
                        break;
                    case 'month':
                        showItem = isThisMonth(dueDate);
                        break;
                    case 'overdue':
                        showItem = isOverdue(dueDate);
                        break;
                }

                item.style.display = showItem ? 'flex' : 'none';
            });
        });
    }

    // Filtro por tempo estimado
    const timeFilter = document.getElementById('time-filter');
    if (timeFilter) {
        timeFilter.addEventListener('change', function() {
            const maxTime = parseInt(this.value);
            const taskItems = document.querySelectorAll('.task-item');

            taskItems.forEach(item => {
                const estimatedTime = parseInt(item.dataset.estimatedTime) || 0;

                if (maxTime === 0 || estimatedTime <= maxTime) {
                    item.style.display = 'flex';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    }

    // Helper functions para filtros de data
    function isToday(dateString) {
        if (!dateString) return false;
        const date = new Date(dateString);
        const today = new Date();
        return date.toDateString() === today.toDateString();
    }

    function isThisWeek(dateString) {
        if (!dateString) return false;
        const date = new Date(dateString);
        const today = new Date();
        const startOfWeek = new Date(today.setDate(today.getDate() - today.getDay()));
        const endOfWeek = new Date(startOfWeek);
        endOfWeek.setDate(endOfWeek.getDate() + 6);

        return date >= startOfWeek && date <= endOfWeek;
    }

    function isThisMonth(dateString) {
        if (!dateString) return false;
        const date = new Date(dateString);
        const today = new Date();
        return date.getMonth() === today.getMonth() &&
               date.getFullYear() === today.getFullYear();
    }

    function isOverdue(dateString) {
        if (!dateString) return false;
        const date = new Date(dateString);
        const today = new Date();
        return date < today;
    }
}

// Sistema de seleção em massa
function initBulkActions() {
    const selectAllCheckbox = document.getElementById('select-all');
    const taskCheckboxes = document.querySelectorAll('.task-checkbox input');
    const bulkActions = document.getElementById('bulk-actions');

    if (selectAllCheckbox) {
        selectAllCheckbox.addEventListener('change', function() {
            const isChecked = this.checked;
            taskCheckboxes.forEach(checkbox => {
                checkbox.checked = isChecked;
            });
            updateBulkActions();
        });
    }

    taskCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', updateBulkActions);
    });

    function updateBulkActions() {
        const checkedCount = document.querySelectorAll('.task-checkbox input:checked').length;

        if (checkedCount > 0) {
            bulkActions.classList.remove('d-none');
            document.getElementById('selected-count').textContent = checkedCount;
        } else {
            bulkActions.classList.add('d-none');
        }
    }

    // Ações em massa
    document.getElementById('bulk-complete')?.addEventListener('click', bulkComplete);
    document.getElementById('bulk-delete')?.addEventListener('click', bulkDelete);
    document.getElementById('bulk-priority')?.addEventListener('change', bulkChangePriority);

    async function bulkComplete() {
        const checkedBoxes = document.querySelectorAll('.task-checkbox input:checked');
        const taskIds = Array.from(checkedBoxes).map(box => box.value);

        try {
            const response = await fetch('/api/tasks/bulk-complete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ task_ids: taskIds })
            });

            if (response.ok) {
                showAlert(`${taskIds.length} tarefas marcadas como concluídas!`, 'success');
                location.reload();
            }
        } catch (error) {
            console.error('Erro:', error);
            showAlert('Erro ao completar tarefas.', 'danger');
        }
    }

    async function bulkDelete() {
        if (!confirm(`Tem certeza que deseja excluir as tarefas selecionadas?`)) {
            return;
        }

        const checkedBoxes = document.querySelectorAll('.task-checkbox input:checked');
        const taskIds = Array.from(checkedBoxes).map(box => box.value);

        try {
            const response = await fetch('/api/tasks/bulk-delete', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ task_ids: taskIds })
            });

            if (response.ok) {
                showAlert(`${taskIds.length} tarefas excluídas!`, 'success');
                location.reload();
            }
        } catch (error) {
            console.error('Erro:', error);
            showAlert('Erro ao excluir tarefas.', 'danger');
        }
    }

    async function bulkChangePriority(e) {
        const priority = e.target.value;
        const checkedBoxes = document.querySelectorAll('.task-checkbox input:checked');
        const taskIds = Array.from(checkedBoxes).map(box => box.value);

        try {
            const response = await fetch('/api/tasks/bulk-priority', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    task_ids: taskIds,
                    priority: priority
                })
            });

            if (response.ok) {
                showAlert(`Prioridade atualizada para ${taskIds.length} tarefas!`, 'success');
                location.reload();
            }
        } catch (error) {
            console.error('Erro:', error);
            showAlert('Erro ao atualizar prioridades.', 'danger');
        }
    }
}

// Editor de tarefas em linha
function initInlineEditor() {
    const taskItems = document.querySelectorAll('.task-item');

    taskItems.forEach(item => {
        const titleElement = item.querySelector('.task-title');
        const descriptionElement = item.querySelector('.task-description');

        if (titleElement) {
            titleElement.addEventListener('dblclick', () => {
                enableInlineEdit(titleElement, 'title');
            });
        }

        if (descriptionElement) {
            descriptionElement.addEventListener('dblclick', () => {
                enableInlineEdit(descriptionElement, 'description');
            });
        }
    });

    function enableInlineEdit(element, field) {
        const originalContent = element.textContent;
        const taskId = element.closest('.task-item').dataset.taskId;

        // Criar input de edição
        const input = document.createElement('input');
        input.type = 'text';
        input.value = originalContent;
        input.className = 'form-control form-control-sm';

        if (field === 'description') {
            input.type = 'textarea';
            input.rows = 3;
        }

        // Substituir elemento pelo input
        element.style.display = 'none';
        element.parentNode.insertBefore(input, element.nextSibling);
        input.focus();

        // Salvar ao pressionar Enter ou perder foco
        function saveEdit() {
            const newValue = input.value.trim();

            if (newValue !== originalContent) {
                updateTaskField(taskId, field, newValue)
                    .then(() => {
                        element.textContent = newValue;
                        showAlert(`${field === 'title' ? 'Título' : 'Descrição'} atualizado!`, 'success');
                    })
                    .catch(error => {
                        console.error('Erro:', error);
                        showAlert(`Erro ao atualizar ${field}.`, 'danger');
                    });
            }

            // Restaurar elemento original
            input.remove();
            element.style.display = '';
        }

        input.addEventListener('blur', saveEdit);
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                saveEdit();
            } else if (e.key === 'Escape') {
                input.remove();
                element.style.display = '';
            }
        });
    }

    async function updateTaskField(taskId, field, value) {
        const response = await fetch(`/api/task/${taskId}/update`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ field: field, value: value })
        });

        if (!response.ok) {
            throw new Error('Erro na atualização');
        }

        return response.json();
    }
}

// Sistema de lembretes
function initReminders() {
    // Verificar se há notificações do navegador disponíveis
    if ('Notification' in window) {
        if (Notification.permission === 'granted') {
            scheduleReminders();
        } else if (Notification.permission !== 'denied') {
            Notification.requestPermission().then(permission => {
                if (permission === 'granted') {
                    scheduleReminders();
                }
            });
        }
    }

    function scheduleReminders() {
        // Verificar tarefas próximas do prazo a cada 30 minutos
        setInterval(checkForReminders, 30 * 60 * 1000);
        checkForReminders(); // Verificar imediatamente
    }

    function checkForReminders() {
        const now = new Date();
        const taskElements = document.querySelectorAll('.task-item');

        taskElements.forEach(element => {
            const dueDate = new Date(element.dataset.dueDate);
            const timeDiff = dueDate - now;
            const hoursDiff = timeDiff / (1000 * 60 * 60);

            // Notificar se a tarefa vencer em menos de 24 horas
            if (hoursDiff > 0 && hoursDiff <= 24) {
                const title = element.querySelector('.task-title').textContent;
                showBrowserNotification(`Tarefa próxima do prazo: ${title}`, {
                    body: `Vence em ${Math.ceil(hoursDiff)} horas`,
                    icon: '/static/images/task-icon.png'
                });
            }
        });
    }

    function showBrowserNotification(title, options) {
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification(title, options);
        }
    }
}

// Exportar para funções globais
window.TasksManager = {
    initDragAndDrop: initDragAndDrop,
    initAdvancedFilters: initAdvancedFilters,
    initBulkActions: initBulkActions,
    initInlineEditor: initInlineEditor,
    initReminders: initReminders
};
