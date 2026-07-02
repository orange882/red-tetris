# 红色方块 - 详细设计文档（SDD）

> 生成日期：2026-07-02
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl（代码实现）

---

## 〇、模块清单总览

| 模块 ID | 名称 | 文件路径 | 行数预估 |
|---|---|---|---|
| M-001 | 配置中心 | `config.py` | ~30 |
| M-002 | 数据持久层 | `db.py` | ~80 |
| M-003 | 应用工厂 | `app.py` | ~50 |
| M-004 | 鉴权装饰器 | `utils/auth.py` | ~60 |
| M-005 | 统一响应 | `utils/response.py` | ~30 |
| M-006 | 用户管理 API | `api/user_api.py` | ~120 |
| M-007 | 成绩管理 API | `api/score_api.py` | ~120 |
| M-008 | 游戏引擎 | `static/js/game.js` | ~400 |
| M-009 | API 桥接 | `static/js/app.js` | ~200 |
| M-010 | 红色主题样式 | `static/css/style.css` | ~200 |
| M-011 | 登录/注册页 | `static/login.html` | ~120 |
| M-012 | 游戏主页 | `static/game.html` | ~100 |
| M-013 | 历史成绩页 | `static/history.html` | ~80 |

---

## 一、模块 M-001 配置中心

### 1.1 类设计
```python
class Config:
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "root"          # 学生需修改
    DB_NAME = "red_tetris"
    PASSWORD_SALT = "red_tetris_2026_salt_key_32ch"
    SECRET_KEY = "red_tetris_2026_secret_key_32ch"
    PORT = 8080
```

### 1.2 边界条件
- `DB_PASSWORD` 为空时启动报错「请先设置数据库密码」
- `PASSWORD_SALT` 必须 ≥16 字符
- `DB_NAME` 必须与 init_db.sql 中 CREATE DATABASE 一致

---

## 二、模块 M-002 数据持久层

### 2.1 接口签名
```python
class Database:
    @staticmethod
    def get_connection() -> pymysql.connections.Connection

    @staticmethod
    def execute_query(sql: str, args: tuple = None) -> list[dict]

    @staticmethod
    def execute_query_one(sql: str, args: tuple = None) -> dict | None

    @staticmethod
    def execute_update(sql: str, args: tuple = None) -> tuple[int, int]  # (row_count, last_id)

    @staticmethod
    def execute_transaction(sql_list: list[tuple]) -> bool
```

### 2.2 算法伪代码（execute_query）
```
输入：sql 字符串、args 元组
1. 调 get_connection() 建立连接
2. 用 DictCursor 创建游标
3. try:
4.     cursor.execute(sql, args)     # 参数化查询，防注入
5.     result = cursor.fetchall()
6.     return result
7. except pymysql.MySQLError as e:
8.     打印日志 e
9.     return []                     # 失败返回空列表而非抛异常
10. finally:
11.    cursor.close()
12.    conn.close()
```

### 2.3 算法伪代码（execute_update）
```
输入：sql 字符串、args 元组
1. 调 get_connection() 建立连接
2. 创建游标
3. try:
4.     cursor.execute(sql, args)
5.     conn.commit()
6.     return (cursor.rowcount, cursor.lastrowid)
7. except pymysql.MySQLError as e:
8.     conn.rollback()
9.     打印日志 e
10.    return (0, 0)
11. finally:
12.    cursor.close()
13.    conn.close()
```

### 2.4 边界条件清单
- [ ] sql 为空 → 抛 ValueError
- [ ] 连接超时（10s）→ 抛 pymysql.OperationalError
- [ ] SQL 语法错 → 抛 pymysql.ProgrammingError
- [ ] args 数量与 sql 占位符数量不一致 → 抛 pymysql.ProgrammingError

---

## 三、模块 M-003 应用工厂

### 3.1 算法伪代码（create_app）
```
1. app = Flask(__name__)
2. app.config.from_object(Config)
3. CORS(app)                       # 跨域
4. 注册 Blueprint: user_api（url_prefix="/api/user"）
5. 注册 Blueprint: score_api（url_prefix="/api/score"）
6. 注册 Blueprint: admin_api（url_prefix="/api/admin"）
7. 配置静态文件路由：static 目录
8. 配置根路由 "/" → 重定向到 /login.html
9. return app
```

