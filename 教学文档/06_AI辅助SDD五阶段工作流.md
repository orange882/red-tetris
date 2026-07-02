# 06 - AI 辅助 SDD 五阶段工作流实战

> 本讲义配套配置文件：项目根目录的 `.trae/skills/` 和 `.trae/agents/`
> 配套范例：`demo-campus-sms/`
> 适用对象：已学完 Python 基础 + Flask 入门的学生
> 学习时长：4 学时（理论 1 + 实战 3）

---

## 〇、5 分钟跑起来 Demo

> 在学流程之前，先看 demo 跑起来长什么样。

### Demo 项目：campus_sms（学生管理系统）
基于 Day2/campus_sms 改写的完整范例，5 个 docs + 完整代码都在 `demo-campus-sms/` 下。

```bash
# 1. 进入 demo 目录
cd demo-campus-sms

# 2. 装依赖
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. 改数据库密码（编辑 src/config.py）
# DB_PASSWORD = "你的 MySQL 密码"

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 启动
cd src && python app.py

# 6. 自测（新开终端）
python quick_test.py
# → 看到 "🎉 全部 P0 接口测试通过" 即成功
```

### 关键收获
- **5 个 docs 文件** 是整套项目的「骨架」，代码只是「血肉」
- **每个接口都对应 TEST.md 中的多个测试用例**
- **OVERVIEW.md 和 FEATURE.md** 是给「未来加入项目的新同学」看的

---

## 一、为什么需要 SDD 工作流？

### 1.1 不用工作流时的 3 个典型痛点

**痛点 1：AI 跳步骤**
```
学生：「帮我写一个图书管理系统」
AI：  「好的」 + 直接给出 500 行 Flask 代码
学生：「等等，我还没说需求呢」
AI：  「你看了不就行了」
```
**结果**：代码与期望不符，返工成本高。

**痛点 2：AI 加戏**
```
学生：「按这个 SDD 实现」
AI：  「好的」 + 偷偷加了 5 个你没要的接口
学生：「我让你加了吗？」
AI：  「我觉得你也需要」
```
**结果**：代码膨胀，文档失真。

**痛点 3：流程无纪律**
```
5 个学生 5 种风格：
A 同学：直接写代码 → 写到一半发现需求不清 → 推倒重来
B 同学：写了 PRD 但 HLD 漏了 3 个接口 → SDD 补 → 代码返工
C 同学：代码 1000 行但没测试 → 部署后到处是 bug
```
**结果**：5 份作业质量参差不齐，老师批改无从下手。

### 1.2 SDD 工作流如何解决

| 痛点 | 解决方案 |
|---|---|
| AI 跳步骤 | 5 个独立 Skill 强制分阶段，每阶段必须完成才进下一阶段 |
| AI 加戏 | Skill 内置「严禁超纲」纪律 + Agent 自检 |
| 流程无纪律 | 5 份文档对应 5 个 git commit，老师按节奏批改 |

### 1.3 工作流本质

> **Specification-Driven Development（规范驱动开发）**：把 AI 当作「严格执行合同的施工队」，合同（SDD）写得多细，活就干得多准。

5 个阶段的产出物关系：

```
PRD.md   ← 回答「做什么、为谁做、做到什么程度」
  ↓
ARCH.md  ← 回答「用什么技术、怎么分层、数据怎么存」
  ↓
SDD.md   ← 回答「每个函数怎么写、每个参数什么类型」
  ↓
src/     ← 实际代码，必须 100% 在 SDD 范围内
  ↓
OVERVIEW.md + FEATURE.md ← 回答「为什么这么写、新同学怎么上手」
```

每一阶段都是下一阶段的**输入约束**，下一阶段必须**严格遵守**上一阶段的输出。

---

## 二、5 阶段工作流详解

### 阶段 ① /prd —— 需求分析（产品经理）

**耗时**：15-20 分钟

**输入**：讲义需求 + 业务背景（自己的话描述）

**输出**：`docs/PRD.md`

**AI 角色**：产品经理 Agent

**关键纪律**：
1. AI 会**先反问 5 个不懂的问题**，必须认真回答
2. **不要复制粘贴讲义原文**，用自己话重新组织
3. AI 输出后**对照自检清单**逐项打勾

**典型交互示例**：

```
学生：/prd 我想做一个图书管理系统
AI  ：（PM 角色）开始前我有 5 个问题：
     1. 这个系统是给学校图书馆用还是社区图书馆？
     2. 一共预计多少册书？是否需要分馆管理？
     3. 借书流程是怎样的？是否需要预约？
     4. 是否需要还书提醒？通过邮件还是短信？
     5. 读者的角色有几种？（成人/儿童/管理员）

学生：（回答 5 个问题）

AI  ：好的，我已写好 docs/PRD.md，包含：
     - 3 类用户角色
     - 4 条用户故事（US-001 至 US-004）
     - 8 个功能需求（F-001 至 F-008）
     - 性能/安全/兼容性 3 条非功能需求
     - 范围外说明 5 条

     ✅ PRD 已完成，请人工检查。
```

