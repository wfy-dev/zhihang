# api-gateway（后端 API 网关）
- 负责人：陈虹汛
- 主要范围：求职者端/HR端本地联调接口、简历解析最小闭环、画像存取
- 当前子模块：
  - `app/main.py`：FastAPI 路由入口
  - `app/parser.py`：简历文本规则解析
  - `app/storage.py`：画像本地持久化