### 3.2 启动入口
```
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=True)
```

---

## 四、模块 M-004 鉴权装饰器

### 4.1 全局 Token 存储
```python
TOKEN_STORE = {}   # key=token字符串, value={"id":1, "username":"xxx", "role_type":2}
```

### 4.2 @login_required 算法伪代码
```
装饰函数 f：
1. token = request.headers.get("Authorization")
2. if token 为空:
3.     return {"code":401, "msg":"请先登录", "data":None}
4. if token 以 "Bearer " 开头:
5.     token = token[7:]              # 去掉前缀
6. if token 不在 TOKEN_STORE 中:
7.     return {"code":401, "msg":"Token已过期或无效", "data":None}
8. request.current_user = TOKEN_STORE[token]
9. 执行 f(*args, **kwargs)
```

### 4.3 @admin_required 算法伪代码
```
装饰函数 f：
1. if request 没有 current_user 属性:
2.     return {"code":401, "msg":"未登录", "data":None}
3. role = request.current_user["role_type"]
4. if role != 1:
5.     return {"code":403, "msg":"权限不足", "data":None}
6. 执行 f(*args, **kwargs)
```

### 4.4 装饰器叠加顺序
```python
@app.route("/api/admin/users", methods=["GET"])
@login_required                # 先执行（外层）
@admin_required                # 后执行（内层）
def admin_users():
    ...
```

---

## 五、模块 M-005 统一响应

### 5.1 接口签名
```python
def ok(msg="操作成功", data=None) -> tuple[Response, int]      # code=200
def bad_request(msg="参数错误", data=None) -> tuple[Response, int]  # code=400
def unauthorized(msg="请先登录", data=None) -> tuple[Response, int] # code=401
def forbidden(msg="权限不足", data=None) -> tuple[Response, int]    # code=403
def server_error(msg="服务器错误", data=None) -> tuple[Response, int] # code=500
```

### 5.2 算法伪代码（ok）
```
return jsonify({"code": 200, "msg": msg, "data": data}), 200
```

---

## 六、模块 M-006 用户管理 API

### 6.1 API-001 用户注册（POST /api/user/register）

**算法伪代码**：
```
1. data = request.json or {}
2. username = data.get("username", "").strip()
3. password = data.get("password", "").strip()
4. if username 为空 or password 为空:
5.     return bad_request("用户名和密码不能为空")
6. if len(username) < 2 or len(username) > 30:
7.     return bad_request("用户名长度需2-30个字符")
8. if len(password) < 4:
9.     return bad_request("密码长度至少4个字符")
10. sql_check = "SELECT id FROM t_user WHERE username=%s"
11. existing = Database.execute_query_one(sql_check, (username,))
12. if existing 不为空:
13.    return bad_request("用户名已存在")
14. pwd_hash = SHA256(password + Config.PASSWORD_SALT).hexdigest()
15. sql_insert = "INSERT INTO t_user (username, password) VALUES (%s, %s)"
16. row_count, last_id = Database.execute_update(sql_insert, (username, pwd_hash))
17. if row_count > 0:
18.    return ok("注册成功")
19. else:
20.    return server_error("注册失败")
```

### 6.2 API-002 用户登录（POST /api/user/login）

**算法伪代码**：
```
1. data = request.json or {}
2. username = data.get("username", "").strip()
3. password = data.get("password", "").strip()
4. if username 为空 or password 为空:
5.     return bad_request("用户名和密码不能为空")
6. pwd_hash = SHA256(password + Config.PASSWORD_SALT).hexdigest()
7. sql = "SELECT id, username, role_type, status FROM t_user WHERE username=%s AND password=%s"
8. user = Database.execute_query_one(sql, (username, pwd_hash))
9. if user 为空:
10.    return bad_request("用户名或密码错误")
11. if user["status"] == 0:
12.    return bad_request("账户已禁用")
13. token = uuid.uuid4().hex
14. TOKEN_STORE[token] = {"id": user["id"], "username": user["username"], "role_type": user["role_type"]}
15. return ok("登录成功", {"token": token, "username": user["username"], "role_type": user["role_type"]})
```

