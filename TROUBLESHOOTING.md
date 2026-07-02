# AI-SDD 工作流故障排查手册

> 适用：教师 / 学生 / 自学者
> 收录：30+ 常见故障，按现象分类
> 找不到你的问题？问 AI：「我在 /xxx 阶段遇到 [现象]，请帮我定位根因并给出解决方案」

---

## 一、TRAE 配置类（最常卡住的环节）

### 🔴 T-001：输入 `/prd` 无反应

**现象**：在 TRAE 对话框输入 `/prd` 后，AI 不按 Skill 行为回答，而是把它当普通文字

**根因**：Skill 未加载到 TRAE，或加载路径不对

**解决步骤**：
```
1. VSCode 左侧活动栏找到 TRAE 图标
2. 点击右上角 ⚙️ 设置
3. 找到「Custom Skills」或「Project Skills」
4. 确认列表中能看到 prd / hld / sdd / impl / retro 5 个
5. 如果没有，重新「+ Add Skill」选 .trae/skills/<name>/ 文件夹
6. 重启 VSCode
```

**降级方案**（如果 TRAE 不支持 Skill 文件夹）：
```
1. 打开 .trae/skills/prd/SKILL.md
2. 复制全部内容
3. 在 TRAE 对话框粘贴：
   「以下是项目规则，请遵守：[粘贴 SKILL.md 内容]
    现在开始 Stage ①：我的项目叫 XXX，业务是 YYY」
```

---

### 🔴 T-002：AI 不认识我的 Skill 名字

**现象**：AI 回复「我不认识 `/hdl`」（拼写错误）

**根因**：Skill 的 `name` 字段与调用命令不一致

**解决步骤**：
```bash
# 1. 检查 SKILL.md 第一行的 frontmatter
cat .trae/skills/hld/SKILL.md | head -5

# 应该看到：
# ---
# name: hld
# description: ...

# 2. 如果 name 字段拼错，改过来
# 3. 重新加载 Skill
```

---

### 🟡 T-003：Skill 加载了但 AI 不按 SKILL.md 模板输出

**现象**：AI 输出了，但格式与 SKILL.md 中「输出文件」一节不一致

**根因**：TRAE 的 Skill 触发可能不严格，或者 SKILL.md 描述不够强

**解决 Prompt**：
```
请严格按 .trae/skills/prd/SKILL.md 的「输出文件」一节输出 docs/PRD.md。
不要再讨论，直接生成。
```

---

### 🟡 T-004：TRAE 设置里找不到「Custom Skills」

**现象**：TRAE 版本太旧或菜单路径不同

**解决**：
```
1. VSCode → Ctrl+Shift+P → 输入「TRAE」看有什么命令
2. 或：VSCode 设置 → 搜索「TRAE」看支持哪些配置项
3. 升级 TRAE 插件到最新版
4. 实在不行，用降级方案（见 T-001）
```

---

## 二、AI 行为类（最影响流程纪律）

### 🔴 T-010：AI 跳过 /prd 直接写代码

**现象**：学生输入 `/prd 我想做 XX`，AI 直接给代码

**根因**：TRAE 没识别 Skill 触发，或者 prompt 没强调流程纪律

**解决 Prompt**（复制即用）：
```
你是 AI-SDD 工作流助手，必须严格按 5 阶段顺序执行。
当前是 Stage ① /prd，禁止输出任何代码或 SQL。
请先按 prd Skill 的「必问 5 个问题」反问学生。
```

---

### 🔴 T-011：AI 在 /impl 阶段加了 SDD 没有的接口

**现象**：`git diff` 发现代码里多了 `/api/user/change-password`，SDD 里没有

**根因**：AI 没遵守「严禁超纲」纪律

