# AI-SDD 5 阶段工作流（VSCode + TRAE AI 插件版）

> **Specification-Driven Development** —— 让 AI 严格按 5 个阶段的产出推进项目，杜绝「直接帮我写完」式的失控开发。
> 配套讲义：`教学文档/06_AI辅助SDD五阶段工作流.md`
> 配置说明：`配置说明.md`

---

## 快速开始（5 分钟）

### 1. 拿到本分发包
```bash
git clone <本仓库地址>
# 或下载 ZIP 解压
```

### 2. 复制 .trae 到你的项目
```bash
cp -r AI-SDD-Workflow-Pack/.trae /path/to/your-project/
cd /path/to/your-project
```

### 3. 在 TRAE 中加载 5 个 Skill
VSCode → TRAE 对话面板 → 设置 → Custom Skills → 依次导入 `.trae/skills/{prd,hld,sdd,impl,retro}/`

### 4. 启动 5 阶段工作流
在 TRAE 对话框输入：
```
/prd 我想做一个图书管理系统，业务背景是...
```
按提示走完 5 个阶段即可。

---

## 目录速查

| 文件/目录 | 作用 |
|---|---|
| `配置说明.md` | 教师/学生的 TRAE 配置详细步骤（必读） |
| `教学文档/06_AI辅助SDD五阶段工作流.md` | 学生必读讲义 |
| `.trae/skills/` | 5 个 Skill 配置文件（TRAE 斜杠命令） |
| `.trae/agents/` | 5 个 Agent 配置文件（TRAE 角色人设） |
| `demo-campus-sms/` | 完整 demo 范例（学生参照用） |

---

## 5 阶段工作流一览

```
讲义需求
   │
   ▼ /prd         （产品经理 Agent）         → docs/PRD.md
   │
   ▼ /hld         （架构师 Agent）           → docs/ARCH.md
   │
   ▼ /sdd         （技术负责人 Agent）       → docs/SDD.md + docs/TEST.md
   │
   ▼ /impl        （开发工程师 Agent）       → src/ 完整代码（Agent 模式）
   │
   ▼ /retro       （技术作家 Agent）         → docs/OVERVIEW.md + docs/FEATURE.md
```

每一阶段都必须：
- ✅ 严格按顺序，不许跳
- ✅ 产物 git commit 一次
- ✅ 对照 SKILL.md 中的「自检清单」
- ✅ 输出「✅ XXX 已完成」后停下，等学生确认

---

## 适用场景

✅ **适合**：
- 初学者学完 Python 基础后第一个全栈项目
- 课程作业 / 毕业设计 / 培训项目
- 团队多人协作（统一流程减少风格差异）

⚠️ **不适合**：
- 已经有完整产品文档的成熟项目
- 一两小时就要交付的紧急 demo（流程成本太高）
- 非 Python / 非 Flask 技术栈（需修改 Skill 内容）

---

## 🧩 不只是开发：如何用 `/make-workflow` 设计你自己的 AI 工作流

AI-SDD 不只是开发流程。它本身是一个**可复用的工作流模式**：
`5 阶段 + Skill + Agent + Constitution + Demo + 教学配套`

如果你想设计**任何领域**的 AI 辅助工作流（不只是编程），可以用 `/make-workflow` 元 Skill：

### 它能帮你做什么

| 场景 | 输入 | 输出 |
|---|---|---|
| 想做产品 PRD 工作流 | 「我想让产品经理 1 小时产出 PRD」 | 完整 Skill + Agent 设计 |
| 想做每日站会工作流 | 「团队每天 5 分钟对齐进度」 | `/standup` Skill + Scrum Master Agent |
| 想做论文写作工作流 | 「导师批改论文太慢」 | 5 阶段论文工作流 |
| 想做 Bug 修复工作流 | 「线上 bug 修复流程混乱」 | Triage → 修复 → Review 工作流 |

### 3 步使用 `/make-workflow`

```
Step 1：触发
   在 TRAE 对话框输入：/make-workflow

Step 2：回答 5 问
   AI 会问你 5 个必问题：核心问题 / 目标用户 / 使用工具 / AI 角色 / 复杂度

Step 3：获得完整设计
   AI 输出 10 节标准设计文档（动机 → 阶段 → Skill → Agent → Constitution → Demo）
   你可以选择：自实现 / 让 AI 生成完整文件 / 修改设计
```

### 已用 `/make-workflow` 创建的工作流示例

| 工作流 | 触发命令 | 用途 |
|---|---|---|
| 每日站会 | `/standup` | 团队 5 分钟对齐进度（演示用，见 `.trae/skills/daily-standup/`） |
| AI-SDD 开发 | `/init` `/prd` 等 | 本工作流本身就是用 `/make-workflow` 设计思想的产物 |

### 元 Skill 位置

```
.trae/skills/make-workflow/SKILL.md    ← 元 Skill（帮你设计工作流）
.trae/agents/workflow-architect/AGENT.md ← 元 Agent（资深工作流架构师）
```

---

## 维护

- 修改 Skill：直接编辑 `.trae/skills/<name>/SKILL.md`，TRAE 通常自动热重载
- 新增 Skill：复制现有 Skill 目录改名，修改 frontmatter 的 `name` 和 `description`
- **设计新工作流**：直接调用 `/make-workflow` 元 Skill
- 反馈问题：联系课程教师或在仓库提 Issue

---

## 许可与署名

本工作流基于开源理念设计，可自由用于教学。
教学文档与配置文件 © 2026 课程组。

**核心理念**：AI 不会取代工作流设计师，但「会用 AI 设计工作流的人」会取代「不会用 AI 的人」。
学会设计工作流，比学会遵循工作流更有价值。