### 6.3 API-003 用户登出（POST /api/user/logout）

**算法伪代码**：
```
1. token = request.headers.get("Authorization")
2. if token 以 "Bearer " 开头:
3.     token = token[7:]
4. if token 在 TOKEN_STORE 中:
5.     del TOKEN_STORE[token]
6. return ok("已退出")
```

### 6.4 API-007 获取当前用户信息（GET /api/user/info）

**算法伪代码**：
```
1. user = request.current_user   # 由 @login_required 注入
2. return ok("获取成功", {"id": user["id"], "username": user["username"], "role_type": user["role_type"]})
```

---

## 七、模块 M-007 成绩管理 API

### 7.1 API-004 保存成绩（POST /api/score/save）

**算法伪代码**：
```
1. user = request.current_user
2. data = request.json or {}
3. score = data.get("score")
4. lines = data.get("lines", 0)
5. duration = data.get("duration", 0)
6. if score 为空 or type(score) != int or score < 0:
7.     return bad_request("分数参数无效")
8. if lines < 0 or duration < 0:
9.     return bad_request("消行数或时长参数无效")
10. sql = "INSERT INTO t_score (user_id, score, lines, duration) VALUES (%s, %s, %s, %s)"
11. row_count, _ = Database.execute_update(sql, (user["id"], score, lines, duration))
12. if row_count > 0:
13.    return ok("保存成功")
14. else:
15.    return server_error("保存失败")
```

### 7.2 API-005 历史成绩列表（GET /api/score/list）

**算法伪代码**：
```
1. user = request.current_user
2. page = int(request.args.get("page", 1))
3. limit = int(request.args.get("limit", 10))
4. if page < 1: page = 1
5. if limit < 1 or limit > 50: limit = 10
6. offset = (page - 1) * limit
7. sql_count = "SELECT COUNT(*) as total FROM t_score WHERE user_id=%s"
8. total = Database.execute_query_one(sql_count, (user["id"],))["total"]
9. sql_list = "SELECT id, score, lines, duration, create_time FROM t_score WHERE user_id=%s ORDER BY create_time DESC LIMIT %s OFFSET %s"
10. list_data = Database.execute_query(sql_list, (user["id"], limit, offset))
11. return ok("获取成功", {"total": total, "list": list_data})
```

### 7.3 API-006 个人最高分（GET /api/score/best）

**算法伪代码**：
```
1. user = request.current_user
2. sql = "SELECT MAX(score) as best_score, MAX(lines) as best_lines FROM t_score WHERE user_id=%s"
3. result = Database.execute_query_one(sql, (user["id"],))
4. if result 为空 or result["best_score"] 为空:
5.     return ok("暂无记录", {"best_score": 0, "best_lines": 0})
6. return ok("获取成功", {"best_score": result["best_score"], "best_lines": result["best_lines"]})
```

---

## 八、模块 M-006 续 — 管理员 API

### 8.1 API-008 管理员-用户列表（GET /api/admin/users）

**算法伪代码**：
```
1. # @login_required + @admin_required 已校验
2. page = int(request.args.get("page", 1))
3. limit = int(request.args.get("limit", 20))
4. if page < 1: page = 1
5. if limit < 1 or limit > 100: limit = 20
6. offset = (page - 1) * limit
7. sql_count = "SELECT COUNT(*) as total FROM t_user"
8. total = Database.execute_query_one(sql_count)["total"]
9. sql_list = "SELECT id, username, role_type, status, create_time FROM t_user ORDER BY id LIMIT %s OFFSET %s"
10. list_data = Database.execute_query(sql_list, (limit, offset))
11. return ok("获取成功", {"total": total, "list": list_data})
```

### 8.2 API-009 管理员-成绩列表（GET /api/admin/scores）

