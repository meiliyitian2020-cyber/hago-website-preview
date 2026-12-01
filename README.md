# Hago 官网评审版

解压 `deliverables/hago-offline.zip` 后打开 `index.html`。站点通过本地资源运行，外部下载、政策原页和充值链接需要网络。

- 构建：安装 Python 3.11+，执行 `python -m pip install -r requirements.txt`，再执行 `python build-aligned.py`。
- HTTP 预览：`python -m http.server 8080 --directory dist`。
- 文案与目的地址分别在 `product-copy.json`、`product-links.json`。通用组件、字体、按钮和下载徽章位于 `source/shared`。
- 首屏资源使用 `placeholder-hero-desktop-{locale}.svg`、`placeholder-hero-mobile-{locale}.svg`，功能资源使用 `placeholder-feature-{1..5}-{locale}.svg`。占位生成和路径映射集中在 `build-aligned.py`。
- 浏览器验证脚本为 `qa/check.cjs`，通过 `HAGO_PLAYWRIGHT`、`HAGO_CHROME` 可指定 Playwright 和 Chromium 路径。默认打开离线 dist。可用 `HAGO_BASELINE` 指向母版的本地入口以生成矩形差值，或用 `HAGO_URL` 跑在线验证。

## 基线

Ola v19 提交 `f8026d91802eb907a54d9f84c349aa306ef098cd`，原 HTML SHA-256 为 `f81b9f627bfc77c8496a997104b06bc684e93b4231861b9daed439fa898435a4`。其后 `4af0eab` 替换了首屏视频并恢复轮播，本项目采用指定提交。首页媒体槽保留静态占位，轮播导航和手动切换沿用母版。

[内容来源和接入状态](SOURCES.md)

