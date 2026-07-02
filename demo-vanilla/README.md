# demo-vanilla —— 纯前端 Todo List（AI-SDD 非 Python 范例）

> 适用对象：**不会后端**的非专业开发者 / 想快速感受 AI-SDD 流程的学生
> 技术栈：**HTML + CSS + 原生 JavaScript + localStorage**（零依赖）

## 这是什么？

一个**完全跑在浏览器里**的 Todo List 应用。
- 不需要 Python
- 不需要 MySQL
- 不需要 Flask
- 不需要任何后端服务
- **只需要一个浏览器** + 双击 `index.html`

目的：让非后端背景的同学**5 分钟感受 AI-SDD 5 阶段工作流的完整闭环**。

---

## 3 分钟跑起来

### 方式 1：直接双击（最简单）
```bash
# macOS
open frontend/index.html

# Windows
start frontend/index.html

# Linux
xdg-open frontend/index.html
```

### 方式 2：用本地静态服务器（避免某些浏览器限制 localStorage）
```bash
# Python 自带的（无需装其他东西）
cd frontend
python -m http.server 8000
# → 浏览器打开 http://localhost:8000
```

---

## 5 阶段产物对照

| 阶段 | 文件 | 说明 |
|---|---|---|
| ① /prd | [docs/PRD.md](docs/PRD.md) | 1 条用户故事 + 4 个功能 |
| ② /hld | [docs/ARCH.md](docs/ARCH.md) | 单页应用 + localStorage |
| ③ /sdd | [docs/SDD.md](docs/SDD.md) | 函数签名 + 伪代码 |
| ③ /sdd | [docs/TEST.md](docs/TEST.md) | 4 个手动测试 + 自动化 |
| ④ /impl | [frontend/](frontend/) | 完整可运行代码 |
| ⑤ /retro | [docs/OVERVIEW.md](docs/OVERVIEW.md) | 架构复盘 |
| ⑤ /retro | [docs/FEATURE.md](docs/FEATURE.md) | 功能解读 |

---

## 功能

- ✅ 添加待办（带长度校验）
- ✅ 标记完成/未完成（checkbox）
- ✅ 删除待办（带二次确认）
- ✅ 筛选（全部/未完成/已完成）
- ✅ 统计（X / Y 已完成）
- ✅ 数据持久化（关闭浏览器再打开还在）

---

## 项目结构

```
demo-vanilla/
├── frontend/
│   ├── index.html       ← 页面骨架
│   ├── css/style.css    ← 苹果风样式
│   └── js/app.js        ← 全部逻辑（约 110 行）
├── docs/
│   ├── PRD.md
│   ├── ARCH.md
│   ├── SDD.md
│   ├── TEST.md
│   ├── OVERVIEW.md
│   └── FEATURE.md
└── README.md
```

---

## 与其他 demo 对比

| | demo-vanilla | demo-hello | demo-campus-sms |
|---|---|---|---|
| 技术栈 | HTML+JS | Flask+MySQL | Flask+MySQL |
| 后端依赖 | ❌ 无 | ✅ Python + MySQL | ✅ Python + MySQL |
| 代码行数 | ~150 行 | 30 行 | ~700 行 |
| 学习门槛 | ⭐ | ⭐⭐ | ⭐⭐⭐ |
| 适合谁 | 任何人 | 初学者 | 有基础的学生 |

**学习路径建议**：
1. 先跑 demo-vanilla 感受 AI-SDD 流程（无后端门槛）
2. 再跑 demo-hello 学习 Flask + MySQL 最小项目
3. 最后跑 demo-campus-sms 做完整业务项目

---

## 常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| 双击 index.html 没反应 | 浏览器拦截 | 改用 `python -m http.server` |
| 添加后刷新就没了 | 浏览器禁用了 localStorage | 检查浏览器隐私设置 |
| 中文输入乱码 | 文件编码错 | VSCode 改文件编码为 UTF-8 |
| 样式不生效 | 路径错 | 确保 `css/` `js/` 目录在 `index.html` 同级 |

---

## 下一步

1. 跟着 06 讲义的「5 阶段流程」，用 AI 改造本项目：
   - 加截止日期
   - 加优先级标签
   - 加分类标签
2. 把 localStorage 换成 IndexedDB（更大容量）
3. 学 `demo-campus-sms` 看 5 阶段在有后端时怎么用
