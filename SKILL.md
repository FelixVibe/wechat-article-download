---
name: wechat-spider
description: 微信公众号历史文章批量下载工具，支持自动翻页、文章提取和Markdown保存
user-invocable: true
---

# WeChat Article Crawler Skill

微信公众号历史文章批量下载工具，支持 OpenClaw Skill 标准。

## 功能特性

- ✅ 扫码登录微信公众号
- ✅ 登录状态持久化（12小时缓存）
- ✅ 支持翻页下载多页文章
- ✅ 自动检测重复页面
- ✅ 标准 Markdown 格式输出
- ✅ 多账号管理
- ✅ 反爬保护

## 安装

```bash
pip install -e .
```

## 使用方式

### CLI 命令

```bash
# 首次登录
python3.12 -c "from wechat_crawler.cli import cli; cli(['login'])"

# 检查登录状态
python3.12 -c "from wechat_crawler.cli import cli; cli(['check_login'])"

# 下载文章
python3.12 -c "from wechat_crawler.cli import cli; cli(['download'])"

# 下载最近 5 页
python3.12 -c "from wechat_crawler.cli import cli; cli(['download', '--max-pages', '5'])"
```

### 自然语言调用 (OpenClaw)

安装到 skills 目录后，支持自然语言调用：

> "登录微信公众号"
> "下载公众号历史文章，最多 10 页"
> "检查登录状态"
> "查看系统信息"

## 输出格式

下载的文章保存在 `wechat_articles/` 目录：

```markdown
# 文章标题

**作者**：作者名  
**日期**：2025-01-01  
**链接**：https://mp.weixin.qq.com/s/...

---

正文内容（已清理HTML，标准Markdown格式）
```

## 配置说明

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| 输出目录 | `wechat_articles` | 文章保存位置 |
| 最大翻页数 | 20 | 最多下载页数 |
| 浏览器无头模式 | `True` | 后台运行浏览器 |
| 登录缓存时间 | 12小时 | Cookie 过期时间 |

## 注意事项

1. **首次使用必须登录**：运行 login 命令扫码登录
2. **Chrome 浏览器**：需要安装 Google Chrome
3. **网络环境**：确保能访问微信公众号平台
4. **反爬机制**：程序会自动添加延迟，避免被封禁
