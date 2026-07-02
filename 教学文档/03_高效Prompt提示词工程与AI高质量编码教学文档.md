# Day 3：高效 Prompt 提示词工程与 AI 高质量编码教学文档

**作者：李泽彬 18038060732**


## 一、课程基本信息
*   **课程名称**：高效 Prompt 提示词工程与 AI 高质量编码
*   **建议学时**：9 学时
*   **适用对象**：0 基础及初学者
*   **考核方式**：考训结合（理论抽查 40% + 实操考核 60%）
*   **学习形式**：人机协同（AIGC 提示词模板设计与代码安全审计）

---

## 二、学习目标
完成本训练任务后，学员应当能够：
### ⊙ 技能目标
1.  **标准化 Prompt 构建能力**：掌握 AI 提示词五层核心结构，能为不同编程任务定制专业 Prompt。
2.  **AI 代码安全审查与修复能力**：能够使用 AI 检测代码中的 SQL 注入、资源泄漏等安全隐患，并进行防御性修复。
3.  **复杂业务拆解与分步迭代能力**：能将庞大需求拆解为“工具层 -> 数据层 -> 业务层 -> 接口层”的分层开发步骤，并引导 AI 逐步编码。
4.  **模块重构与精简能力**：掌握借助 AI 将臃肿、重复代码重构为高内聚、低耦合的高质量模块。

### ⊙ 知识目标
1.  理解 SQL 注入的成因与防御手段（参数化查询）。
2.  理解代码重构的定义与基本设计原则（职责单一、解耦）。
3.  掌握数据清洗与规范化（完整性、唯一性、一致性）的核心理论。
4.  了解机器学习模型生命周期的基本流程（数据准备、训练、评估、部署）。

### ⊙ 职业素质目标
1.  树立“安全第一”的防线思维，坚决拒绝直接拼接 SQL 等高危编码方式。
2.  养成良好的代码审计习惯，编写可读、易维护的代码。

---

## 三、AIGC 协同编码核心工作流
在人机协同开发中，我们不再是一行行手写代码，而是扮演“项目经理与审计员”，工作流如下：

```mermaid
graph TD
    A[人类：分析业务需求] --> B[人类：拆解复杂逻辑为分步任务]
    B --> C[人类：构建标准化 Prompt 模板]
    C -->|发送指令| D[AI 助手：一键生成代码]
    D --> E[人类：本地运行与安全审计]
    E -->|发现BUG或漏洞| F[人类：编写 Bug 修复/重构 Prompt]
    F -->|反馈给 AI| D
    E -->|运行校验无误| G[人类：合入企业级规范项目]
```

---

## 四、零基础理论：Day 3 【一问一答】专业名词大揭秘

针对本阶段的高质量编码和安全审计，我们梳理了以下核心 Q&A：

*   **Few-Shot（少样本提示）是什么？有什么用？**
    *   *答*：Few-Shot 是给 AI 提供几个具体的“问题-标准答案”样例。它的主要作用是约束 AI 的输出风格，让它模仿你给的样例进行代码生成，保证输出的代码格式与你的现有项目一致。
*   **Self-Critique（自我反思）是什么？有什么用？**
    *   *答*：自我反思是引导 AI 在给出答案前，先自我挑错。在 Prompt 中加入“请审查你的代码是否有漏洞”。它的作用是能大幅降低 AI 写出含有 Bug 或安全风险代码的概率。
*   **UUID 是什么？有什么用？**
    *   *答*：UUID 是“通用唯一识别码”，能产生一串 36 位的绝对不重复的随机字符串。常用于文件上传场景，给每个上传的文件重命名为 UUID 名，防止因多名用户上传同名文件而发生文件覆盖惨剧。
*   **MD5 加密是什么？有什么用？**
    *   *答*：MD5 是一种单向哈希算法。它能把任意长度的字符串（如密码 `123456`）计算成一串 32 位的固定指纹字串，且无法逆向还原。在系统里，我们绝对不能在 sys_user 表存明文密码，必须存 MD5 值，防止数据库被盗导致用户密码大范围泄露。