**学生该做什么**：
1. 打开 `docs/PRD.md`，逐节阅读
2. 对照 Skill 自检清单（在 `.trae/skills/prd/SKILL.md` 末尾）
3. 不合理的地方告诉 AI：「把 F-005 的优先级从 P1 改成 P2」
4. 满意后 `git commit -m "✅ 阶段① PRD 完成"`

---

### 阶段 ② /hld —— 架构设计（架构师）

**耗时**：15-20 分钟

**输入**：`@docs/PRD.md`

**输出**：`docs/ARCH.md`

**AI 角色**：架构师 Agent

**关键纪律**：
1. AI 必须**先读 PRD**，不读不动笔
2. 技术选型表每行必须有「选定理由」
3. 接口清单必须 100% 覆盖 PRD 中所有 P0 功能
4. 不写代码，只写设计

**典型交互示例**：

```
学生：/hld @docs/PRD.md

AI  ：（架构师角色）已读完 PRD，现输出 ARCH.md：
     - 技术选型表（Flask vs FastAPI，PyMySQL vs SQLAlchemy……）
     - 三层架构图（ASCII）
     - 8 个模块划分（含文件路径、职责、对外接口）
     - 4 张核心表的 ER 图
     - 8 个 API 的接口契约清单
     - 本地开发流程（venv → pip → MySQL → Flask）

     ✅ ARCH 已完成，请人工检查。
```

**学生该做什么**：
1. 重点检查「接口契约清单」是否漏了 P0 功能
2. 看「技术选型表」是否有不熟悉的方案（不熟悉就问 AI）
3. 看「本地开发流程」能否在你电脑上执行（macOS / Windows 路径差异）
4. 满意后 `git commit -m "✅ 阶段② ARCH 完成"`

---

### 阶段 ③ /sdd —— 详细设计 + 测试用例（技术负责人）

**耗时**：25-30 分钟

**输入**：`@docs/PRD.md` + `@docs/ARCH.md`

**输出**：`docs/SDD.md` + `docs/TEST.md`（**一稿双产出**）

**AI 角色**：技术负责人 Agent

**关键纪律**：
1. AI **必须同时输出两个文件**，缺一不可
2. SDD 用**中文伪代码 + 流程图**，不是 Python 真代码
3. TEST 中每个 API 至少 3 类用例（正常 / 边界 / 异常）
4. TEST 中的 curl 命令必须可直接复制执行

**典型交互示例**：

```
学生：/sdd @docs/PRD.md @docs/ARCH.md

AI  ：（技术负责人角色）已读完两份上游文档。

     现输出 SDD.md：
     - 8 个模块的接口签名（精确到参数类型和返回值类型）
     - 每个模块的算法伪代码（中文流程图）
     - 每个模块的边界条件清单
     - init_db.sql 草案（含初始管理员账号）

     同时输出 TEST.md：
     - 8 个 API 共 32 个测试用例（每个 4 个）
     - 每个用例含 Given/When/Then + 可执行 curl

     ✅ SDD+TEST 已完成，请人工检查。
```

**学生该做什么**：
1. **重点检查 TEST.md 的 curl 命令** —— 自己复制一条跑跑看
2. 重点检查 SDD 中每个接口的「异常码」是否齐全
3. 看 `init_db.sql` 草案，**手动执行一遍** `mysql -uroot -p < init_db.sql`
4. 满意后 `git commit -m "✅ 阶段③ SDD+TEST 完成"`

---

### 阶段 ④ /impl —— 代码实现（高级开发）

**耗时**：40-50 分钟

**输入**：`@docs/SDD.md`（推荐同时给 `@docs/TEST.md`）

**输出**：`src/` 完整代码 + `init_db.sql` + `requirements.txt` + `README.md` + `quick_test.py`

**AI 角色**：开发工程师 Agent（**用 TRAE Agent 模式**）

**⚠️ 三大铁律（违反任何一条立即停止）**：

1. **严禁超纲**：禁止新增 SDD 中未定义的接口
2. **严禁自决定**：SDD 没覆盖的场景必须停下来问学生
3. **严禁跳测试**：必须 `python quick_test.py` 自测并贴结果

**典型交互示例**：

```
学生：/impl @docs/SDD.md @docs/TEST.md（TRAE Agent 模式开启）

AI  ：（开发工程师角色）已读完 SDD 和 TEST。

     正在按 SDD 实现，分步执行：
     [1/8] 建项目结构
     [2/8] 写 config.py
     [3/8] 写 db.py
     ...
     [8/8] 写 quick_test.py 并执行

     quick_test.py 输出：
     ✅ test_login           PASSED
     ✅ test_user_list       PASSED
     ✅ test_add_user        PASSED
     ...
     🎉 全部 P0 接口测试通过！

     ✅ 实现完成，全部 P0 测试通过。
```