**解决 Prompt**：
```
我对照 docs/SDD.md 检查了你的代码，发现以下接口不在 SDD 范围内：
- /api/user/change-password
- /api/user/avatar

请立即：
1. 删除这两个接口及对应的所有代码
2. 如果 SDD 确实需要这些功能，先停下来告诉我，由我决定是否回 SDD 阶段补充
3. 重新执行 quick_test.py 并贴结果
```

---

### 🔴 T-012：AI 自测失败说「应该没问题」

**现象**：`quick_test.py` 报错，AI 没说原因就说「应该没问题」

**解决 Prompt**：
```
我看到 quick_test.py 报错了，但你说「应该没问题」。
请按以下步骤做：
1. 重新跑 quick_test.py 并贴完整输出（包括每个用例的 PASSED/FAILED）
2. 失败的用例：贴完整错误堆栈
3. 说明是哪个文件哪行导致的
4. 给出修复方案，等我确认再改
```

---

### 🔴 T-013：AI 跳过 /retro 直接说「完成」

**现象**：学生说「/retro」，AI 直接说「项目完成」，没生成 OVERVIEW.md 和 FEATURE.md

**解决 Prompt**：
```
请严格按 retro Skill 输出：
1. 写到 docs/OVERVIEW.md（架构复盘）
2. 写到 docs/FEATURE.md（功能解读）
3. 输出完成后告诉我「✅ 复盘完成」并停下
不要跳过这两个文件的生成。
```

---

### 🟡 T-014：AI 输出含代码块但没有 markdown 标记

**现象**：AI 输出「def hello(): ...」但没包在 ```python ... ``` 里，无法直接复制

**解决 Prompt**：
```
请把所有代码用 markdown 代码块包裹：
```python
def hello():
    return "hi"
```
重新输出完整的实现。
```

---

### 🟡 T-015：AI 一次输出太多内容，回答到一半被截断

**现象**：AI 输出到 1500 字就停了，后面内容缺失

**解决 Prompt**：
```
你的输出被截断了。请从「[粘贴上一段最后一句]」之后继续输出。
不需要重新生成前面的部分。
```

---

## 三、数据库类（最常见的 P0 级崩溃）

### 🔴 T-020：`pymysql.err.OperationalError: (2003, ...)`

**现象**：服务启动报错，连不上 MySQL

**根因**：MySQL 未启动 / 端口不对 / 防火墙

**解决**：
```bash
# macOS
brew services start mysql

# Linux
sudo systemctl start mysql

# Windows
net start mysql

# 检查端口
lsof -i :3306   # macOS/Linux
netstat -ano | findstr 3306   # Windows

# 如果端口被改：编辑 src/config.py 的 DB_PORT
```

---

### 🔴 T-021：`Access denied for user 'root'@'localhost'`

**现象**：连得上 MySQL，但密码错

**解决**：
```
1. 打开 src/config.py
2. 找到 DB_PASSWORD = "" 或 DB_PASSWORD = "xxx"
3. 改成你的 MySQL root 密码
4. 重启服务
```

---

### 🔴 T-022：`Unknown database 'xxx_demo'`

**现象**：数据库没建

**解决**：
```bash
mysql -uroot -p < init_db.sql

# 或手动建库
mysql -uroot -p
> CREATE DATABASE xxx_demo DEFAULT CHARSET utf8mb4;
> EXIT;
```

---

### 🔴 T-023：`pymysql.err.ProgrammingError: (1146, "Table 'xxx.users' doesn't exist")`

**现象**：表不存在

**根因**：建表 SQL 没执行，或数据库不对

**解决**：
```bash
# 1. 确认 init_db.sql 里的数据库名与 config.py 一致
# 2. 重新执行
mysql -uroot -p < init_db.sql

# 3. 验证
mysql -uroot -p -e "USE your_db; SHOW TABLES;"
```

---

### 🟡 T-024：`RuntimeError: 'cryptography' package is required`

**现象**：MySQL 8.x 用了 caching_sha2_password 认证，需要 cryptography 包

**解决**：
```bash
pip install cryptography
# 或
pip install -r requirements.txt  # 包含 cryptography
```