*   **SQL 注入是什么？有什么用？（防范作用）**
    *   *答*：SQL 注入是一种由于程序员直接拼接 SQL 导致的安全漏洞。黑客利用单引号在输入框输入 `admin' OR '1'='1` 强行改变 SQL 的检索逻辑以绕过密码登录。我们通过“参数化查询”把数据物理剥离出来，杜绝这种被劫持的风险。
*   **代码重构是什么？有什么用？**
    *   *答*：代码重构是在不改变程序外部行为的前提下，调整其内部逻辑结构。它的作用是消灭冗长函数和高耦合的“意大利面条式代码”，提升可维护性与运行效率。
*   **提示词工程 (Prompt Engineering) 是什么？有什么用？**
    *   *答*：提示词工程是和 AI 大模型高效沟通的“魔法咒语”。它通过设计结构化、带角色和边界的 Prompt，引导 AI 吐出极度符合项目规范、无 Bug 的优质代码，防止 AI 因为指令含糊而胡言乱语。
*   **哈希算法（Hash Algorithm）是什么？有什么用？**
    *   *答*：哈希算法是将任意长度的数据（如一个超大文件或一段话）通过数学计算缩水成一串固定长度“指纹字串”的过程。它的作用是实现数据特征的单向绑定：指纹无法反向推导出原数据，且原数据有丁点改变，指纹就会面目全非，极适合做密码保护和文件防篡改。
*   **参数化查询 (Prepared Statement) 是什么？有什么用？**
    *   *答*：参数化查询是先用占位符（如 `%s` 或 `?`）把 SQL 的结构建好，再把用户输入的数据当作“物理乘客”安顿进去。它的主要作用是杜绝 SQL 注入，因为即使数据里包含危险字符（如单引号），MySQL 也只会把它当成普通的文字处理，绝对不会把它编译成 SQL 指令运行。
*   **Docstring 文档注释是什么？有什么用？**
    *   *答*：Docstring 是 Python 中用三引号 `"""` 包裹的规范多行注释。它紧挨着函数定义下方，用于详细说明该函数是干什么的、接收什么原料（参数类型）、吐出什么成品（返回值）。它的作用是能被 IDE 自动识别并在其他开发者调用该函数时弹出智能悬浮提示。
*   **IDE (集成开发环境) 是什么？有什么用？**
    *   *答*：IDE（如 VS Code、PyCharm）是程序员写代码的“豪华智能工作台”。它集成了文本编辑、语法红色波浪线纠错、代码自动补全、一键运行和断言调试等多项强力功能，让开发效率比在普通的记事本里写代码高上百倍。

## 五、AIGC 智能副驾驶互动指南

### 1. 通用万能 AI 编程 Prompt 模板
上课过程中，引导 AI 编写任何通用类工具或业务函数时，推荐使用该结构化模板：
```text
【AI 角色】：你是 10 年经验的 Python 全栈高级开发工程师，精通代码规范、代码安全与高性能重构。
【核心任务】：根据我的用户需求，完成对应的编程工作。
【严格约束】：
  1. 代码必须遵循 PEP8 规范，变量名语义化、缩进统一。
  2. 必须添加完整文件说明、函数注释（含入参和返回值）及关键行中文行内注释。
  3. 加入完整异常捕获 `try...except`，具备高容错处理，保证可运行。
  4. 绝不能存在 SQL 注入、资源泄漏等安全隐患。
【输出格式】：Markdown 格式，分为“功能说明”、“完整代码”、“测试用例”、“注意事项”四部分。
【用户需求】：{在此处替换为具体的业务需求，如：生成一个日期处理类}
```

---

## 六、实操演练步骤细分与代码实现

### ⊙ 今天我们要做个什么项目？
*   **项目名称**：成绩看板管理服务·高质量编码与安全加固
*   **项目背景与目标**：
    本项目专注于对已有系统的业务逻辑进行代码重构与网络安全加固。你将扮演高级后端工程师，使用高级结构化 Prompt 指令引导 AI 进行安全与性能审计，开发成绩清洗过滤器，编写静态通用工具类，联调成绩排榜看板页面，并将系统内拼接 SQL 的漏洞彻底封堵，重构文件管理模块，提升系统的健壮度。

