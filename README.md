# 微信公众号文章爬取工具 (OpenClaw Skill)

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)]()

微信公众号历史文章批量下载工具，支持扫码登录、自动翻页、标准 Markdown 输出，符合 OpenClaw Skill 规范。

## ✨ 功能特性

- ✅ **扫码登录** - 微信公众号平台扫码认证
- ✅ **登录态缓存** - 12小时自动缓存，无需重复登录
- ✅ **批量下载** - 支持翻页下载多页文章
- ✅ **智能防重** - 自动检测重复页面
- ✅ **标准输出** - Markdown 格式，包含元数据
- ✅ **多账号支持** - 隔离不同账号的登录状态
- ✅ **反爬保护** - 自动延迟、重试机制

## 📦 安装

### 环境要求

- Python 3.10+
- Google Chrome 浏览器

### 安装依赖

```bash
# 安装依赖
pip install -r requirements.txt
```

## 🚀 快速开始

### 1. 首次登录

```bash
python -m wechat_crawler login
```

在弹出的浏览器窗口中扫码登录微信公众号。

### 2. 下载文章

```bash
# 下载所有文章（最多20页）
python -m wechat_crawler download

# 下载最近5页
python -m wechat_crawler download --max-pages 5
```

### 3. 其他命令

```bash
# 检查登录状态
python -m wechat_crawler check-login

# 查看系统信息
python -m wechat_crawler info
```

## 📂 项目结构

```
wechat-article-crawler/
├── skill.md                    # OpenClaw Skill 定义
├── requirements.txt            # Python 依赖
├── README.md                   # 项目文档
├── src/
│   └── wechat_crawler/
│       ├── __init__.py         # 包入口
│       ├── cli.py              # CLI 入口
│       ├── crawler.py          # 核心爬虫
│       ├── auth.py             # 认证管理
│       ├── config.py           # 配置管理
│       └── utils.py            # 工具函数
├── scripts/                    # 辅助脚本
└── data/                       # 数据目录
```

## 📝 输出格式

下载的文章保存在 `wechat_articles/` 目录：

```markdown
# 文章标题

**作者**：作者名  
**日期**：2025-01-01  
**链接**：https://mp.weixin.qq.com/s/...

---

正文内容（已清理HTML，标准Markdown格式）
```

## ⚙️ 配置

配置文件位置：`src/wechat_crawler/config.py`

可配置项：
- 浏览器设置（无头模式、视口大小）
- 缓存设置（登录缓存时间、Cookie文件位置）
- 请求设置（超时、重试次数、延迟）

## 🔧 高级用法

### 作为模块调用

```python
from wechat_crawler import WeChatCrawler

crawler = WeChatCrawler()
crawler.login()
articles = crawler.download_articles(max_pages=10)
```

### 多账号管理

```bash
# 登录账号1
python -m wechat_crawler login --account account1

# 登录账号2
python -m wechat_crawler login --account account2
```

## 🐛 故障排查

| 问题 | 解决方案 |
|------|----------|
| 登录失败 | 检查 Chrome 浏览器是否安装，关闭无头模式查看 |
| 下载失败 | 检查登录状态是否过期，重新登录 |
| 文章内容为空 | 检查网络连接和公众号权限 |

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
