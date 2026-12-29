# 数据库脚本说明

## 1. 目录结构
- `postgresql/`：PostgreSQL 初始化脚本（团队当前执行版本）

当前文件：
- `postgresql/001_init_schema.sql`：包含完整的数据库结构与种子数据

## 2. 使用原则
- 团队环境基线以 PostgreSQL 为准，后端初始化请使用 `postgresql/001_init_schema.sql`。
- 新增/修改表结构时，优先更新 PostgreSQL 脚本，再同步文档说明。

## 3. 初始化命令（PostgreSQL）
在数据库 `zhihang` 已创建的前提下执行：
- `psql -h 127.0.0.1 -p 5432 -U zhihang -d zhihang -f scripts/db/postgresql/001_init_schema.sql`

## 4. 版本维护约束
- 结构调整必须在同一 MR 中同步更新：
  - `scripts/db/postgresql/001_init_schema.sql`
  - `代码仓库结构说明.md`（如新增目录）
  - 本 README（如执行方式或目录变化）
- 不要在 SQL 脚本中提交本地账号密码或其他敏感信息。
