# demo-hello —— 30 行代码的极简 AI-SDD 范例

> 配套讲义：`教学文档/06_AI辅助SDD五阶段工作流.md` 的「〇、5 分钟跑起来 Demo」入门版
> 适用对象：第一次接触 AI-SDD 工作流的学生、非专业开发者

## 这是什么？
**整个项目只有 1 个 API**：访问 `/api/hello` 一次，数据库计数器 +1 并返回。

目的：让你**先看到流程跑通**的样子，再去学复杂的 `demo-campus-sms`。

## 5 分钟跑起来

```bash
# 1. 装依赖
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 启动 MySQL
brew services start mysql    # macOS
# sudo systemctl start mysql # Linux

# 3. 编辑 src/app.py，把 DB_CONFIG["password"] 改成你的 MySQL 密码

# 4. 初始化数据库（只需一行）
mysql -uroot -p < init_db.sql

# 5. 启动服务
cd src && python app.py
# → 看到 "Running on http://0.0.0.0:5000"

# 6. 测试
# 浏览器访问 http://127.0.0.1:5000/ 看到欢迎页
# 浏览器访问 http://127.0.0.1:5000/api/hello 看到计数器

# 7. 跑自动测试（新终端）
python quick_test.py
# → "🎉 全部通过！"
```

## 5 阶段产物对照

| 阶段 | 文件 | 内容长度 | 说明 |
|---|---|---|---|
| ① /prd | [docs/PRD.md](docs/PRD.md) | ~50 行 | 1 条用户故事 + 1 个功能 |
| ② /hld | [docs/ARCH.md](docs/ARCH.md) | ~80 行 | 1 个接口 + 1 张表 |
| ③ /sdd | [docs/SDD.md](docs/SDD.md) | ~100 行 | 接口签名 + 中文伪代码 |
| ③ /sdd | [docs/TEST.md](docs/TEST.md) | ~60 行 | 3 个测试用例 |
| ④ /impl | [src/app.py](src/app.py) | **30 行** | 真正可跑的代码 |
| ⑤ /retro | [docs/OVERVIEW.md](docs/OVERVIEW.md) | ~80 行 | 架构复盘 |
| ⑤ /retro | [docs/FEATURE.md](docs/FEATURE.md) | ~100 行 | 功能解读 |

**对比 demo-campus-sms**：8 个 API → 1 个 API；5 张表 → 1 张表；700 行代码 → 30 行代码。

## 项目结构

```
demo-hello/
├── docs/
│   ├── PRD.md
│   ├── ARCH.md
│   ├── SDD.md
│   ├── TEST.md
│   ├── OVERVIEW.md
│   └── FEATURE.md
├── src/
│   └── app.py            ← 30 行核心代码
├── requirements.txt
├── init_db.sql
├── quick_test.py         ← 3 个测试用例
└── README.md             ← 本文件
```

## 学习路径建议

1. **第 1 次**：跑通 demo-hello，理解 5 阶段流程长什么样
2. **第 2 次**：照着 demo-hello 做一个**不同主题**的项目（如 hello-todo / hello-counter / hello-quote）
3. **第 3 次**：学 `demo-campus-sms`，把 5 阶段应用到 8 个 API 的真实项目
4. **第 4 次**：用 `demo-vanilla`（纯前端）理解 5 阶段不挑技术栈

## 常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | 未装依赖 | `pip install -r requirements.txt` |
| `pymysql.err.OperationalError: (1045, ...)` | MySQL 密码错 | 改 `src/app.py` 的 `DB_CONFIG["password"]` |
| `Unknown database 'hello_demo'` | 未建库 | `mysql -uroot -p < init_db.sql` |
| `visit_count` 不递增 | 浏览器缓存 | 加 `?t=<时间戳>` 或用 curl |