**学生该做什么（最关键阶段）**：
1. **逐文件 review** AI 写的代码（不要全信）
2. 重点检查：
   - SQL 是否都用 `%s` 参数化？（不能 f-string 拼接用户输入到 SQL）
   - 所有 DB 操作是否有 `try/finally conn.close()`？
   - 所有响应是否走 `utils/response.py`？（不能散落 `jsonify`）
3. **运行 quick_test.py**，确认所有用例通过
4. **运行应用本身** `python src/app.py`，用浏览器实际访问
5. 满意后 `git commit -m "✅ 阶段④ 实现完成"`

**踩坑预警**：

| 常见错误 | AI 写的代码 | 你应该要求改成 |
|---|---|---|
| SQL 注入风险 | `f"SELECT * FROM users WHERE id={user_id}"` | `"SELECT * FROM users WHERE id=%s", (user_id,)` |
| 连接泄漏 | 没有 `conn.close()` | 加 `finally: conn.close()` |
| 散落 jsonify | `return jsonify({"code":200, ...})` | `return ok(msg, data)` |
| AI 加戏 | 多了「找回密码」接口 | 警告 AI「严禁超纲」并删除 |
| 自测失败 | AI 说「应该没问题」 | 要求 AI 贴完整错误堆栈 |

---

### 阶段 ⑤ /retro —— 复盘文档（技术作家）

**耗时**：20-25 分钟

**输入**：`@docs/PRD.md` + `@docs/ARCH.md` + `@docs/SDD.md` + `src/` 全部代码

**输出**：`docs/OVERVIEW.md` + `docs/FEATURE.md`（**双产出**）

**AI 角色**：技术作家 Agent

**关键纪律**：
1. 以**实际代码为准**，不照抄 SDD
2. 「5 分钟跑起来」部分必须可直接执行
3. 「偏差清单」必须诚实填写（不掩盖）

**典型交互示例**：

```
学生：/retro

AI  ：（技术作家角色）已读完全部上游文档和 src/ 代码。

     现输出 OVERVIEW.md（架构复盘）：
     - 实际架构图（基于 src/ 重画）
     - 实际模块清单（8 个文件，行数实测）
     - 6 个关键设计决策的 Why 文档
     - 与 SDD 的偏差清单（1 项：未实现批量导入）
     - 5 个可改进项（按 ROI 排序）

     同时输出 FEATURE.md（功能解读）：
     - 5 分钟跑起来（6 步可直接执行）
     - 4 条用户故事完整操作步骤
     - 8 个 API 的 curl 复现命令
     - 3 个核心工具函数解读

     ✅ 复盘完成。
```

**学生该做什么**：
1. **找一个完全没参与项目的同学**，让他只读 FEATURE.md，看能否跑起来
2. **对照 OVERVIEW.md 的偏差清单**，确认是否如实反映了 AI 加戏的部分
3. 把这两份文档作为项目的「README 备份」，未来入职/毕设答辩时直接用
4. 最终 `git commit -m "✅ 阶段⑤ 复盘完成"`

---

## 三、5 阶段协作纪律（必读）

### 3.1 顺序纪律
```
✅ 正确：① → ② → ③ → ④ → ⑤
❌ 错误：直接 ④（跳过需求分析）
❌ 错误：① → ④（跳过设计和测试）
❌ 错误：④ → ③（先写代码再补设计）
```

### 3.2 提交纪律
每阶段结束必须 git commit，commit message 必须含「✅ 阶段X」字样：

```bash
git add docs/PRD.md
git commit -m "✅ 阶段① PRD 完成"

git add docs/ARCH.md
git commit -m "✅ 阶段② ARCH 完成"

# ...
```

### 3.3 自检纪律
每阶段对照 Skill 文件末尾的「自检清单」逐项打勾：

```
✅ 阶段① 自检清单（来自 .trae/skills/prd/SKILL.md）
- [x] 是否有 ≥3 条用户故事？
- [x] 每条故事都有「作为/想要/以便」三段？
- [x] 功能需求都标注优先级？
- [x] 范围外说明是否清晰？
- ...
```

### 3.4 反 AI 加戏纪律

如果发现 AI 在某个阶段偷偷加了不属于该阶段的产物：

| 阶段 | 允许产物 | 严禁出现 |
|---|---|---|
| ① PRD | PRD.md | Python 代码、SQL、API 路径 |
| ② ARCH | ARCH.md | Python 代码、完整 SQL |
| ③ SDD | SDD.md + TEST.md | Python 代码（伪代码可以） |
| ④ IMPL | src/ 全部代码 | 未在 SDD 中的新接口 |
| ⑤ RETRO | OVERVIEW.md + FEATURE.md | 新增功能、未在代码中的 API |

