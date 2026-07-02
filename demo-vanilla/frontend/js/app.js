// AI-SSD demo Todo List（纯前端，localStorage 持久化）
// 来自 SDD 阶段 ④ impl 的实现

const STORAGE_KEY = 'ai_sdd_todo_list_v1';

let todos = [];
let currentFilter = 'all';

// ============ 数据层（对应 SDD 中的「localStorage 持久化」） ============

function loadTodos() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        todos = raw ? JSON.parse(raw) : [];
    } catch (e) {
        console.error('读取 localStorage 失败：', e);
        todos = [];
    }
}

function saveTodos() {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
    } catch (e) {
        console.error('写入 localStorage 失败：', e);
    }
}

// ============ 业务逻辑（对应 SDD 中的 4 个操作） ============

function addTodo(text) {
    const trimmed = (text || '').trim();
    if (!trimmed) {
        return { ok: false, msg: '内容不能为空' };
    }
    if (trimmed.length > 100) {
        return { ok: false, msg: '内容超过 100 字' };
    }
    todos.push({
        id: Date.now(),
        text: trimmed,
        done: false,
        createdAt: new Date().toISOString(),
    });
    saveTodos();
    return { ok: true, msg: '添加成功' };
}

function toggleTodo(id) {
    const t = todos.find(x => x.id === id);
    if (!t) return { ok: false, msg: '找不到待办' };
    t.done = !t.done;
    saveTodos();
    return { ok: true };
}

function deleteTodo(id) {
    const idx = todos.findIndex(x => x.id === id);
    if (idx === -1) return { ok: false, msg: '找不到待办' };
    todos.splice(idx, 1);
    saveTodos();
    return { ok: true };
}

function getFilteredTodos() {
    if (currentFilter === 'active') return todos.filter(t => !t.done);
    if (currentFilter === 'done')   return todos.filter(t => t.done);
    return todos;
}

// ============ UI 渲染 ============

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
}

function render() {
    const list = document.getElementById('todoList');
    const items = getFilteredTodos();
    const total = todos.length;
    const done = todos.filter(t => t.done).length;

    document.getElementById('counter').textContent =
        total === 0 ? '' : `${done} / ${total} 已完成`;

    if (items.length === 0) {
        list.innerHTML = `<div class="empty">${total === 0 ? '还没有待办，添加一个吧～' : '当前筛选下没有待办'}</div>`;
        return;
    }

    list.innerHTML = items.map(t => `
        <li class="todo-item" data-id="${t.id}">
            <input type="checkbox" ${t.done ? 'checked' : ''}>
            <span class="todo-text ${t.done ? 'done' : ''}">${escapeHtml(t.text)}</span>
            <button class="delete-btn">删除</button>
        </li>
    `).join('');
}

// ============ 事件绑定 ============

document.getElementById('addBtn').addEventListener('click', () => {
    const input = document.getElementById('todoInput');
    const result = addTodo(input.value);
    if (result.ok) {
        input.value = '';
        render();
    } else {
        alert(result.msg);
    }
});

document.getElementById('todoInput').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') document.getElementById('addBtn').click();
});

document.querySelectorAll('.filter').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.filter').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentFilter = btn.dataset.filter;
        render();
    });
});

document.getElementById('todoList').addEventListener('click', (e) => {
    const li = e.target.closest('.todo-item');
    if (!li) return;
    const id = Number(li.dataset.id);

    if (e.target.matches('input[type="checkbox"]')) {
        toggleTodo(id);
        render();
    } else if (e.target.matches('.delete-btn')) {
        if (confirm('确认删除？')) {
            deleteTodo(id);
            render();
        }
    }
});

// ============ 初始化 ============
loadTodos();
render();
console.log('✅ AI-SSD demo Todo List 启动，当前 ' + todos.length + ' 条待办');