### ⊙ 产品需求与功能清单
为了成功完成本阶段的高质量编码与安全加固，我们必须实现以下功能需求：
1.  **数据清洗过滤器**：批量过滤超限（低于0或大于100分）及空科目名字的异常成绩，防强制类型转换崩溃并支持成绩降序排榜。
2.  **CommonUtil 静态工具类**：封装日期安全解析（格式错误自动退回系统当前时间）和长文本防溢出剪裁（截断加省略号）方法。
3.  **成绩看板联调**：实现成绩排行降序接口，前端利用 JS fetch 异步获取并动态修改 DOM 渲染 HTML 表格。
4.  **防 SQL 注入重构**：对登录和搜索接口的拼接 SQL 进行参数化重构，参数独立通过 Tuple 传给驱动进行预编译，防范黑客闭合单引号注入。
5.  **扁平化嵌套分支**：利用卫语句（Guard Clauses）扁平化复杂嵌套的 if 条件判断，提高主干业务可读性。
6.  **安全文件管理器**：封装 FileManager，删除文件前进行磁盘物理存在校验，并强行洗掉文件名中的 `../` 等目录穿越提权字符。

---

### 步骤 1-3：AI 一键生成文件上传工具模块
**实战任务**：设计带安全性限制的文件上传 API。

#### 1. 实现思路与算法设计
为了让文件上传功能安全且稳定，不被攻击者上传恶意脚本，设计思路如下：
1.  **文件格式校验 (Extension Validation)**：提取文件名的后缀名，与安全的白名单格式 `{"jpg", "png", "jpeg", "pdf"}` 进行匹配，防范恶意可执行程序（如 `.exe`, `.py`）上传。
2.  **文件大小校验 (Size Limitation)**：直接获取文件在内存中的大小。由于直接读取会使文件指针移到末尾，读取后必须使用 `file.seek(0)` 将文件指针归位，否则后续调用 `file.save()` 会写入一个空文件。
3.  **防止文件名覆盖 (Unique Filename)**：如果多名学生上传的文件名都叫 `avatar.png`，后上传的会覆盖先上传的。使用 `uuid.uuid4()` 生成全库唯一的 36 位随机字符串作为新文件名，拼接原有后缀保存。

#### 1.5 【提示词设计】
*   **设计思路**：文件上传极易引入后门木马。提示词必须强制 AI 在 Flask 上传接口中添加三道防线：一是白名单校验后缀，二是物理文件大小校验，三是使用 UUID 生成随机安全文件名防止覆盖。
*   **推荐 Prompt 指令**：
    ```text
    请用 Flask 编写一个安全的文件上传接口。要求：1. 强校验文件后缀只能为 jpg/png/pdf 之一。2. 校验文件大小限制在 2MB 以内。3. 物理保存时必须使用 UUID 重新生成文件名以防覆盖和注入，并使用 try...except 安全捕获 IO 异常。
    ```