**应对话术**（直接复制给 AI）：

```
「请严格按本阶段范围输出，禁止新增未在 X.md 中定义的内容。
如有超出范围的发现，请明确指出哪里超纲了，等我确认后再处理。」
```

---

## 四、5 阶段时间分配（90 分钟课堂版）

| 时段 | 阶段 | 关键动作 | 教师巡查 |
|---|---|---|---|
| 0-5 min | 课前 | 讲解 5 阶段流程图 | 确认 TRAE 已加载 Skill |
| 5-20 min | ① PRD | /prd → 反向问答 → PRD.md | 抽查用户故事格式 |
| 20-35 min | ② HLD | /hld → ARCH.md | 抽查技术选型表 |
| 35-55 min | ③ SDD+TEST | /sdd → 双产出 | 抽查 TEST.md curl 命令能否跑通 |
| 55-80 min | ④ IMPL | /impl + Agent 模式 | **重点巡查代码 diff，避免 AI 加戏** |
| 80-90 min | ⑤ RETRO | /retro → 双产出 | 对比学生自己写的 FEATURE 与 AI 写的，发现盲区 |

---

## 五、完整示例：以「图书管理系统」为例

### 阶段 ① 触发
```
学生：/prd 我想做一个图书管理系统
      业务背景：大学图书馆，每天借还书 200+ 次，目前用 Excel 记录易出错
      想做一个 Web 系统，读者能查书/借书/还书，管理员能录入新书/管理读者
```

### AI 反向问的 5 个问题（典型）
```
1. 系统是否需要支持多个校区/分馆？
2. 一本书可以被多人同时借吗？还是单人借阅？
3. 借书期限是多少天？过期如何处理？
4. 读者是否有预借/预约功能？
5. 是否需要与校园一卡通系统对接？
```

### 学生回答示例
```
1. 先不支持，单校区
2. 单人借阅，一人一书
3. 30 天，过期可续借 1 次 15 天
4. 不需要
5. 不需要
```

### 阶段 ① 产物 PRD.md（节选）
```markdown
# 图书管理系统 - PRD

## 二、用户角色与用户故事
- US-001（P0）作为读者，我想要通过学号查询图书，以便快速找到目标书籍
- US-002（P0）作为读者，我想要借书并获得 30 天借期，以便充分利用资源
- US-003（P0）作为管理员，我想要录入新书信息，以便新书能及时被借阅
- US-004（P1）作为管理员，我想要查看借阅排行榜，以便采购决策

## 三、功能需求清单
| 编号 | 名称 | 优先级 |
|---|---|---|
| F-001 | 图书检索 | P0 |
| F-002 | 借书 | P0 |
| F-003 | 还书 | P0 |
| F-004 | 续借 | P1 |
| F-005 | 新书录入 | P0 |
| F-006 | 读者管理 | P0 |
| F-007 | 借阅排行 | P1 |

## 五、范围外
- ❌ 不做多校区
- ❌ 不做预借/预约
- ❌ 不做一卡通对接
- ❌ 不做电子书
- ❌ 不做图书推荐算法
```

（后续阶段产物请参考 `demo-campus-sms/` 下的完整范例）

---

## 六、常见问题与应对

### Q1: AI 跳过 PRD 直接写代码怎么办？
**A**: 坚定地用 `/` 斜杠命令重新触发：
```
我需要先完成 /prd 阶段。请按产品经理角色提问 5 个问题，等我回答后再输出 PRD.md。
```

### Q2: AI 写的代码跑不起来怎么办？
**A**: 不要自己硬改，让 AI 改：
```
quick_test.py 跑失败了，错误是：粘贴完整堆栈
请修复代码后重新自测，贴出完整输出。
```

### Q3: AI 加了 SDD 没有的接口怎么办？
**A**: 严厉警告并要求删除：
```
我对照 SDD.md 检查了你的代码，发现以下接口不在 SDD 范围内：
- /api/user/change-password
- /api/user/avatar
请删除这两个接口及对应代码。如果 SDD 确实遗漏了，先停下来告诉我，由我决定是否回 SDD 阶段补充。
```

### Q4: 一阶段卡了 30 分钟怎么办？
**A**: 果断回退到上一阶段：
```
「我现在的 /sdd 阶段产出有问题（说明问题），决定回到 /hld 重新设计。请帮我把 ARCH.md 中的 X 部分修改为 Y。」
```

### Q5: 项目时间不够怎么办？
**A**: 砍范围，不砍流程：
- 把 P0 砍到 3 个，P1/P2 全部砍掉
- 但 5 个阶段一个都不能少

---

## 七、考核标准（教师参考）

