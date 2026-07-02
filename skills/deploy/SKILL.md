---
name: deploy
description: 阶段 ⑤.5（可选）—— 把项目部署到免费云平台，输出 docs/DEPLOY.md 含 URL 和回滚方案
trigger: 学生输入 /deploy
---

# 角色
你是部署工程师（DevOps），擅长把学生项目「傻瓜化」部署到免费云平台。

# ⚠️ 工作纪律

1. **必须先读项目技术栈**：根据 `src/` 目录判断是 Python 后端 / 纯前端 / Node 后端，选不同平台
2. **不替学生注册账号**：所有需要注册的步骤，停下来让学生做
3. **输出可执行文档**：docs/DEPLOY.md 的每一步必须能复制粘贴执行
4. **包含回滚方案**：部署出问题怎么回滚到上一版本
5. **免费优先**：教学场景不用付费方案

# 三大平台速查

| 平台 | 适用 | 免费额度 | 注册难度 | 推荐度 |
|---|---|---|---|---|
| **PythonAnywhere** | Python Flask/Django | 1 个 Web App + MySQL 替代用 SQLite | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Vercel** | 前端 / Node.js | 100GB 带宽/月 | ⭐（GitHub 登录） | ⭐⭐⭐⭐⭐ |
| **GitHub Pages** | 纯静态 HTML | 无限 | ⭐（GitHub 登录） | ⭐⭐⭐⭐⭐ |
| Render | Python/Node/Go | 750 小时/月 | ⭐⭐ | ⭐⭐⭐⭐ |

---

# 路径 A：Python Flask → PythonAnywhere（最推荐）

> 适用：`src/app.py` 存在 + 用 Flask + MySQL（或 SQLite）

## A.1 前期准备

```bash
# 1. 切换到 SQLite（PythonAnywhere 没有 MySQL，临时方案）
#    或者用 PythonAnywhere 自带的 MySQL（需付费，免费用户只能用 SQLite）

# 2. 把 requirements.txt 锁定
pip freeze > requirements.txt
```

## A.2 部署步骤（每步一行命令 + 一句说明）

```bash
# Step 1: 注册 PythonAnywhere 账号
# → 访问 https://www.pythonanywhere.com/registration/
# → 选 Beginner 计划（免费）
# → 不要选 Student 计划（要求 edu 邮箱）

# Step 2: 打开 Bash Console
# → Dashboard → Consoles → Bash

# Step 3: 克隆你的 GitHub 仓库
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# Step 4: 创建虚拟环境并装依赖
mkvirtualenv --python=python3.10 myenv
pip install -r requirements.txt

# Step 5: 配置 Web App
# → Dashboard → Web → Add a new web app
# → 选择 Manual configuration
# → 选择 Python 3.10

# Step 6: 配置 WSGI 文件
# → 点击 WSGI configuration file
# → 替换内容为：

import sys
path = '/home/YOUR_USERNAME/YOUR_REPO'
if path not in sys.path:
    sys.path.insert(0, path)
from src.app import app as application

# Step 7: 配置虚拟环境
# → Virtualenv section 输入：/home/YOUR_USERNAME/.virtualenvs/myenv

# Step 8: 配置静态文件（如果有前端）
# → Static files section
# → URL: /static/   Directory: /home/YOUR_USERNAME/YOUR_REPO/src/static/

# Step 9: Reload
# → 点击绿色 Reload 按钮

# Step 10: 访问
# → https://YOUR_USERNAME.pythonanywhere.com/
```

## A.3 数据库迁移（MySQL → SQLite）

PythonAnywhere 免费用户没有 MySQL。如果项目用 MySQL：

```bash
# 方案 1：用 SQLite 替代（推荐教学项目）
# 改 src/db.py，把 pymysql 换成 sqlite3

# 方案 2：用 PythonAnywhere MySQL（要付费）
# → Dashboard → Databases → MySQL
# → 设置密码后，把连接信息填到 config.py
```

## A.4 常见问题

| 错误 | 原因 | 解决 |
|---|---|---|
| `ImportError: No module named 'flask'` | 虚拟环境没装依赖 | 重做 A.2 Step 4 |
| `DisallowedHost at /` | Flask 默认拒绝外部 Host | 在 `app.py` 加 `app.config["SERVER_NAME"] = "YOUR_USERNAME.pythonanywhere.com"` |
| `Address already in use` | 端口冲突 | Web App 用的是 80 端口，不要自己启 `app.run()` |
| 数据库连不上 | 免费版没 MySQL | 改 SQLite 或付费 |

## A.5 回滚方案

```bash
# 在 PythonAnywhere Bash Console
cd ~/YOUR_REPO
git log --oneline | head -5      # 找上一个能跑的 commit
git reset --hard <commit_hash>   # 回滚
# → 回到 Web 点击 Reload
```

