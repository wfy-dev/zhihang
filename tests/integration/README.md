# integration tests
- 放置跨模块联调与接口集成测试。
- `api_smoke.py`：双端 API 冒烟脚本（求职者 + HR）。

## API 冒烟脚本
- 脚本路径：`tests/integration/api_smoke.py`
- 目标：快速验证登录、看板、列表、待办写入闭环、面经推荐链路。

### 使用方式
1) 准备环境变量（不要把账号密码写进代码）：
   - `JOBSEEKER_ACCOUNT`
   - `JOBSEEKER_PASSWORD`
   - `HR_ACCOUNT`
   - `HR_PASSWORD`
   - 可选：`API_BASE_URL`（默认 `http://127.0.0.1:8080/api`）
2) 执行：
   - `python3 tests/integration/api_smoke.py`
3) JSON 输出（CI 场景）：
   - `python3 tests/integration/api_smoke.py --json-only`
