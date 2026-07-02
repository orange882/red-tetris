# 校园二手交易平台（campus-trade）

> AI-SDD 5 阶段工作流项目

## 简介
校园二手交易平台 —— 让大学生在校内安全、便捷地买卖二手物品，支持多角色（买家/卖家/管理员）和商品发布、搜索、交易等核心功能。

## 技术栈
- 后端：Python 3.10+ / Flask 3.x / PyMySQL
- 数据库：MySQL 8.0
- 前端：HTML + CSS + JavaScript（原生）
- 鉴权：内存 Token + 角色装饰器

## 快速开始
```bash
# 1. 创建虚拟环境
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库
mysql -uroot -p < init_db.sql

# 4. 修改 src/config.py 中的数据库密码

# 5. 启动服务
cd src && python app.py
# → 访问 http://127.0.0.1:8080/
```

## 项目进度
- [x] Stage 0 /init —— 项目初始化
- [ ] Stage ① /prd —— 需求分析
- [ ] Stage ② /hld —— 架构设计
- [ ] Stage ③ /sdd —— 详细设计 + 测试用例
- [ ] Stage ④ /impl —— 代码实现
- [ ] Stage ④.5 /review —— 代码评审
- [ ] Stage ⑤ /retro —— 复盘文档

## 文档索引
- [PRD.md](docs/PRD.md) —— 需求分析
- [ARCH.md](docs/ARCH.md) —— 架构设计
- [SDD.md](docs/SDD.md) —— 详细设计
- [TEST.md](docs/TEST.md) —— 测试用例
- [REVIEW.md](docs/REVIEW.md) —— 代码评审
- [OVERVIEW.md](docs/OVERVIEW.md) —— 架构复盘
- [FEATURE.md](docs/FEATURE.md) —— 功能解读