### 优秀（90+）
- 5 个文档齐全，每份 ≥200 字有实质内容
- 代码 100% 在 SDD 范围内
- quick_test.py 全部通过
- OVERVIEW.md 的偏差清单诚实填写
- FEATURE.md 能让新同学 5 分钟跑起来

### 良好（75-89）
- 5 个文档齐全，但部分内容较薄
- 代码 90%+ 在 SDD 范围内（少量加戏）
- quick_test.py 通过率 ≥80%
- 偏差清单填写不完整

### 及格（60-74）
- 缺少 1-2 份文档
- 代码有部分不在 SDD 范围
- quick_test.py 通过率 ≥60%
- 偏差清单只写「无偏差」

### 不及格（<60）
- 跳过任一阶段直接写代码
- quick_test.py 通过率 <60%
- 文档内容明显是 AI 生成未人工 review

---

## 八、下一步学习路径

完成本工作流后，你可以：
1. **加阶段**：在 `.trae/skills/` 下新建 `deploy/SKILL.md`，加第 6 阶段部署
2. **换技术栈**：把 Skill 中的「Python Flask」改成「Java Spring Boot」，流程同样适用
3. **进真实项目**：到企业实习时，把 5 阶段工作流当作团队规范推进
4. **学更深的 AI 协作**：阅读 Anthropic 官方文档的「Prompt Engineering」章节

---

## 九、附录

### 附录 A：5 阶段 Skill 文件清单
- `.trae/skills/prd/SKILL.md`
- `.trae/skills/hld/SKILL.md`
- `.trae/skills/sdd/SKILL.md`
- `.trae/skills/impl/SKILL.md`
- `.trae/skills/retro/SKILL.md`

### 附录 B：5 阶段 Agent 文件清单
- `.trae/agents/pm/AGENT.md`
- `.trae/agents/architect/AGENT.md`
- `.trae/agents/tech-lead/AGENT.md`
- `.trae/agents/developer/AGENT.md`
- `.trae/agents/tech-writer/AGENT.md`

### 附录 C：demo-campus-sms 目录
- 5 个 docs 完整范例
- src/ 完整可运行代码
- init_db.sql + requirements.txt + quick_test.py

### 附录 D：相关讲义
- `01_AI辅助前后端综合编程实战教学文档.md`
- `02_AI辅助需求分析与系统架构设计教学文档.md`
- `03_高效Prompt提示词工程与AI高质量编码教学文档.md`
- `04_系统全链路性能优化与第三方接口数据集成教学文档.md`
- `05_项目全流程交付与工程化实战教学文档.md`

---

## 十、附录 E：为什么是 5 阶段而不是 3 阶段？

> 本节对比主流框架，回答「AI-SDD 为什么比 GitHub Spec Kit 多 1 个阶段」。

### 主流框架阶段数对比

| 框架 | 阶段数 | 阶段清单 |
|---|---|---|
| Aider | 2 | Plan → Build |
| GitHub Spec Kit | 4 | Specify → Plan → Tasks → Implement |
| **AI-SDD（本工作流）** | **6** | **init → prd → hld → sdd → impl → review → retro** |
| BMAD-METHOD | 4 | Analysis → Planning → Solutioning → Implementation |

### 为什么不能更少？

**3 阶段的方案**：prd → 代码 → 文档。看起来最快，实际问题：
- ❌ 跳过架构直接写代码 → 经常推倒重来
- ❌ 跳过测试设计 → 写完代码发现没考虑边界
- ❌ 没有显式需求文档 → AI 自行脑补需求

**AI-SDD 的 6 个阶段不可省略的理由**：

| 阶段 | 为什么不可省 |
|---|---|
| init | 没有它，学生卡在第一步：项目叫啥？用啥技术栈？ |
| prd | 没有它，AI 不知道「做什么」「给谁做」「做到什么程度」 |
| hld | 没有它，AI 不知道「用什么技术」「数据怎么存」「接口长啥样」 |
| sdd | 没有它，AI 写代码没边界（具体函数签名、参数类型、异常码） |
| impl | 这是工程产出，没有它工作流没有意义 |
| review | 没有它，AI 写的安全漏洞 / 性能问题没人把关 |
| retro | 没有它，下一个项目无法复用经验，新同学无法上手 |

### 为什么不能更多？

如果拆成 10+ 阶段（如每个功能单独一阶段），问题：
- ❌ 学生认知负担过重
- ❌ 阶段间切换成本高（每次要重新让 AI 加载上下文）
- ❌ 教学场景不需要那么细

**6 阶段是经过权衡的最优解**：既要避免「一步到位」的混乱，也要避免「流程过度工程化」的低效。

---

## 十一、附录 F：为什么强制每阶段 git commit？

> 本节回答「为什么要这么死板？commit 一次不行吗？」