**算法伪代码**：
```
1. # @login_required + @admin_required 已校验
2. page = int(request.args.get("page", 1))
3. limit = int(request.args.get("limit", 20))
4. if page < 1: page = 1
5. if limit < 1 or limit > 100: limit = 20
6. offset = (page - 1) * limit
7. sql_count = "SELECT COUNT(*) as total FROM t_score"
8. total = Database.execute_query_one(sql_count)["total"]
9. sql_list = "SELECT s.id, u.username, s.score, s.lines, s.duration, s.create_time FROM t_score s JOIN t_user u ON s.user_id=u.id ORDER BY s.create_time DESC LIMIT %s OFFSET %s"
10. list_data = Database.execute_query(sql_list, (limit, offset))
11. return ok("获取成功", {"total": total, "list": list_data})
```

---

## 九、模块 M-008 游戏引擎（game.js）

### 9.1 核心常量
```
COLS = 10           # 游戏区域列数
ROWS = 20           # 游戏区域行数
BLOCK_SIZE = 30     # 每个方格像素大小
CANVAS_WIDTH = COLS * BLOCK_SIZE    # 300px
CANVAS_HEIGHT = ROWS * BLOCK_SIZE   # 600px
```

### 9.2 七种方块定义（Tetromino）
```
SHAPES = {
  I: [[1,1,1,1]],
  O: [[1,1],[1,1]],
  T: [[0,1,0],[1,1,1]],
  S: [[0,1,1],[1,1,0]],
  Z: [[1,1,0],[0,1,1]],
  J: [[1,0,0],[1,1,1]],
  L: [[0,0,1],[1,1,1]]
}

COLORS = {
  I: "#FF6B6B",   # 浅红
  O: "#DC143C",   # 深红
  T: "#FF4444",   # 亮红
  S: "#CC0000",   # 暗红
  Z: "#FF8C00",   # 红橙
  J: "#B22222",   # 砖红
  L: "#FFB6C1"    # 粉红
}
```

### 9.3 游戏状态机
```
状态枚举：IDLE / PLAYING / PAUSED / GAME_OVER

IDLE → PLAYING：点击"开始游戏"按钮
PLAYING → PAUSED：按 P 键或点击暂停
PAUSED → PLAYING：按 P 键或点击继续
PLAYING → GAME_OVER：方块无法放置时
GAME_OVER → IDLE：点击"再来一局"
```

### 9.4 核心循环算法伪代码（gameLoop）
```
每帧执行（requestAnimationFrame 或 setInterval）：
1. if 状态 != PLAYING: return
2. 当前时间 - 上次下落时间 > 下落间隔:
3.     尝试将当前方块下移一格
4.     if 下移成功:
5.         更新上次下落时间
6.     else:
7.         锁定当前方块到棋盘
8.         检查并消除满行
9.         生成新方块
10.        if 新方块无法放置:
11.            状态 = GAME_OVER
12.            触发游戏结束处理
13. 清空 Canvas
14. 绘制棋盘背景（深红 #8B0000）
15. 绘制已锁定方块
16. 绘制当前方块
17. 绘制网格线（暗红色）
18. 更新侧边栏信息（分数/消行/等级/下一个方块预览）
```

### 9.5 消行算法伪代码
```
1. full_rows = []
2. for row in range(ROWS):
3.     if 棋盘[row] 每一格都不为空:
4.         full_rows.append(row)
5. if full_rows 为空: return 0
6. for row in full_rows:
7.     删除棋盘[row]
8.     在棋盘顶部插入一行空行
9. 消行数 = len(full_rows)
10. 根据消行数计算得分：
    - 1行 = 100 * level
    - 2行 = 300 * level
    - 3行 = 500 * level
    - 4行 = 800 * level
11. 总消行数 += 消行数
12. level = 总消行数 // 10 + 1
13. 下落间隔 = max(100, 1000 - (level-1) * 80)  # 速度递增
14. return 消行数
```