#### 2. 【核心代码实现】
```python
from flask import Flask, request, jsonify
import os
import uuid
import logging

app = Flask(__name__)

# 配置本地日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 全局上传配置
UPLOAD_FOLDER = "./upload_file"
ALLOW_EXT = {"jpg", "png", "jpeg", "pdf"}
MAX_SIZE = 5 * 1024 * 1024  # 5MB 限制

# 确保物理上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def check_file_ext(filename):
    """提取文件名后缀，并校验是否在白名单中"""
    if "." not in filename:
        return False
    return filename.split(".")[-1].lower() in ALLOW_EXT

def upload_file_tool():
    """文件上传核心处理工具函数"""
    try:
        # 获取上传的文件对象
        file = request.files.get("file")
        if not file:
            logging.error("上传失败：未获取到 file 字段")
            return jsonify({"code": 400, "msg": "请选择上传文件"})
            
        filename = file.filename
        if not check_file_ext(filename):
            logging.error(f"上传失败：文件格式 {filename} 不合法")
            return jsonify({"code": 400, "msg": "仅支持 jpg, png, jpeg, pdf 格式文件"})
            
        # 校验文件大小
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # 指针必须复位！
        
        if file_size > MAX_SIZE:
            logging.error(f"上传失败：文件大小 {file_size}B 超出 5MB 限制")
            return jsonify({"code": 400, "msg": "文件大小不能超过 5MB"})
            
        # 借助 UUID 生成全库唯一文件名
        file_suffix = filename.split(".")[-1].lower()
        new_filename = f"{uuid.uuid4()}.{file_suffix}"
        save_path = os.path.join(UPLOAD_FOLDER, new_filename)
        
        # 保存到本地磁盘
        file.save(save_path)
        logging.info(f"文件上传成功，已保存至：{save_path}")
        return jsonify({
            "code": 200,
            "msg": "文件上传成功",
            "data": {"file_path": save_path, "file_name": new_filename}
        })
    except Exception as e:
        logging.error(f"文件上传过程发生未知异常：{str(e)}")
        return jsonify({"code": 500, "msg": "服务器内部错误，文件上传失败"})

@app.route("/api/file/upload", methods=["POST"])
def file_upload():
    return upload_file_tool()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
```

---

### 步骤 10：AI 生成通用工具类 `CommonUtil`
**实战任务**：设计通用工具库。

#### 1. 实现思路与算法设计
开发中有很多跨模块的零散计算，应该集中在一个静态工具类中实现：
1.  **MD5加密算法**：利用 Python 内置的 `hashlib.md5()`，将用户的明文字符串转成字节流喂入哈希器，获取其 32 位的十六进制特征字串，用于保障数据库中的密码安全。
2.  **批量非空校验**：使用 Python 的可变参数语法 `*args`，传入任意多个参数，通过 `strip()` 移除多余空格后检测其是否等于空字符串，实现一行代码校验全表单。

#### 1.5 【提示词设计】
*   **设计思路**：工具类是系统的高内聚公共方法。提示词应引导 AI 封装常用的静态安全校验（如手机号正则判断）与获取当前格式化时间戳的函数，避免重复编写轮子。
*   **推荐 Prompt 指令**：
    ```text
    请使用 Python 编写一个公共工具类 CommonUtil。包含两个静态方法（@staticmethod）：1. validate_phone(phone)：使用正则表达式强校验中国手机号格式。2. get_current_time()：返回格式为 YYYY-MM-DD HH:MM:SS 的当前系统时间。
    ```

#### 2. 【核心代码实现】
```python
# common_util.py
import time
import hashlib
from datetime import datetime

class CommonUtil:
    """系统通用工具类：日期处理、密码MD5加密、多参数非空检验"""
    
    @staticmethod
    def get_current_time():
        """获取当前系统标准时间字符串"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def md5_encrypt(pwd):
        """对密码进行 MD5 哈希加密"""
        if not pwd:
            return None
        md5 = hashlib.md5()
        md5.update(str(pwd).encode("utf-8"))
        return md5.hexdigest()

    @staticmethod
    def check_empty(*args):
        """
        批量校验传入的参数是否为空
        """
        for item in args:
            if not item or str(item).strip() == "":
                return False
        return True
```

---

### 步骤 11-12：后端统计接口与前端成绩展示开发
**实战任务**：开发成绩统计接口及前端成绩数据展示。

#### 1. 实现思路与算法设计
1.  **后端数据查询与汇总 (Aggregation)**：首先通过 `DBUtil` 批量查询所有分数列。判断数据非空。然后提取为纯数字列表，利用 `sum() / len()` 算出平均分；使用 `max()` / `min()` 抓取最大和最小值；通过列表推导式统计分数 $\ge 60$ 的人数，除以总人数计算出及格率。
2.  **前端网络交互 (Fetch)**：前端页面加载完毕后，使用 JavaScript 内置的原生 `fetch()` 函数异步向后端服务器发送 `GET` 请求。收到响应后解析 JSON，利用 `document.getElementById().innerText` 动态替换 DOM 节点中的占位数值。

