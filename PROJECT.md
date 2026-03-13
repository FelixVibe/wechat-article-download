# WeChat Article Crawler Skill

微信公众号历史文章爬取工具，支持 OpenClaw Skill 标准。

## 项目结构

```
wechat-article-crawler/
├── skill.md                      # OpenClaw Skill 定义
├── requirements.txt              # Python 依赖
├── pyproject.toml               # 项目配置
├── README.md                    # 项目文档
├── src/
│   └── wechat_crawler/
│       ├── __init__.py
│       ├── cli.py               # CLI 入口
│       ├── crawler.py           # 核心爬虫逻辑
│       ├── auth.py              # 认证管理
│       ├── utils.py             # 工具函数
│       └── config.py            # 配置管理
├── scripts/
│   ├── login.py                 # 登录脚本
│   └── download.py              # 下载脚本
└── data/
    └── .gitignore               # 数据目录
```

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 使用

### 作为 CLI 工具

```bash
# 首次登录
python -m wechat_crawler login

# 下载文章
python -m wechat_crawler download --max-pages 20

# 检查登录状态
python -m wechat_crawler check-login
```

### 作为 OpenClaw Skill

```bash
# 在 OpenClaw 项目中安装技能
cd <openclaw-project>/skills/
git clone <this-repo> wechat-article-crawler
```

## 功能特性

- ✅ 扫码登录微信公众号
- ✅ 登录状态持久化（12小时缓存）
- ✅ 支持翻页下载多页文章
- ✅ 自动检测重复页面
- ✅ 标准 Markdown 格式输出
- ✅ 支持多账号管理
- ✅ 反爬保护（延迟、重试）
