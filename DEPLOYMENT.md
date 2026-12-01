# Hago 评审部署

- GitHub 仓库为 [meiliyitian2020-cyber/hago-website-preview](https://github.com/meiliyitian2020-cyber/hago-website-preview)，分支为 `main`。
- GitHub Pages 发布目录为 `dist`。[部署运行](https://github.com/meiliyitian2020-cyber/hago-website-preview/actions/runs/46608276428)发布了提交 `1aea9f06aa87c920bcc952fc18f9cc7192d94671`。
- [匿名中文评审页](https://meiliyitian2020-cyber.github.io/hago-website-preview/?lang=zh)于 2026-12-01 用新的浏览器会话验证。1440×900 与 390×844 均返回 HTTP 200，成功加载品牌标识和占位媒体。最终匿名 HTTP 响应的 HTML 与仓库发布内容一致。另验证了移动菜单、联系入口及充值未配置时的提示。
- 离线包位于 `deliverables/hago-offline.zip`。已重新解压，并在浏览器离线模式验证首页、媒体和正式协议路由。
- GitHub Pages 由 `.github/workflows/pages.yml` 发布。部署工作流在 `main` 上的 `dist` 或工作流变更后运行，交接文档变更可单独提交。