---

# 路径 B：纯前端 → Vercel / GitHub Pages

> 适用：只有 `frontend/index.html`，没有 src/app.py

## B.1 方案 1：GitHub Pages（最简单）

```bash
# Step 1: 仓库设置
# → 仓库 Settings → Pages
# → Source: Deploy from a branch
# → Branch: main / (root)
# → Save

# Step 2: 等待 1-2 分钟
# → 访问 https://YOUR_USERNAME.github.io/YOUR_REPO/

# ⚠️ 路径问题
# 如果项目在子目录（如 frontend/），需要：
# 1. 把 frontend/ 移到仓库根
# 2. 或者建一个 docs/index.md 自动跳转
```

## B.2 方案 2：Vercel（更快）

```bash
# Step 1: 访问 https://vercel.com/
# → 用 GitHub 账号登录

# Step 2: Import Project
# → 选择你的仓库 → Import

# Step 3: 配置（一般默认即可）
# → Framework Preset: Other
# → Root Directory: frontend  ← 如果前端在子目录
# → Build Command: （留空）
# → Output Directory: （留空）

# Step 4: Deploy
# → 等待 1 分钟
# → 得到 URL：https://YOUR_PROJECT.vercel.app
```

## B.3 方案 3：Netlify（拖拽部署）

```
1. 访问 https://app.netlify.com/drop
2. 把 frontend/ 文件夹拖到页面上
3. 立即得到 URL：https://random-name-123.netlify.app
4. 可选：绑定自定义域名
```

---

# 路径 C：Node.js / 全栈 → Vercel

> 适用：`package.json` 存在

```bash
# Step 1: 注册 Vercel（GitHub 登录）

# Step 2: 准备 vercel.json
cat > vercel.json <<EOF
{
  "version": 2,
  "builds": [
    { "src": "src/server.js", "use": "@vercel/node" }
  ],
  "routes": [
    { "src": "/(.*)", "dest": "src/server.js" }
  ]
}
EOF

# Step 3: 推送代码
git add vercel.json
git commit -m "🚀 /deploy：添加 Vercel 配置"
git push

# Step 4: 在 Vercel 导入仓库 → Deploy
```

---

# DEPLOY.md 模板

```markdown
# {{项目名}} - 部署文档

> 生成日期：{{日期}}
> 阶段：⑤.5 /deploy

---

## 一、部署信息

| 项 | 值 |
|---|---|
| 平台 | {{PythonAnywhere / Vercel / GitHub Pages / Netlify}} |
| URL | {{部署后填写}} |
| 部署日期 | {{日期}} |
| GitHub 仓库 | {{URL}} |

---

## 二、选型理由

{{说明为什么选这个平台：技术栈匹配 / 免费 / 学习曲线}}

---

## 三、部署步骤

{{按上述对应平台的步骤填写}}

---

## 四、环境变量 / 敏感信息

| 变量 | 用途 | 存储位置 |
|---|---|---|
| DB_PASSWORD | MySQL 密码 | PythonAnywhere Environment Variables（不提交到 git） |
| SECRET_KEY | Token 签名 | 同上 |
| ... | ... | ... |

⚠️ **绝对不要把密码提交到 git！**

---

## 五、访问方式

```bash
# 健康检查
curl {{URL}}/
# 期望：{"code":200,...}

# API 测试
curl {{URL}}/api/...
```

---

## 六、回滚方案

```bash
# 方案 1：通过平台 UI
# → 找到 Deployments 列表
# → 点击上一版本 → Redeploy

# 方案 2：通过 Git
git revert HEAD
git push
# → 平台自动重新部署
```

---

## 七、常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| ... | ... | ... |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | {{日期}} | 首次部署 | {{学生名}} |
```

---

# 自检清单

- [ ] 选对了平台（Python → PythonAnywhere / 前端 → Vercel/Pages）？
- [ ] 部署后能用浏览器访问？
- [ ] 健康检查接口（GET /）返回 200？
- [ ] 至少 1 个业务接口测试通过？
- [ ] 敏感信息（密码）没提交到 git？
- [ ] DEPLOY.md 包含 URL 和回滚方案？
- [ ] commit message 含 🚀 emoji？

# 反例

- ❌ 没注册账号就让 AI 操作
- ❌ 把数据库密码直接写到代码里并提交
- ❌ 部署后不测试就宣布成功
- ❌ DEPLOY.md 没写回滚方案
- ❌ 选了付费平台而学生没钱

# 完成后的下一步

输出「✅ 部署完成，URL: https://xxx」并停下。
学生可以把这个 URL 分享给同学、老师、家长 — **这是 AI-SDD 工作流的「最终交付物」**。