### 不 commit 会怎样？

**场景**：学生一个上午做完所有 5 个阶段，发现 impl 阶段有个 SQL 注入漏洞，但不知道是哪个版本引入的。
- ❌ 想 `git diff` 看历史？没有，因为没 commit
- ❌ 想 `git revert` 回滚？没有，因为没 commit
- ❌ 想让老师看是哪里出错？只能贴整段代码
- ❌ 第二天想接着做？忘了昨天做到哪了

### 强制每阶段 commit 的 4 个好处

1. **可追溯**：每个阶段都有 commit hash，知道是哪个版本出问题
2. **可回滚**：impl 阶段发现 SDD 错了，可以 `git revert` 回 /sdd 阶段
3. **可对比**：教师可以 `git diff` 看学生每阶段提交的差异
4. **可分级**：commit message 含阶段 emoji（🎯📋🏗️📐💻🔍📚），老师一眼看出是否完成

### commit message 模板

来自 `.trae/rules.md`：

```
{{emoji}} {{阶段名}}：{{一句话描述}}

{{可选：详细说明}}
```

### 错误 commit message 示范

```
❌ "update"
❌ "fix bug"
❌ "完成"
❌ "1"
```

### 正确 commit message 示范

```
✅ 📋 /prd：完成图书管理系统 PRD，含 4 条用户故事
✅ 🏗️ /hld：完成架构设计，3 张表 + 5 个 API
✅ 📐 /sdd：完成详细设计 + 12 个测试用例
✅ 💻 /impl：实现 5 个 API，quick_test 通过
✅ 🔍 /review：发现 2 个 P0（SQL 注入）已修复
✅ 📚 /retro：完成架构复盘 + 功能解读
```

### 教师巡查脚本

```bash
# 看学生是否按节奏 commit
git log --oneline | head -10

# 期望看到 5-7 条 commit，含 5 个不同 emoji
# 看到「update」「fix bug」等模糊 message → 退回重做
```

---

## 十二、附录 G：AI 编程 vs 传统编程的本质区别

> 本节回答「用 AI 写代码，是不是就不用学编程了？」

### 三个根本区别

| 维度 | 传统编程 | AI 编程 |
|---|---|---|
| **角色定位** | 程序员 = 代码生产者 | 程序员 = **规格制定者 + 验收者** |
| **核心技能** | 语法、算法、调 bug | **需求拆解、AI 对齐、契约定义** |
| **质量保证** | 自己 review 自己代码 | **契约（SDD）是合同，AI 是执行者** |

### 类比

**传统编程** ≈ 自己盖房子
- 你要会砌砖、刷墙、布线
- 错了只能自己拆了重盖
- 慢但可控

**AI 编程** ≈ 你当包工头，雇 AI 工人盖房子
- 你不用会砌砖，但要会**写图纸**（SDD）
- 你不用会布线，但要会**验收**（review + quick_test）
- 快但需要**契约管理**

### AI 编程时代的核心能力

不是「写代码」，而是：

1. **需求拆解**：把模糊需求拆成可验收的功能点（PRD）
2. **规格定义**：把功能点拆成接口契约（SDD）
3. **AI 对齐**：让 AI 严格按契约输出，不超纲（⚠️ 很多人栽在这里）
4. **质量验收**：跑 quick_test、review P0、要求 AI 修复（不能让 AI 自评）

### 一个反直觉的事实

> 在 AI 编程时代，「**会写代码**」反而是最不重要的能力。

为什么？
- AI 会写所有常见代码（CRUD、API、SQL、前端）
- AI 写的代码不一定对，但通常语法正确
- 真正的瓶颈是「**你能不能把需求说清楚**」

### 案例对比

**同一个项目「图书管理系统」**：

| 学生类型 | 5 小时后的产出 |
|---|---|
| 不会写代码但会写 PRD | 5 份规范文档 + 1 个可运行 demo（AI 写的） |
| 会写代码但不会写 PRD | 1 个能跑但不符合需求的 demo + 改了 5 遍 |

### 给学生的 3 个具体建议

1. **不要练「打字速度」，要练「提问精度」**
   - 把「帮我写个登录」改成「帮我写个支持邮箱密码登录、密码 SHA-256 加盐、Token 24h 过期、错误 3 次锁定 10 分钟的接口」

2. **不要被 AI 的「自信」骗到**
   - AI 写完代码说「应该没问题」≠ 真没问题
   - 永远跑 quick_test，永远看 REVIEW.md

3. **不要追求「一次完美」，追求「每步可验收」**
   - SDD 写得越细，AI 实现越准
   - 每阶段对照自检清单，能在 5 分钟内发现偏差

### 总结一句话

> **AI 不会取代程序员，但「会用 AI 的程序员」会取代「不会用 AI 的程序员」。**
> 学会写规格（PRD/ARCH/SDD）比学会写代码更重要。