---

### 🟡 T-025：数据库连接数耗尽 `Too many connections`

**现象**：服务跑一会儿就报错

**根因**：代码没关闭数据库连接（违反纪律）

**解决 Prompt**：
```
请检查 src/db.py 和所有 api_*.py 文件，确保：
1. 每个使用 DB 的函数都有 try/finally conn.close()
2. 不能有「拿到 conn 但忘记关」的情况
3. 修复后重启服务并重试
```

---

## 四、Python 环境类

### 🔴 T-030：`ModuleNotFoundError: No module named 'flask'`

**解决**：
```bash
# 1. 确认虚拟环境激活
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# 2. 装依赖
pip install -r requirements.txt

# 3. 验证
python -c "import flask; print(flask.__version__)"
```

---

### 🔴 T-031：装依赖时 `Microsoft Visual C++ 14.0 is required`（Windows）

**根因**：bcrypt 等包需要 C 编译器

**解决**：
```
方案 1：换用 PyMySQL（已在 requirements.txt）
方案 2：安装 Visual Studio Build Tools
方案 3：用 WSL（推荐）
```

---

### 🟡 T-032：`pip install` 速度极慢

**解决**：
```bash
# 用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 五、Flask 服务类

### 🔴 T-040：`Address already in use`（端口被占用）

**现象**：启动服务时报错

**解决**：
```bash
# 找到占用进程
lsof -i :8080          # macOS/Linux
netstat -ano | findstr 8080  # Windows

# 杀掉
kill -9 <PID>          # macOS/Linux
taskkill /PID <PID> /F  # Windows

# 或改端口：编辑 config.py 的 PORT
```

---

### 🔴 T-041：改了代码 Flask 没自动重载

**解决**：
```
1. 确认 app.run(debug=True)
2. 重启服务：Ctrl+C 停止，再 python app.py
3. 杀掉所有残留 python 进程
```

---

### 🔴 T-042：接口返回 404

**现象**：curl 调接口报 404

**根因**：URL 拼错 / 路由未注册

**解决**：
```bash
# 列出所有注册的路由
curl http://127.0.0.1:8080/  # 心跳
# 应返回 {"code":200,...}

# 检查 app.py 中是否注册了对应 Blueprint
grep "register_blueprint" src/app.py
```

---

### 🔴 T-043：接口返回 401 但我有 Token

**现象**：携带 Token 调接口仍报 401

**根因**：服务重启了，内存 Token 清空 / Token 拼写错

**解决**：
```
1. 重新登录拿新 Token
2. 检查请求头拼写：
   -H "Authorization: Bearer $TOKEN"
   注意 Bearer 后有空格，$TOKEN 不能加引号
3. 检查 Token 是否过期（重启服务后所有 Token 失效）
```

---

## 六、Git 类

### 🟡 T-050：commit message 写错了想改

**解决**：
```bash
# 改最后一次 commit
git commit --amend -m "✅ 阶段① PRD 完成"

# 注意：只在没 push 时用
```

---

### 🟡 T-051：想撤销最后一次 commit（保留修改）

**解决**：
```bash
git reset --soft HEAD~1
# 修改还在，只是没 commit
```

---

### 🟡 T-052：误提交了 .venv 或 .pyc 文件

**解决**：
```bash
# 1. 编辑 .gitignore 加 .venv/ __pycache__/
# 2. 从 git 移除（不删本地文件）
git rm -r --cached .venv __pycache__
# 3. commit
git add .gitignore
git commit -m "chore: 忽略 .venv 和 __pycache__"
```

---

## 七、流程纪律类

### 🔴 T-060：学生跳过阶段，老师怎么发现？

**检查方法**：
```bash
# 看 git log 是否每阶段都 commit
git log --oneline

