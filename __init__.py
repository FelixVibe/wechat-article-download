"""
WeChat Spider Skill for OpenClaw
微信公众号历史文章批量下载工具
"""

from .src.wechat_crawler.cli import cli
from .src.wechat_crawler.crawler import WeChatCrawler
from .src.wechat_crawler.auth import AuthManager
from .src.wechat_crawler.config import Config

__version__ = "1.0.0"
__all__ = ["cli", "WeChatCrawler", "AuthManager", "Config"]