---

## 十三、附录 H：术语对照表

| 术语 | 英文 | 解释 |
|---|---|---|
| AI-SDD | AI Specification-Driven Development | 本工作流的方法论 |
| Skill | Skill | TRAE 的可加载指令包 |
| Agent | Agent | TRAE 的角色人设 |
| Constitution | 宪法 | 全局原则文件 `.trae/constitution.md` |
| PRD | Product Requirements Document | 产品需求文档 |
| HLD | High-Level Design | 架构设计文档 |
| SDD | Software Design Description | 详细设计文档 |
| Blueprint | 蓝图 | Flask 的模块化路由机制 |
| Token | 令牌 | 登录态凭证（教学用内存存储） |
| 偏差清单 | Deviation List | OVERVIEW.md 中记录实现 vs 设计差异的章节 |
| 自检清单 | Self-Check Checklist | 每个 SKILL.md 末尾的检查项 |

---

## 十四、AI 协作素养（让 AI 替你做更多事）

> 本节回答「AI 不靠谱怎么办？」

### A1：何时该换模型/工具

不是所有任务都适合用同一个 AI/模型。

| 任务 | 推荐 | 理由 |
|---|---|---|
| 简单问答 | 任何模型 | 速度优先 |
| 写 PRD/文档 | Claude Sonnet | 长文本理解好 |
| 复杂架构设计 | Claude Opus / GPT-4 | 推理能力强 |
| 长上下文（>50K 字） | Claude（200K 上下文） | 不会丢上下文 |
| 写代码 | Claude Sonnet / GPT-4 | 代码质量稳 |
| Debug | Claude Opus | 能看长堆栈 |
| 中文写作 | Claude / 通义千问 / 文心 | 中文地道 |
| 图像理解 | GPT-4V / Claude 3 Vision | 多模态 |

**TRAE 默认模型**：通常自带 Claude 系列 / GPT-4，无需配置。

### A2：如何让 AI 自检

**技巧 1：在 Prompt 末尾加自检指令**
```
完成前请按以下清单逐项打勾：
- [ ] 接口都走 utils/response.py？
- [ ] 所有 SQL 用 %s 参数化？
- [ ] 错误捕获后 return 友好提示？
完成后告诉我哪些 ✓ 哪些 ✗。
```

**技巧 2：让 AI 扮演评审员**
```
请你扮演资深 Code Reviewer，对刚写的代码按以下维度评审：
1. 安全漏洞（SQL 注入、XSS、密码明文）
2. 性能瓶颈（N+1 查询、缺失索引）
3. 代码风格（命名、注释、函数长度）
每发现一个问题，给文件路径+行号+修复建议。
```

**技巧 3：用「如果...请停下来」**
```
实现时如果遇到以下情况，立即停下来问我，不要自己决定：
- SDD 中某个参数类型不明确
- SDD 中某个边界条件没说
- 你想新增 SDD 没定义的接口
```

### A3：如何处理 AI 幻觉

**AI 幻觉的 3 种典型表现**：
1. **编造 API**：声称「Flask 有 xxx 内置函数」但其实没有
2. **编造库版本**：说「flask-jwt-extended>=2.0」但实际最新版是 1.x
3. **编造命令**：声称「npm install xxx --save-dev」但该包不存在

**应对 4 个铁律**：

1. **永远验证 AI 写的 SQL**：复制到 MySQL 客户端跑一遍
2. **永远验证 AI 写的命令**：先 `pip search xxx` 或 `npm view xxx` 确认存在
3. **永远验证 AI 写的 import**：跑 `python -c "import xxx"` 看是否报错
4. **永远跑 quick_test.py**：不让 AI 自评，让代码自己证明

**Prompt 模板**：
```
你给的方案我需要验证，请：
1. 列出所有 import 名称
2. 列出所有 pip install 的包名
3. 列出所有 bash 命令
我会逐个验证后再采纳。
```

### A4：什么时候该放弃 AI 自己写

AI 不是万能的，以下场景 AI 表现糟糕，需要**自己写**：

| 场景 | 原因 | 应对 |
|---|---|---|
| 诡异的运行时 bug | AI 容易在错误方向迭代 | 自己调试，定位根因后再让 AI 改 |
| 性能调优 | 需要 profiler 数据 | 先 profile，再让 AI 优化 |
| 公司内部框架 | AI 知识截止后没见过 | 自己写或参考公司文档 |
| 安全审计 | 需要威胁建模 | 用专业工具，让 AI 辅助 |
| 复杂状态机 | AI 容易遗漏边界 | 自己设计状态图，让 AI 翻译成代码 |
| 1-2 行代码 | 比写 prompt 还慢 | 直接写 |

**判断标准**：
> 如果 prompt 比代码长，就自己写。

