# todo-list-vanilla - 详细设计文档（SDD）

> 生成日期：2026-06-21
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl

---

## 一、模块清单

| ID | 文件 | 行数 | 职责 |
|---|---|---|---|
| M-001 | `frontend/index.html` | ~30 | 页面结构 |
| M-002 | `frontend/css/style.css` | ~110 | 样式 |
| M-003 | `frontend/js/app.js` | ~110 | 全部逻辑 |

---

## 二、M-003 关键函数签名

### 2.1 数据层

```javascript
function loadTodos(): void
// 1. 从 localStorage[STORAGE_KEY] 读取 JSON
// 2. 解析失败时 todos = []
// 3. 解析成功时 todos = 解析结果

function saveTodos(): void
// 1. JSON.stringify(todos)
// 2. localStorage.setItem(STORAGE_KEY, ...)
```

### 2.2 业务层

```javascript
function addTodo(text: string): { ok: boolean, msg: string }
// 1. trim(text)
// 2. 空 → 返回 {ok: false, msg: '内容不能为空'}
// 3. 长度 > 100 → 返回 {ok: false, msg: '内容超过 100 字'}
// 4. push 到 todos（含 id / text / done / createdAt）
// 5. saveTodos()
// 6. 返回 {ok: true, msg: '添加成功'}

function toggleTodo(id: number): { ok: boolean, msg?: string }
// 1. find(id)
// 2. 不存在 → {ok: false}
// 3. t.done = !t.done
// 4. saveTodos()

function deleteTodo(id: number): { ok: boolean, msg?: string }
// 1. findIndex(id)
// 2. 不存在 → {ok: false}
// 3. splice(idx, 1)
// 4. saveTodos()

function getFilteredTodos(): Todo[]
// 1. 根据 currentFilter 返回过滤后的 todos
```

### 2.3 UI 层

```javascript
function escapeHtml(str: string): string
// 用 textContent 防 XSS

function render(): void
// 1. 根据 currentFilter 拿到 items
// 2. items 为空 → 显示空状态文案
// 3. 否则 → list.innerHTML = items.map(...).join('')
```

---

## 三、边界条件

| 场景 | 期望 |
|---|---|
| 输入框为空按回车 | alert「内容不能为空」 |
| 输入 101 字符 | alert「内容超过 100 字」 |
| localStorage 被禁用 | 控制台报错，功能仍可临时用（刷新丢） |
| 文本含 `<script>` | escapeHtml 转义，不执行 |
| 删除按钮 | 二次确认后才删 |

---

## 四、UI 事件清单

| 元素 | 事件 | 处理 |
|---|---|---|
| `#addBtn` | click | 取输入框值，addTodo，成功则清空 |
| `#todoInput` | keypress=Enter | 模拟点击 addBtn |
| `.filter` | click | 切 active 状态 + 改 currentFilter + render |
| `#todoList` checkbox | change | toggleTodo + render |
| `#todoList` .delete-btn | click | confirm + deleteTodo + render |

---

## 五、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Lead |
