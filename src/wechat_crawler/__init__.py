"""WeChat Article Crawler - OpenClaw Skill Implementation"""

__version__ = "1.0.0"
__author__ = "OpenClaw Engineer"
__description__ = "微信公众号历史文章批量下载工具"

from .crawler import WeChatCrawler
from .auth import AuthManager
from .config import Config
from .utils import setup_logging

__all__ = [
    "WeChatCrawler",
    "AuthManager",
    "Config",
    "setup_logging",
    "__version__",
]