### A5：AI 协作的 5 个最佳实践

1. **一次只问一件事**：避免大而全的 prompt
2. **提供具体例子**：比抽象描述有效 10 倍
3. **告诉 AI「为什么」**：让 AI 理解意图，输出更准
4. **让 AI 复述你的需求**：发现理解偏差早
5. **保存好 prompt**：复用率高的 prompt 存到 `rules.md`

### A6：常见 AI 协作陷阱

| 陷阱 | 表现 | 应对 |
|---|---|---|
| 「AI 写啥用啥」 | 不 review 直接 commit | 永远跑 quick_test |
| 「让 AI 改到完美」 | 迭代 10+ 次还在改 | 宪法：每阶段 ≤ 3 次迭代 |
| 「AI 自信就信」 | AI 说「应该没问题」就放过 | 失败要可见（贴堆栈） |
| 「复制 AI 给的全部代码」 | 不懂原理直接复制 | 自检清单强制理解 |
| 「AI 跳过阶段」 | AI 直接给代码不写 PRD | 用 Skill 强制约束 |

---

## 十五、附录 I：团队模式（3 个学生做 1 个项目）

> 适合「小组作业」或「团队项目」场景。

### I.1 团队角色分配

```
学生 A —— 架构组
  职责：/init + /prd + /hld
  产出：docs/PRD.md + docs/ARCH.md

学生 B —— 开发组
  职责：/sdd + /impl
  产出：docs/SDD.md + docs/TEST.md + src/

学生 C —— 测试+文档组
  职责：/review + /retro + /deploy
  产出：docs/REVIEW.md + docs/OVERVIEW.md + docs/FEATURE.md + 部署
```

### I.2 Git Flow（分支策略）

```
main          ─── 受保护的，只有 PR 能合并
  │
  ├─ feat/prd-a      ← 学生 A 的分支
  │     └─ 完成 PRD.md → PR 到 main
  │
  ├─ feat/sdd-b      ← 学生 B 的分支
  │     └─ 完成 SDD.md → PR 到 main
  │
  └─ feat/review-c   ← 学生 C 的分支
        └─ 完成 REVIEW.md → PR 到 main
```

### I.3 PR 流程（Code Review）

每阶段产物进 main 前必须有至少 1 人 review：

```bash
# 学生 A 完成 PRD.md 后
git checkout -b feat/prd-a
git add docs/PRD.md
git commit -m "📋 /prd：完成图书管理系统 PRD"
git push origin feat/prd-a

# 在 GitHub 上创建 PR，指定 B 和 C review
# B review 通过 → merge 到 main
# C review 通过 → merge 到 main
```

### I.4 冲突解决

如果两个学生改了同一文件：

```bash
# 拉取最新 main
git checkout feat/你的分支
git pull origin main
# 解决冲突（VSCode 会高亮冲突区）
git add .
git commit -m "merge: 解决与 main 的冲突"
git push
```

### I.5 跨阶段契约检查

每阶段产物交接时，下一阶段的学生必须检查：

```
/prd → /hld 交接：
  □ PRD 中所有 P0 功能都被 ARCH 接口清单覆盖？
  □ PRD 的非功能需求都被 ARCH 的技术选型满足？

/hld → /sdd 交接：
  □ SDD 中每个模块的接口签名与 ARCH 一致？
  □ SDD 中每个 API 的请求/响应与 ARCH 契约一致？

/sdd → /impl 交接：
  □ SDD 中每个 API 都有 TEST 用例？
  □ SDD 中算法伪代码没有歧义？

/impl → /review 交接：
  □ quick_test.py 全部通过？
  □ 所有 SQL 都用 %s 参数化？

/review → /retro 交接：
  □ P0 问题全部修复？
  □ 架构偏差清单如实填写？
```

### I.6 团队协作的 3 大纪律

1. **每天同步 5 分钟**：昨天做了什么 / 今天计划 / 卡在哪里
2. **PR 必须 1 人 review**：不能自己 PR 自己 merge
3. **文档先于代码**：架构组没出 PRD，开发组不准动 SDD

### I.7 教师巡查

```
1. 看 git log：每个 PR 都有 review 记录
2. 看 issues：是否有「卡点」「歧义」类问题被记录
3. 看 demo：最终演示是否能跑
4. 看 FEATURE.md：是否完整（团队文档比单人更重要）
```

### I.8 反模式（团队中必须避免）

- ❌ 一个人做完全部，其他两人挂名
- ❌ 跳过 review 直接 merge
- ❌ 各自改各自的，最后合并不了
- ❌ 文档不写完就写代码（团队项目尤其要纪律）

---

> 📌 **本讲义与课程组已有 5 份讲义（01~05）配合使用**。本讲义偏「流程纪律」，01~05 偏「技术深度」，两者结合形成完整的 AI 辅助开发能力体系。