# 期望看到 5 个 commit：
# ✅ 阶段⑤ 复盘完成
# ✅ 阶段④ 实现完成
# ✅ 阶段③ SDD+TEST 完成
# ✅ 阶段② ARCH 完成
# ✅ 阶段① PRD 完成
```

**没看到怎么办**：教师巡查发现缺 commit，对应阶段记 0 分。

---

### 🟡 T-061：学生 AI 写得很好但 docs 内容是「无偏差」

**现象**：OVERVIEW.md 的「偏差清单」永远写「无偏差」，明显是敷衍

**教师处理**：
```
抽查方式：随机抽 5 个学生的 OVERVIEW.md，对比 SDD.md 看是否真的「无偏差」。
正常项目至少 2-3 处偏差（如未实现的边界、未做的扩展）。
如果某学生写「无偏差」，要求重新审视代码。
```

---

### 🟡 T-062：quick_test.py 写得敷衍

**现象**：测试用例只覆盖 1-2 个，全是「正常用例」，缺边界和异常

**处理**：
```
对照 docs/TEST.md 的覆盖率矩阵检查：
- 正常用例 ≥ 边界用例 ≥ 异常用例
- 每个接口至少 3 类用例
不符合的退回重写。
```

---

## 八、纯前端类（demo-vanilla）

### 🔴 T-070：双击 index.html 没反应

**根因**：浏览器拦截 `file://` 协议

**解决**：
```bash
# 用本地服务器
cd frontend
python -m http.server 8000
# → 浏览器打开 http://localhost:8000
```

---

### 🟡 T-071：刷新页面数据丢失

**根因**：浏览器禁用了 localStorage（隐私模式）

**解决**：
```
1. 退出隐私模式 / 无痕模式
2. 检查浏览器设置 → 隐私 → 不要阻止 localStorage
3. 用 http://localhost 而不是 file:// 测试
```

---

### 🟡 T-072：输入 `<script>` 真的弹窗了

**根因**：`escapeHtml()` 没生效或没用

**检查**：
```javascript
// js/app.js 中应该有：
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
}

// 所有插入 DOM 的内容都过这层
list.innerHTML = items.map(t => `
    <span>${escapeHtml(t.text)}</span>
`).join('');
```

---

## 九、AI 协作素养类

### 🟡 T-080：AI 输出看起来很专业但内容错误

**现象**：AI 生成了「专业」的 SQL，但语法错或表名错

**应对**：永远不要直接相信 AI 输出
```
1. AI 写的 SQL → 复制到 MySQL 客户端跑一遍
2. AI 写的 Python → 跑 quick_test.py
3. AI 写的配置 → 实际启动服务验证
4. AI 写的命令 → 先看 man 或 help 再执行
```

---

### 🟡 T-081：AI 反复给同一错误答案

**现象**：提示 AI 改 bug，改了 3 次还是同样的问题

**应对**：
```
1. 把「AI 改了什么」贴出来，对比你期望的
2. 把错误信息贴出来，问「请基于这个错误信息重新分析，不要重复之前的方案」
3. 如果第 5 次还错：放弃这轮 AI，自己改或问老师
```

---

### 🟡 T-082：AI 知识过时（API 已废弃）

**现象**：AI 建议用某个库，但该库已不维护

**应对**：
```
1. 问 AI：「这个库的最新版本是什么时候发布的？还有维护吗？」
2. 用 WebSearch 查：「XXX library 2026 status」
3. 实在不行换成主流替代（React → Vue、Tailwind → UnoCSS 等）
```

---

## 十、找不到问题？

### 终极排查流程

```bash
# 1. 看服务是否在跑
lsof -i :8080

# 2. 看 MySQL 是否在跑
brew services list | grep mysql

# 3. 看 Python 环境
which python
python --version
pip list | grep -i flask

# 4. 看 git 状态
git status
git log --oneline

# 5. 看 docs/ 是否齐全
ls docs/
# 应看到 PRD.md ARCH.md SDD.md TEST.md OVERVIEW.md FEATURE.md

# 6. 把上面的输出全部贴给 AI：
「我在 [阶段] 遇到 [现象]，以下是排查输出：[粘贴]
请基于这些信息定位根因并给出解决方案。」
```

