# 就业服务智能体命题交付说明

## 1. 命题覆盖

本项目已基于公共就业数据集构建就业服务智能体，服务对象覆盖求职者、用工企业和管理端。

- 求职者端：支持自然语言表达求职意向，生成意图解析、技能画像、岗位推荐、政策推荐和职业行动建议。
- 企业 HR 端：支持自然语言岗位需求解析，生成标准化岗位草稿；支持企业画像、公共人才库候选人主动推荐和匹配分析。
- 管理端：提供公共数据规模、重点群体、政策规则、数据质量和智能服务能力闭环概览。

## 2. 公共数据资源

数据目录：

`/Volumes/Extreme SSD/zhihang/人工智能创业大赛-就业数据+关联文件数据明细`

已导入 PostgreSQL 数据库 `zhihang`：

- `employment_record_1`：公共就业基础台账，10000 条。
- `employment_record_2`：公共就业详细服务台账，10000 条。
- `employment_policy_rules`：就业政策规则，5 条。

相关脚本：

- `scripts/import_public_employment_data.py`：导入就业表 1、就业人员信息 2。
- `scripts/db/postgresql/007_create_employment_public_data_tables.sql`：创建公共就业数据表。
- `scripts/db/postgresql/008_seed_employment_policy_rules.sql`：政策规则与官方来源链接。
- `scripts/db/postgresql/009_seed_employment_agent_demo_jobs.sql`：智能体演示企业、岗位、画像、认领数据。

## 3. 后端能力

核心实现：

`apps/api-gateway/app/employment_agent.py`

主要能力：

- 意图识别：解析岗位方向、城市、薪资、通勤偏好、技能关键词。
- 技能画像：融合平台简历、求职者画像和已认领公共就业数据。
- 岗位匹配：按岗位方向、技能、城市、薪资区间计算匹配度并输出差距建议。
- 政策推送：按高校毕业生、登记失业、就业困难、培训意愿、未参保等标签精准匹配政策。
- 岗位解析：把 HR 自然语言岗位需求转成标准化岗位信息。
- 候选人推荐：基于公共人才库的技能、学历、薪资档位、就业状态和重点群体标签生成候选人推荐。
- 企业画像：按企业岗位库统计招聘方向、城市、技能需求和近期投递。

## 4. API 清单

Python API Gateway：

- `POST /api/employment-agent/jobseeker/chat`
- `POST /api/employment-agent/hr/job-draft`
- `POST /api/employment-agent/hr/candidate-recommendations`
- `GET /api/employment-agent/hr/company-profile`
- `GET /api/employment-agent/admin/overview`

Java 管理端：

- `GET /api/admin/employment-agent/overview`

## 5. 演示账号与链路

求职者：

- URL：`http://127.0.0.1:5173/login`
- 账号：`ui_jobseeker / 123456`
- 演示话术：`我想找一份离家近的会计工作，最好在贵阳，薪资6k到9k，可以参加培训`
- 预期：首位推荐 `会计助理`，展示政策推送和公共数据画像。

HR：

- URL：`http://127.0.0.1:5174/login`
- 账号：`ui_hr / 123456`
- 演示话术：`招聘会计一名，贵阳，本科，熟悉Excel、纳税申报和财务软件，薪资6k-9k`
- 预期：生成标准化岗位草稿，可继续推荐公共人才库候选人。

管理端：

- URL：`http://127.0.0.1:5175/login`
- 账号：`admin / admin123`
- 入口：外部就业数据 / 就业智能体支撑中心
- 预期：展示 10000 + 10000 公共数据、5 条政策规则、重点群体和服务能力闭环。

## 6. 一键验收

在项目根目录执行：

```bash
python3 scripts/verify_employment_agent.py
```

脚本会验证：

- Python API 健康检查。
- 求职者登录与智能岗位匹配。
- HR 登录、岗位解析与候选人推荐。
- Java 管理端登录与就业智能体支撑概览。

可通过环境变量覆盖地址：

```bash
ZHIHANG_API_BASE=http://127.0.0.1:8080/api \
ZHIHANG_ADMIN_BASE=http://127.0.0.1:8090/api \
python3 scripts/verify_employment_agent.py
```

## 7. 官方政策来源

当前政策规则已保存官方来源 URL：

- 高校毕业生就业见习：`https://www.gov.cn/banshi/2012-11/29/content_2278416.htm`
- 失业登记服务管理：`https://www.mohrss.gov.cn/xxgk2020/gzk/gz/202112/P020220120380275664522.pdf`
- 就业补助资金管理：`https://www.gov.cn/zhengce/zhengceku/202401/content_6926462.htm`
- 职业技能提升培训：`https://www.gov.cn/zhengce/202503/content_7015738.htm`

## 8. 后续非 UI 可扩展点

- 语义匹配升级：引入向量检索或轻量 Embedding，对岗位需求和公共人才技能做语义召回。
- 政策库扩展：继续接入地区级政策、办理材料、有效期和申请入口。
- 主动推送任务：将候选人推荐从接口触发升级为定时任务，持续监测新登记求职者。
- 数据治理：增加字段缺失率、重复记录、异常薪资档位等质量评分。
