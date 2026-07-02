# hello-demo - 架构复盘文档

> 生成日期：2026-06-21
> 阶段：⑤ /retro
> 阅读对象：第一次接触 AI-SDD 工作流的学生

---

## 一、实际架构

整个项目就 1 个文件 `src/app.py`（30 行）：

```
Browser → Flask app.py → MySQL (counter 表)
```

**没有**：
- ❌ Blueprint（单文件不需要）
- ❌ 配置文件（DB_CONFIG 直接写在 app.py）
- ❌ 工具类（10 行代码不需要拆）
- ❌ 日志（Flask 自带足够）
- ❌ 鉴权（无登录）

**为什么能这么精简**：
- PRD 中只有 1 个 P0 功能（计数器），撑不起复杂结构
- 教学项目优先可读性，不是工程规范

---

## 二、关键设计决策

### 2.1 为什么把 DB_CONFIG 写在 app.py 而不抽 config.py？
- 30 行代码不需要拆文件
- 学生一眼能看完整个项目
- 真要做生产：抽到 `config.py`

### 2.2 为什么 counter 表只有 1 行（id=1）？
- 本项目只有 1 个全局计数器
- 用 `INSERT IGNORE` + `WHERE id=1` 保证只有一行
- 真要多计数器：拆成自增 id 的多行

### 2.3 为什么不用 `conn.commit()` 包裹 try？
- `UPDATE + SELECT` 在同一连接同一事务，默认 autocommit=False
- 用 try/finally 保证 conn.close()
- 真要严谨：加 `try/except/finally`，rollback 后 re-raise

### 2.4 为什么不做错误处理？
- 教学项目：让异常抛出，学生能看到完整堆栈
- 生产项目：必须捕获并返回友好提示

---

## 三、与 SDD.md 的偏差

**无偏差**。代码 100% 按 SDD 实现。

---

## 四、可改进项

| 改进项 | 优先级 | 工作量 | 收益 |
|---|---|---|---|
| 加 try/except 处理 MySQL 连接失败 | 中 | 0.5h | 友好错误提示 |
| 拆 config.py + db.py | 低 | 0.5h | 演示模块化 |
| 加 `/api/reset` 重置计数（仅 dev） | 低 | 0.2h | 测试便利 |
| 加单元测试（pytest） | 低 | 1h | 回归保障 |
| 加 Dockerfile 一键启动 | 低 | 0.5h | 部署演示 |

---

## 五、学习建议

完成本项目后，下一步：
1. 把 counter 改成**多用户**版本（加 sys_user 表）
2. 把单一计数器改成**多计数器**（支持创建多个 counter）
3. 把数据从 MySQL 改成 **SQLite**（对比两种数据库的差异）

---

## 六、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Writer |
