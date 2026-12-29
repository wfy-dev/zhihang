# 开发前期任务清单

## 已完成

- [x] 阅读组长提供的分工、协作规范、仓库结构说明。
- [x] 明确 fy 负责 `algorithms/recommendation/learning/`。
- [x] 提取 `.env.example` 环境变量模板。
- [x] 准备 Windows 与 Bash 启动检查脚本。
- [x] 准备 Gitee 协作流程文档。
- [x] 准备 fy 模块 Issue 拆分清单。
- [x] 准备学习推荐接口草案。
- [x] 准备 Issue 和 MR 模板。

## 需要向队长确认

- [ ] Gitee 仓库 URL。
- [ ] 你是否已经被加入仓库成员。
- [ ] 默认开发分支是否为 `develop`。
- [ ] 首批 Issue 是否由队长创建，还是你自己创建。
- [ ] `shared/contracts` 是否已经有用户画像、岗位要求、学习资源字段定义。
- [ ] 学习资源库是否已经存在，还是先用 mock 数据。
- [ ] 前端需要的学习资源卡片字段。

## 获取仓库后第一天建议流程

1. 克隆仓库。
2. 切到 `develop` 并拉取最新代码。
3. 运行 `powershell -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1`。
4. 创建或认领第一个 Issue。
5. 创建 `feature/fy/learning-rec-<issue号>`。
6. 只改自己负责模块和必要文档。
7. 提交一个小 MR，让队长先确认目录和接口方向。

## 不建议现在做

- 不要直接实现复杂模型。
- 不要直接改 `shared/` 下公共协议，除非队长确认。
- 不要把本地 `.env`、数据库文件、缓存文件提交到仓库。
- 不要直接 push 到 `main` 或 `develop`。