---

## 附录：故障代码速查

| 错误码 | 含义 | 见 |
|---|---|---|
| 1045 | MySQL 密码错 | T-021 |
| 1049 | 数据库不存在 | T-022 |
| 1146 | 表不存在 | T-023 |
| 1062 | 唯一索引冲突 | 检查 init_db.sql 是否重跑 |
| 1064 | SQL 语法错 | 检查 AI 写的 SQL |
| 1452 | 外键约束失败 | 检查插入的 ID 是否存在 |
| 2003 | 连不上 MySQL | T-020 |
| 1040 | 连接数耗尽 | T-025 |

---

## 十一、部署类（PythonAnywhere/Vercel）

### 🔴 T-090：PythonAnywhere `DisallowedHost` 错误

**现象**：浏览器访问 URL 看到 `DisallowedHost at /`

**根因**：Flask 默认拒绝非本地 Host

**解决**：在 `src/app.py` 加：
```python
app.config["SERVER_NAME"] = "YOUR_USERNAME.pythonanywhere.com"
```

或者更安全的做法（推荐）：
```python
# 在配置文件中读取
import os
if os.environ.get("PA_USERNAME"):
    app.config["SERVER_NAME"] = f"{os.environ['PA_USERNAME']}.pythonanywhere.com"
```

---

### 🔴 T-091：PythonAnywhere `ImportError: No module named 'flask'`

**根因**：虚拟环境没装依赖

**解决**：
```bash
# 在 PythonAnywhere Bash Console
mkvirtualenv --python=python3.10 myenv
workon myenv
pip install -r requirements.txt

# 然后 Web → Virtualenv 填：
# /home/YOUR_USERNAME/.virtualenvs/myenv
```

---

### 🟡 T-092：Vercel 部署后 404

**根因**：Root Directory 配置错

**解决**：
```
Vercel Project Settings → General → Root Directory
→ 改为 frontend（如果前端在子目录）
→ Redeploy
```

---

### 🟡 T-093：Vercel 部署后环境变量丢失

**根因**：本地 .env 不会同步到 Vercel

**解决**：
```
Vercel Project → Settings → Environment Variables
→ 添加 KEY=VALUE
→ Redeploy
```

---

### 🟡 T-094：GitHub Pages 部署后样式丢失

**根因**：用了相对路径，但 GitHub Pages 在子路径

**解决**：改用绝对路径或 base href
```html
<head>
    <base href="/YOUR_REPO_NAME/">
</head>
```

或者更简单：把前端文件移到仓库根目录

---

### 🔴 T-095：部署后数据库数据丢失

**现象**：在 PythonAnywhere 测了几条数据，第二天没了

**根因**：免费用户用 SQLite 时，文件可能被回收

**解决**：
- 方案 1：付费 PythonAnywhere（不推荐教学场景）
- 方案 2：用 JSON 文件持久化（小型项目）
- 方案 3：换 Render 用 PostgreSQL（免费）

---

## 十二、团队协作类（Git Flow）

### 🔴 T-100：merge 冲突解决不了

**现象**：PR merge 时冲突，VSCode 高亮一大堆

**解决步骤**：
```bash
# 1. 拉取最新 main
git checkout feat/你的分支
git fetch origin
git merge origin/main

# 2. VSCode 会高亮冲突区
# <<<<<<< HEAD
# 你的代码
# =======
# 别人的代码
# >>>>>>> origin/main

# 3. 手动选择保留哪些（删掉 <<<<<<< ======= >>>>>>> 标记）

# 4. 提交
git add .
git commit -m "merge: 解决与 main 的冲突"
git push
```

**预防**：每次开工前先 `git pull origin main`，避免大量冲突。

---

### 🟡 T-101：commit message 写错想撤回

