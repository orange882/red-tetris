# 红色方块 - 经典俄罗斯方块 Web 游戏

红色主题的 Web 端俄罗斯方块小游戏，支持用户注册登录、成绩保存和历史成绩查询。

## 环境要求

- Python 3.10+
- MySQL 8.0+（可选，默认使用 SQLite 无需安装）

## 安装步骤

```bash
# 1. 进入项目目录
cd red-tetris

# 2. 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate    # macOS/Linux

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据库（SQLite 模式，无需 MySQL）
python init_db_sqlite.py

# 5. 启动服务
cd src
python app.py
```

## 启动命令

```bash
cd src
python app.py
# → 监听 http://0.0.0.0:8080
# → 浏览器访问 http://127.0.0.1:8080/
```

## 测试账号

| 角色 | 用户名 | 密码 |
|---|---|---|
| 管理员 | admin | admin123 |

## 自测

```bash
# 先启动服务，再运行测试
python quick_test.py
```

## 切换到 MySQL

1. 修改 `src/config.py`：`DB_TYPE = "mysql"`，并填写 `DB_PASSWORD`
2. 执行 `mysql -uroot -p < init_db.sql`
3. 重启服务

## 操作说明

| 按键 | 功能 |
|---|---|
| ← → | 左右移动 |
| ↑ | 旋转 |
| ↓ | 软降 |
| 空格 | 硬降 |
| P | 暂停/继续 |

## 常见错误

| 错误信息 | 原因 | 解决 |
|---|---|---|
| `no such table: t_user` | 数据库未初始化 | 运行 `python init_db_sqlite.py` |
| `Address already in use` | 端口被占用 | 修改 config.py 中的 PORT |
| `Access denied for user` | MySQL 密码错误 | 检查 config.py 中的 DB_PASSWORD |