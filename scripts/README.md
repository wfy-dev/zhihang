# scripts 目录说明
- 用途：存放自动化脚本（构建、检查、部署、清理等）。
- 规则：脚本名应体现用途，执行前需说明输入与风险。
- 目录：
  - `db/`：数据库初始化与迁移基线脚本（MySQL 来源 + PostgreSQL 执行版本）

当前脚本：
- `bootstrap.sh`：首次拉取后的一键初始化（检查环境 + 生成 `.env`）
- `doctor.sh`：检查关键工具与版本
- `setup-env.sh`：批量从 `.env.example` 生成缺失的 `.env`

数据库相关：
- `db/mysql/zhihang.mysql.source.sql`：MySQL 导出来源（参考）
- `db/postgresql/001_init_schema.sql`：PostgreSQL 初始化脚本（实际执行）
- `db/README.md`：数据库脚本使用说明