**撤回最后一次 commit（保留修改）**：
```bash
git reset --soft HEAD~1
# 文件还在，只是没 commit
```

**撤回最后一次 commit（不保留修改，慎用）**：
```bash
git reset --hard HEAD~1
# ⚠️ 改动全没了
```

**已经 push 了怎么办**：
```bash
git revert HEAD
git push
# 生成一个新 commit 撤销上一个，不改写历史
```

---

### 🟡 T-102：`.env` 文件被 commit 进 git 了

**现象**：发现 DB_PASSWORD 在 git 历史里

**立刻处理**：
```bash
# 1. 从 git 删除（但本地保留）
git rm --cached .env

# 2. 加到 .gitignore
echo ".env" >> .gitignore
git add .gitignore
git commit -m "chore: 忽略 .env"

# 3. ⚠️ 但密码已经在历史里！必须改密码
# 改数据库密码、改 Token 密钥等

# 4. 如果很敏感，考虑用 git filter-branch 清理历史（危险，慎用）
```

**预防**：
- 项目开始就建 `.gitignore`
- 用 `.env.example` 提交，`.env` 不提交

---

### 🟡 T-103：分支命名混乱

**现象**：分支叫 `test`、`fix`、`new`、`new2`……

**规范**：
```
feat/    新功能（如 feat/login）
fix/     修 bug（如 fix/sql-injection）
docs/    文档（如 docs/retro）
chore/   杂项（如 chore/update-deps）

示例：feat/prd-library、fix/security-review、docs/deploy-guide
```

---

## 十三、AI 协作陷阱类（高级）

### 🔴 T-110：AI 写完代码说「应该没问题」但跑不起来

**应对 Prompt**：
```
不要用「应该没问题」敷衍我。请：
1. 重新跑 python quick_test.py
2. 贴完整输出（包括每个用例的 PASSED/FAILED）
3. 如果有失败的，贴完整 traceback
4. 分析根因（不是症状）
5. 给出修复方案
6. 等我确认后再改代码
```

---

### 🔴 T-111：AI 反复给同一个错误答案

**现象**：连续 3 次回答都犯同样的错

**应对**：
```
我注意到你 3 次给的方案都类似但都不对。请：
1. 先停下来总结我之前给的所有反馈
2. 列出你尝试过的所有方案
3. 找出这些方案的共同假设是什么
4. 这个共同假设可能就是错误的根源
5. 提出一个完全不同的思路
```

如果第 3 次还错：放弃 AI 自己改。

---

### 🟡 T-112：AI 输出含 `<script>alert('xss')</script>` 真的执行了

**根因**：AI 写的代码没用 escapeHtml

**检查**：
```python
# 后端：直接返回字符串即可
return ok("欢迎", {"username": user.username})  # OK

# 前端：必须 escape
element.textContent = data.username  # 安全
element.innerHTML = data.username    # 不安全！
```

**永远不在前端用 innerHTML 拼接用户输入**。

---

### 🟡 T-113：AI 建议用过时的库版本

**现象**：AI 说「用 flask-jwt-extended>=4.5」，但实际最新版是 4.6

**应对**：
```bash
# 自己查最新版本
pip index versions flask-jwt-extended  # pip 21.2+
# 或访问 https://pypi.org/project/flask-jwt-extended/#history

# 让 AI 改用最新稳定版
"请用 [库名] 的最新稳定版，不要用过时的"
```

---

### 🟡 T-114：AI 给的命令在我的系统上跑不了

**常见情况**：
- AI 给 Linux 命令，但你是 macOS
- AI 给 macOS 命令，但你是 Windows
- AI 给 Python 3.11 语法，但你是 3.9

**应对 Prompt**：
```
我用的是 {{macOS / Windows / Linux}} + Python {{版本}}。
请给我能在该环境下跑的命令，不要用其他系统的命令。
```

---