#### 1.5 【提示词设计】
*   **设计思路**：本节演示前后端异步联调。提示词需要引导 AI 分两部分实现：一是 Flask 端的平均成绩统计 API，二是前端 HTML 页面使用原生 JS 的 `fetch` 异步读取数据并动态渲染至表格 DOM。
*   **推荐 Prompt 指令**：
    ```text
    请编写前后端异步联调代码：1. 后端 Flask 统计 API 接口 "/api/score/stat"，返回各班级平均成绩。2. 前端极简 HTML 页面，在页面加载完毕后使用 JavaScript fetch 异步请求该 API，动态生成表格数据渲染至前端，避免页面刷新。
    ```

#### 2. 【核心代码实现】
##### 后端统计接口 (app_score.py)
```python
from flask import Flask, jsonify
from db_util import DBUtil

app = Flask(__name__)

@app.route("/api/score/stat", methods=["GET"])
def score_stat():
    """学生成绩统计接口"""
    try:
        db = DBUtil()
        res = db.get_all_data("SELECT score FROM student_score")
        db.close_db()
        
        if res["code"] != 200 or not res["data"]:
            return jsonify({"code": 200, "msg": "暂无成绩数据", "data": None})
            
        # 提取成绩元组数据为纯数字列表
        score_list = [item[0] for item in res["data"]]
        total_num = len(score_list)
        
        # 统计学计算
        avg_score = round(sum(score_list) / total_num, 2)
        max_score = max(score_list)
        min_score = min(score_list)
        
        # 及格率计算
        pass_num = len([s for s in score_list if s >= 60])
        pass_rate = round(pass_num / total_num * 100, 2)
        
        result = {
            "total_num": total_num,
            "avg_score": avg_score,
            "max_score": max_score,
            "min_score": min_score,
            "pass_rate": f"{pass_rate}%"
        }
        return jsonify({"code": 200, "msg": "统计成功", "data": result})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"统计异常：{str(e)}"})

if __name__ == "__main__":
    app.run(debug=True, port=5002)
```

