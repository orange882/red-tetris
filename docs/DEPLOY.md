# 红色方块 - 部署文档

> 生成日期：2026-07-02
> 阶段：⑤.5 /deploy

---

## 一、部署信息

| 项 | 值 |
|---|---|
| 平台 | PythonAnywhere（Beginner 免费计划） |
| URL | https://YOUR_USERNAME.pythonanywhere.com/ |
| 部署日期 | 2026-07-02 |
| GitHub 仓库 | https://github.com/YOUR_USERNAME/red-tetris |

---

## 二、选型理由

| 考量 | 说明 |
|---|---|
| 技术栈匹配 | Python Flask + SQLite，PythonAnywhere 原生支持 |
| 免费额度 | 1 个 Web App + SQLite，足够教学项目使用 |
| 学习曲线 | 只需 Git + Web 配置，无需 Docker / K8s |
| 无需信用卡 | Beginner 计划完全免费 |

---

## 三、前置条件

- [ ] 有一个 GitHub 账号
- [ ] 项目代码已推送到 GitHub 仓库
- [ ] 本地已测试通过（`python quick_test.py` 全部 PASS）

---

## 四、部署步骤

### Step 1：注册 PythonAnywhere 账号

1. 访问 https://www.pythonanywhere.com/registration/
2. 选 **Beginner** 计划（免费，不要选 Student 计划）
3. 填写用户名、邮箱、密码，完成注册
4. 登录后进入 Dashboard

### Step 2：推送代码到 GitHub

```powershell
cd f:\2026\ticket\AI-SDD-Workflow-Pack\red-tetris
git init
git add .
git commit -m "feat: 红色方块 v1.0"
git remote add origin https://github.com/YOUR_USERNAME/red-tetris.git
git push -u origin main
```

### Step 3：在 PythonAnywhere 克隆仓库

1. 打开 Dashboard → **Consoles** → **Bash**
2. 执行：

```bash
git clone https://github.com/YOUR_USERNAME/red-tetris.git
cd red-tetris
```

### Step 4：创建虚拟环境并安装依赖

```bash
mkvirtualenv --python=python3.10 myenv
pip install -r requirements.txt
```

> 如果 `requirements.txt` 不存在：
> ```bash
> pip install Flask flask-cors PyJWT bcrypt
> ```

### Step 5：初始化数据库

```bash
python init_db_sqlite.py
```

### Step 6：创建 Web App

1. Dashboard → **Web** → **Add a new web app**
2. 选择 **Manual configuration**
3. 选择 **Python 3.10**
4. 点击 **Next**

### Step 7：配置 WSGI 文件

1. 在 Web 页面点击 **WSGI configuration file** 链接
2. 替换全部内容为：

```python
import sys
import os

path = '/home/YOUR_USERNAME/red-tetris'
if path not in sys.path:
    sys.path.insert(0, path)

os.chdir(path)

from src.app import app as application
```

> ⚠️ 把 `YOUR_USERNAME` 替换为你的 PythonAnywhere 用户名！

3. 保存文件

### Step 8：配置虚拟环境路径

1. 回到 Web 页面
2. 在 **Virtualenv** 区域输入：`/home/YOUR_USERNAME/.virtualenvs/myenv`
3. 点击勾号保存

### Step 9：配置静态文件

| URL | Directory |
|---|---|
| `/static/` | `/home/YOUR_USERNAME/red-tetris/static/` |

### Step 10：配置环境变量

1. 在 Web 页面找到 **Environment variables**
2. 添加：`SECRET_KEY=your_random_secret_key_here`
3. 生成随机密钥：在 Bash 执行 `python -c "import secrets; print(secrets.token_hex(32))"`

### Step 11：Reload 并访问

1. 点击绿色 **Reload** 按钮
2. 访问 https://YOUR_USERNAME.pythonanywhere.com/

---

## 五、部署后验证

```bash
# 健康检查
curl https://YOUR_USERNAME.pythonanywhere.com/

# 注册测试
curl -X POST https://YOUR_USERNAME.pythonanywhere.com/api/user/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'

# 登录测试
curl -X POST https://YOUR_USERNAME.pythonanywhere.com/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"test123"}'
```

---

## 六、环境变量 / 敏感信息

| 变量 | 用途 | 存储位置 |
|---|---|---|
| SECRET_KEY | JWT Token 签名密钥 | PythonAnywhere Environment Variables |
| DB_TYPE | 数据库类型（固定 sqlite） | config.py（默认值） |
| DB_SQLITE_PATH | SQLite 文件路径 | config.py（默认值） |

⚠️ **绝对不要把密码提交到 git！**

---

## 七、回滚方案

### 方案 1：Git 回滚

```bash
cd ~/red-tetris
git log --oneline | head -5
git reset --hard <commit_hash>
# → Web 页面 Reload
```

### 方案 2：完全重新部署

```bash
cd ~
rm -rf red-tetris
git clone https://github.com/YOUR_USERNAME/red-tetris.git
cd red-tetris
pip install -r requirements.txt
python init_db_sqlite.py
# → Web 页面 Reload
```

---

## 八、常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| `ImportError: No module named 'flask'` | 虚拟环境没装依赖 | 重做 Step 4 |
| `FileNotFoundError: red_tetris.db` | 数据库路径不对 | 重做 Step 5 |
| `404 Not Found` | WSGI 路径配置错误 | 检查 Step 7 中的 YOUR_USERNAME |
| `500 Internal Server Error` | 代码报错 | 查看 Error log |
| 静态文件 404 | Static files 映射未配置 | 重做 Step 9 |

---

## 九、免费额度提醒

| 资源 | 免费额度 | 说明 |
|---|---|---|
| CPU 秒数 | 100 秒/天 | 超过后当天暂停，次日恢复 |
| 磁盘空间 | 512 MB | 足够教学项目 |
| Web App 数量 | 1 个 | 只能部署一个应用 |
| 数据库 | SQLite | 无 MySQL，需付费 |