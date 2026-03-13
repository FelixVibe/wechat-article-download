#!/usr/bin/env python3
"""微信公众号文章爬取工具 - 简化运行脚本"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from wechat_crawler.cli import cli

if __name__ == "__main__":
    cli()