### 🟡 T-115：AI 写的代码在 quick_test 通过但浏览器报错

**根因**：AI 只测了 API，没测前端集成

**应对**：
```
请补一个端到端测试：
1. 浏览器打开 http://127.0.0.1:8080/
2. 登录后跳转到主页
3. 点击「成绩列表」
4. 检查 Network 面板：是否调了 /api/score/list，状态码 200
5. 检查 Console：是否报错
把每步的结果贴出来。
```

---

## 十四、CLAUDE.md / Constitution 相关

### 🟡 T-120：constitution.md 改了之后 Skill 不生效

**根因**：TRAE 可能缓存了 constitution

**解决**：
```
1. 关闭所有 TRAE 对话
2. 重启 VSCode
3. 重新加载 Skill
4. 测试：输入 /prd 看 AI 是否遵守新 constitution
```

---

### 🟡 T-121：跨项目 constitution 冲突

**现象**：项目 A 的 constitution 影响了项目 B

**解决**：
- Constitution 应该**项目级**（每个项目根目录一份）
- `.trae/constitution.md` 是**工作流级**（共享）
- 项目级叫 `rules.md`（已建模板）

---

## 十五、找不到问题？

### 终极排查流程

```bash
# 1. 看服务是否在跑
lsof -i :8080

# 2. 看 MySQL 是否在跑
brew services list | grep mysql

# 3. 看 Python 环境
which python
python --version
pip list | grep -i flask

# 4. 看 git 状态
git status
git log --oneline

# 5. 看 docs/ 是否齐全
ls docs/
# 应看到 PRD.md ARCH.md SDD.md TEST.md REVIEW.md OVERVIEW.md FEATURE.md DEPLOY.md

# 6. 把上面的输出全部贴给 AI：
「我在 [阶段] 遇到 [现象]，以下是排查输出：[粘贴]
请基于这些信息定位根因并给出解决方案。」
```

---

## 十六、案例集（真实踩坑记录）

> 这部分是「前人栽树，后人乘凉」的踩坑集。每条都是真实发生过的问题。

### 案例 1：AI 把 admin 密码写进 git

**事故**：学生让 AI 实现登录功能，AI 把 admin 默认密码 123456 直接 hardcode 到 init_db.sql 并 commit。
**修复**：删除 hardcode，从 .env 读取默认值。
**教训**：密码等敏感信息绝不进 git，用 .env + .gitignore。

### 案例 2：连续 5 次让 AI 改同一个 bug

**事故**：SQL 报错"Unknown column 'xxx'"，学生让 AI 改，AI 改了 5 次还是同一错误。
**根因**：表 schema 和 SQL 不一致，AI 没意识到要看 schema。
**修复**：学生自己查 schema，发现列名是 `user_name` 不是 `username`，手动改 SQL。
**教训**：AI 多次改不对，停下来自己看根因。

### 案例 3：部署到 PythonAnywhere 后 Token 全失效

**事故**：本地登录拿的 Token，部署后用不了。
**根因**：教学项目用内存 TOKEN_STORE，部署后服务重启 Token 全清。
**修复**：重新登录拿 Token。
**教训**：内存 Token 重启失效，文档要明确说明。

### 案例 4：学生把 .venv 提交到 git

**事故**：.gitignore 漏写 .venv/，整个虚拟环境被提交（200MB+）。
**修复**：`git rm -r --cached .venv` + 加 .gitignore + commit。
**教训**：项目初始化就要有标准 .gitignore。

### 案例 5：团队项目只有 1 人 commit

**事故**：3 人小组，只有 A 写了所有 commit，B 和 C 没贡献记录。
**根因**：没强制每个成员自己 PR。
**修复**：教师强制要求每人有 ≥2 个 commit。
**教训**：团队项目要有显式的 commit 分配规则。

---

> 📌 **本文档持续更新**。遇到新问题，问 AI：「请用一句话总结这个问题的根因和解决方案，我加到故障排查手册」。