### 9.6 旋转算法伪代码（SRS 简化版）
```
输入：当前方块矩阵
1. rows = 矩阵行数, cols = 矩阵列数
2. 创建新矩阵 new_shape[cols][rows]
3. for i in range(rows):
4.     for j in range(cols):
5.         new_shape[j][rows-1-i] = 矩阵[i][j]   # 顺时针旋转90度
6. if 新矩阵不与棋盘已有方块冲突 and 不超出边界:
7.     更新当前方块形状为新矩阵
8. else:
9.     不执行旋转（忽略此次操作）
```

### 9.7 碰撞检测算法伪代码
```
输入：方块形状、目标行偏移、目标列偏移
1. for 每个方格[r][c] in 方块形状:
2.     if 方格值为1:
3.         new_row = 目标行偏移 + r
4.         new_col = 目标列偏移 + c
5.         if new_col < 0 or new_col >= COLS: return True   # 左右越界
6.         if new_row >= ROWS: return True                    # 底部越界
7.         if new_row >= 0 and 棋盘[new_row][new_col] 不为空: return True  # 已有方块
8. return False  # 无碰撞
```

### 9.8 键盘控制映射
```
左箭头(37): 当前方块左移一格（碰撞检测通过才移动）
右箭头(39): 当前方块右移一格
下箭头(40): 当前方块软降一格（分数+1）
上箭头(38): 当前方块顺时针旋转
空格(32):  当前方块硬降到底部（分数+2*下落格数）
P键(80):   暂停/继续切换
```

### 9.9 游戏结束处理
```
1. 状态 = GAME_OVER
2. 计算本局总游戏时长（秒）
3. if 用户已登录:
4.     调用 POST /api/score/save 保存成绩
5.     调用 GET /api/score/best 获取最高分
6.     显示结束界面：本局分数/消行/时长 vs 最高分
7. else:
8.     显示结束界面：本局分数/消行/时长（无最高分对比）
9. 显示"再来一局"和"返回主页"按钮
```

---

## 十、模块 M-009 API 桥接（app.js）

### 10.1 Token 管理
```
全局变量 TOKEN = localStorage.getItem("token") 或 null

函数 saveToken(token):
    TOKEN = token
    localStorage.setItem("token", token)

函数 clearToken():
    TOKEN = null
    localStorage.removeItem("token")

函数 getHeaders():
    if TOKEN:
        return {"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN}
    else:
        return {"Content-Type": "application/json"}
```

### 10.2 API 调用封装
```
函数 apiPost(url, data):
    response = fetch(url, {method:"POST", headers:getHeaders(), body:JSON.stringify(data)})
    return response.json()

函数 apiGet(url):
    response = fetch(url, {method:"GET", headers:getHeaders()})
    return response.json()
```

### 10.3 页面初始化逻辑
```
login.html 加载时:
    if TOKEN 不为空:
        调用 GET /api/user/info
        if code==200: 跳转到 game.html

game.html 加载时:
    if TOKEN 为空:
        显示"游客模式"提示
    初始化游戏引擎

history.html 加载时:
    if TOKEN 为空:
        跳转到 login.html
    调用 GET /api/score/list 渲染成绩表格
```

---

## 十一、数据库 DDL（init_db.sql 草案）

```sql
CREATE DATABASE IF NOT EXISTS red_tetris DEFAULT CHARSET utf8mb4;
USE red_tetris;

CREATE TABLE t_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL COMMENT 'SHA-256加盐哈希',
    role_type TINYINT NOT NULL DEFAULT 2 COMMENT '1=管理员 2=普通用户',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_username (username),
    INDEX idx_role_status (role_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE t_score (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    score INT UNSIGNED NOT NULL COMMENT '本局得分',
    lines INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '消除行数',
    duration INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '游戏时长(秒)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_time (user_id, create_time DESC),
    INDEX idx_user_score (user_id, score DESC),
    CONSTRAINT fk_score_user FOREIGN KEY (user_id) REFERENCES t_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 初始管理员（密码 = SHA256("admin123" + SALT)）
-- 学生需用 Python 计算实际哈希值后填入
INSERT INTO t_user (username, password, role_type) VALUES
('admin', '{{SHA256_HASH_OF_admin123}}', 1);
```

---

## 十二、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-07-02 | 初稿 | AI-TL |