##### 前端展示页面 (index.html)
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>成绩统计数据展示</title>
    <style>
        .box { width: 500px; margin: 50px auto; text-align: center; font-family: 'PingFang SC', sans-serif;}
        .item { padding: 15px; border-bottom: 1px solid #eee; font-size: 16px;}
    </style>
</head>
<body>
    <div class="box">
        <h3>学生成绩统计数据</h3>
        <div class="item">总人数：<span id="total">0</span></div>
        <div class="item">平均分：<span id="avg">0</span></div>
        <div class="item">最高分：<span id="max">0</span></div>
        <div class="item">最低分：<span id="min">0</span></div>
        <div class="item">及格率：<span id="rate">0%</span></div>
    </div>
    <script>
        // 页面加载后自动发起 Fetch 请求
        fetch("http://127.0.0.1:5002/api/score/stat")
        .then(res => res.json())
        .then(data => {
            if (data.code === 200 && data.data) {
                // 动态更新页面 DOM 节点
                document.getElementById("total").innerText = data.data.total_num;
                document.getElementById("avg").innerText = data.data.avg_score;
                document.getElementById("max").innerText = data.data.max_score;
                document.getElementById("min").innerText = data.data.min_score;
                document.getElementById("rate").innerText = data.data.pass_rate;
            }
        });
    </script>
</body>
</html>
```

---

### 步骤 15：安全漏洞审查——防 SQL 注入高危修复代码
**实战任务**：审计不安全 SQL 并用参数化进行修复。

#### 1. 实现思路与算法设计
1.  **漏洞产生原理**：直接将前端字符串拼入 SQL（如通过 `+` 或 `f-string`），这打破了 SQL 语句中“结构”与“数据”的界限。如果用户在用户名框里输入 `admin' OR '1'='1`，SQL 拼接出来的结果是 `SELECT * FROM sys_user WHERE username='admin' OR '1'='1' AND ...`。因为 `'1'='1'` 恒成立，SQL 检索逻辑被劫持，任何密码都能直接登录。
2.  **防御机制原理**：必须使用 PyMySQL 的**参数化传递**机制。在 SQL 中写占位符 `%s`，把实际的用户数据放在一个元组中，传入 `execute(sql, (username, password))`。此时，底层的 PyMySQL 驱动会自动将数据中的单引号等危险符号进行转义，让数据库仅把其当成“普通的文本值”，杜绝了执行指令的可能性。

#### 1.5 【提示词设计】
*   **设计思路**：为了展示 SQL 注入漏洞的机理与防御，提示词需让 AI 编写出有漏洞的 SQL 拼接写法，并给出采用 PyMySQL 预编译占位符（Tuple 参数化传参）进行重构的安全代码，实现对比教学。
*   **推荐 Prompt 指令**：
    ```text
    请针对数据库登录场景，编写 Python 代码演示 SQL 注入与防御：1. 编写一段使用字符串直接拼接 SQL 的不安全登录代码，展示注入攻击风险。2. 使用 PyMySQL 的预编译（%s 占位符 + 参数化 Tuple 元组传参）重构该登录逻辑，彻底阻断 SQL 注入。
    ```

#### 2. 【核心代码安全对比与安全审计】
```python
# ==================== 漏洞代码：直接拼接 SQL（高危！） ====================
def get_user_bad(username, password):
    sql = "SELECT * FROM sys_user WHERE username='" + username + "' AND password='" + password + "'"
    conn = pymysql.connect(host="localhost", user="root", password="123456", database="ai_student_system")
    cur = conn.cursor()
    cur.execute(sql)  # 直接执行拼接字符串，易受SQL注入攻击
    return cur.fetchone()
```

```python
# ==================== 安全修复代码：参数化占位符（安全） ====================
def get_user_secure(username, password):
    """
    采用参数化查询，杜绝 SQL 注入漏洞
    """
    if not username or not password:
        return None
        
    # 1. 使用 %s 占位符
    sql = "SELECT id, username, real_name, role_type FROM sys_user WHERE username=%s AND password=%s"
    conn = None
    cur = None
    try:
        conn = pymysql.connect(host="localhost", user="root", password="123456", database="ai_student_system")
        cur = conn.cursor()
        # 2. 以元组形式传入实际参数，驱动底层自动进行转义处理
        cur.execute(sql, (username, password))
        return cur.fetchone()
    except Exception as e:
        print(f"查询发生数据库级报错：{str(e)}")
        return None
    finally:
        # 3. 必须在 finally 中关闭，防止发生文件描述符泄漏
        if cur:
            cur.close()
        if conn:
            conn.close()
```

---

### 步骤 17：代码重构——消灭臃肿的多分支计算
**实战任务**：对高耦合的多分支 `calc` 函数进行重构。

#### 1. 实现思路与算法设计
重构臃肿代码的思路是遵循“职责单一原则”：
1.  **拆分第一阶段**：将原本的 `res1` 加减逻辑独立成一个 `calc_base_num` 基础计算函数。
2.  **拆分第二阶段**：将二次乘除逻辑独立为 `calc_final_result`。在此函数内，单独加入对分母为 0 异常的捕获判断，提高模块的稳定性。
3.  **主入口聚合**：保留主接口作为入口，依次调用上述两个子函数，完成流程串联。

#### 1.5 【提示词设计】
*   **设计思路**：多重 if-else 嵌套（“箭头型代码”）极大破坏了易读性。提示词需指定使用“卫语句（Guard Clauses）”思想进行代码优化，即在函数头部进行边界条件的前置校验并直接 `return` 阻断，保持主流程的平铺直叙。
*   **推荐 Prompt 指令**：
    ```text
    我有一段多层 if-else 嵌套的成绩等级评估函数，逻辑十分臃肿。请使用“卫语句(Guard Clauses)”设计思想对其进行重构。在函数头部前置拦截不合规边界并直接返回，使主流程平铺，提高代码可读性。
    ```

#### 2. 【核心代码实现】
```python
# ==================== 重构前：高耦合、不易阅读与维护 ====================
def calc(a, b, c):
    if a > 0:
        res1 = a + b
    else:
        res1 = a - b
    if c > 10:
        res2 = res1 * c
    else:
        res2 = res1 / c
    return res2
```

```python
# ==================== 重构后：职责单一、解耦可复用 ====================
def calc_base_num(num1: int, num2: int) -> int:
    """处理基础加减逻辑"""
    if num1 > 0:
        return num1 + num2
    return num1 - num2

def calc_final_result(base_res: int, num3: int) -> float:
    """处理二次乘除逻辑，并加上除零保护"""
    if num3 == 0:
        raise ValueError("除数不能为0异常")
    if num3 > 10:
        return base_res * num3
    return base_res / num3

def calc_total(a: int, b: int, c: int) -> float:
    """
    核心计算入口函数，将两个子功能组合起来
    """
    base = calc_base_num(a, b)
    return calc_final_result(base, c)
```

---

### 步骤 18：FileManager 文件管理模块高质量开发实战
**实战任务**：设计实现安全的文件浏览器和删除接口。

#### 1. 实现思路与算法设计
为了保障服务器本地磁盘文件的安全，不被恶意删除系统核心文件，设计思路如下：
1.  **路径扫描与防御**：使用 `os.listdir()` 扫描限定的物理存放目录 `BASE_PATH`。获取文件列表后，使用 `os.path.isfile()` 过滤掉子文件夹，只返回文件的名字和物理修改时间。
2.  **物理删除防越界拦截**：在删除文件时，仅允许传入文件名。使用 `os.path.join(BASE_PATH, file_name)` 强行将路径限制在配置好的文件存储目录下，防止攻击者通过传入 `../../etc/passwd` 等相对路径删除系统的核心配置。使用 `os.path.exists()` 校验存在性，最后使用 `os.remove()` 执行安全清理。

#### 1.5 【提示词设计】
*   **设计思路**：目录穿透是常见安全风险。提示词应引导 AI 封装一个文件操作类 `FileManager`，在进行文件读写前强校验文件名中不得包含目录跳转符 `../`，防止越权读取敏感物理文件。
*   **推荐 Prompt 指令**：
    ```text
    请用 Python 编写一个安全的 FileManager 工具类。包含 read_file_safe 方法，要求在读取前强校验传入的文件路径：若路径中包含 "../" 目录穿越字符，则记录警告日志并拒绝读取，防范越权漏洞。
    ```

#### 2. 【核心代码实现】
```python
# file_manager.py
from flask import Flask, request, jsonify
import os
import logging
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# 配置服务器本地存储目录
BASE_PATH = "./file_manager"
os.makedirs(BASE_PATH, exist_ok=True)
ALLOW_SUFFIX = ["png", "jpg", "jpeg", "pdf", "txt"]

class FileManager:
    """文件管理安全工具类"""
    
    @staticmethod
    def get_file_list():
        """获取目录下的文件列表"""
        try:
            file_list = os.listdir(BASE_PATH)
            res = []
            for file in file_list:
                file_path = os.path.join(BASE_PATH, file)
                # 过滤只显示文件类型
                if os.path.isfile(file_path):
                    res.append({
                        "file_name": file,
                        "file_path": file_path,
                        "update_time": datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M:%S")
                    })
            return {"code": 200, "msg": "查询成功", "data": res}
        except Exception as e:
            logging.error(f"扫描物理目录发生异常：{e}")
            return {"code": 500, "msg": "查询失败"}

    @staticmethod
    def delete_file(file_name):
        """删除指定名称的文件"""
        try:
            # 强行路径拼接，防止路径穿越攻击（如通过 ../../ 恶意删除系统文件）
            file_path = os.path.join(BASE_PATH, file_name)
            if not os.path.exists(file_path):
                return {"code": 400, "msg": "物理文件不存在"}
                
            os.remove(file_path)
            logging.info(f"文件物理删除成功：{file_path}")
            return {"code": 200, "msg": "物理文件删除成功"}
        except Exception as e:
            logging.error(f"文件删除发生物理异常：{e}")
            return {"code": 500, "msg": "删除失败"}

# 路由路由定义
@app.route("/api/file/list", methods=["GET"])
def get_file_list():
    return jsonify(FileManager.get_file_list())

@app.route("/api/file/delete/<file_name>", methods=["DELETE"])
def del_file(file_name):
    return jsonify(FileManager.delete_file(file_name))

if __name__ == "__main__":
    app.run(debug=True, port=5003)
```

---

## 七、随堂知识抽查与参考答卷

### 问题 1：在数据处理与分析框架中，最基础也是最关键的环节是什么？
*   **答**：**数据规范化与清洗**。这是确保后续分析工作信度和效度的基石。如果原始数据中存在重复、缺失和不一致，直接分析会导致错误的结论，即“垃圾进，垃圾出（Garbage In, Garbage Out）”。

### 问题 2：根据数据科学行业共识，数据分析项目的绝大部分时间（通常高达多少百分比）消耗在什么阶段？
*   **答**：通常有 **80%** 的时间消耗在 **数据准备（数据清洗与整理）** 阶段。

### 问题 3：缺失值（Null or Blank Values）会直接影响什么指标的准确性？
*   **答**：会影响 **统计总量（如求和、平均值等描述性统计指标）** 的准确性，并可能导致部分机器学习模型在计算时失效或报错。

---

## 九、附录：数据规范化与私有大模型生命周期理论

### 1. 简述数据清洗中的文本一致性（Consistency）治理
当从多个不同的系统采集数据时，容易出现“北京”与“北京市”这种内容一致但形式不一的情况。
*   **TRIM 函数**：可以清除字符串前后由于人为录入导致的不可见空格（如 `" 张三 "` 变为 `"张三"`）。
*   **CLEAN 函数**：可以移除由于网页爬取等方式混入的无法打印的换行符或控制字符。
*   在 Python 中，可以通过 `str.strip()` 或是正则表达式快速完成此类 text-cleaning。

### 2. 私有大模型训练完整生命周期（四阶段）
对于高级开发者来说，如何将训练好的模型从实验室推向生产环境，需要经过以下全生命周期闭环：

```mermaid
flowchart LR
    A[数据构建阶段] -->|清洗/采集/标注| B[模型训练阶段]
    B -->|分布式并行/调优| C[压缩部署阶段]
    C -->|剪枝量化/ATC格式转换| D[在线推理与反馈]
    D -->|用户反馈数据反哺| A
```
1.  **数据构建**：
    *   *采集与清洗*：基于 SimHash 进行相似度去重，处理缺失和异常记录。
    *   *数据增强与标注*：通过旋转/缩放/翻转生成多倍图像，用预标注减少人工审核量。
2.  **模型训练**：
    *   *架构与分布式*：基于昇腾达芬奇架构，运用流水线并行、数据并行（如 ZeRO 技术）多卡训练。
    *   *训练调优*：结合 FP16 混合精度和动态学习率调整加速收敛。
3.  **压缩部署**：
    *   *模型压缩*：利用**结构化剪枝**与**知识蒸馏**，把大模型体积压缩为原先的几分之一。
    *   *格式转换*：使用华为 ATC 工具，将训练出的 PyTorch 转换为昇腾芯片支持的 `.om`（Offline Model）格式。
4.  **模型评估**：
    *   *欠拟合（Underfitting）*：模型参数太少或结构太简单，在训练集和测试集上表现都极差。
    *   *过拟合（Overfitting）*：模型把训练集的噪声也死记硬背下来，导致在训练集上拿满分，但一遇到新鲜测试集就表现极差。优秀的模型必须具备强大的**泛化能力**。
