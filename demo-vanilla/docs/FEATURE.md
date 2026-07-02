# todo-list-vanilla - 功能解读文档

> 生成日期：2026-06-21
> 阶段：⑤ /retro
> 阅读对象：第一次接触这个项目的同学

---

## 〇、3 分钟跑起来

```bash
# 方式 1：双击
open frontend/index.html    # macOS

# 方式 2：本地服务器（更稳）
cd frontend
python -m http.server 8000
# → 浏览器打开 http://localhost:8000
```

---

## 一、用户故事 US-001（添加待办）

### 1.1 操作
1. 在输入框填文字
2. 点「添加」或按回车
3. 列表新增一行

### 1.2 代码位置
- `frontend/js/app.js` 的 `addTodo()` 函数
- `frontend/index.html` 的 `#addBtn` 和 `#todoInput`

### 1.3 内部流程
```
输入框 → trim → 校验（空 / 超长）→ push 到 todos 数组 → saveTodos → render
```

---

## 二、用户故事 US-002（切换完成）

### 2.1 操作
1. 点击某条待办的 checkbox
2. 文字加删除线 + 变灰
3. 再次点击，恢复正常

### 2.2 代码位置
- `frontend/js/app.js` 的 `toggleTodo()` 函数

---

## 三、用户故事 US-003（删除待办）

### 3.1 操作
1. 点击某条待办的「删除」按钮
2. 弹出浏览器原生 confirm 框
3. 点「确定」→ 删除；点「取消」→ 保留

### 3.2 代码位置
- `frontend/js/app.js` 的 `deleteTodo()` 函数

---

## 四、用户故事 US-004（状态筛选）

### 4.1 操作
1. 点击「全部」「未完成」「已完成」三个按钮中的任一个
2. 列表实时筛选
3. 右上角统计「X / Y 已完成」实时更新

---

## 五、核心函数解读

### 5.1 `addTodo(text)` —— 添加
- 校验空 + 长度
- push 到数组
- 持久化
- 返回 `{ok, msg}` 让 UI 决定是否 alert

### 5.2 `toggleTodo(id)` / `deleteTodo(id)` —— 修改
- 找元素 / splice
- 持久化
- UI 层负责 re-render

### 5.3 `saveTodos()` —— 持久化
- `JSON.stringify(todos)` 转字符串
- 写入 `localStorage[STORAGE_KEY]`

### 5.4 `escapeHtml(str)` —— 防 XSS
- 创建临时 div，用 textContent 转义
- 所有用户输入渲染前都过这层

### 5.5 `render()` —— UI 重绘
- 清空 ul
- 根据 currentFilter 拿 items
- map 成 `<li>` 字符串，innerHTML 一次性塞入

---

## 六、为什么用 localStorage？

| 优点 | 缺点 |
|---|---|
| 浏览器内置，零依赖 | 容量限制 5MB |
| 同步 API，逻辑简单 | 仅字符串，需手动 JSON 化 |
| 关闭浏览器数据仍在 | 隐私模式下不可用 |
| 同源所有页面共享 | 跨域无法共享 |

适合本场景：数据量小、无需服务端、用户单设备使用。

---

## 七、常见错误速查

| 错误 | 原因 | 解决 |
|---|---|---|
| 双击 HTML 没反应 | 浏览器拦截 file:// | 用 `python -m http.server` |
| 刷新数据丢失 | 浏览器禁用了 localStorage | 检查浏览器隐私设置 |
| 中文乱码 | 文件编码非 UTF-8 | VSCode 改编码 |
| 输入 `<script>` 弹窗 | escapeHtml 没生效 | 检查 `js/app.js` |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Writer |
