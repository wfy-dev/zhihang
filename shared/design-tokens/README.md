# design-tokens 说明
## 1. 用途
统一管理项目 UI 可复用变量，避免颜色、圆角、动效参数散落在页面代码中。

## 2. 文件
- `zhihang-ui-tokens.json`：设计令牌源文件
- `zhihang-theme.css`：可直接被前端引入的 CSS 变量

## 3. 使用规则
- 新增颜色/动效前先改 token 文件，再在页面引用
- 不允许直接在业务页面硬编码品牌色
- 变更 token 时必须在 MR 描述中注明影响范围
