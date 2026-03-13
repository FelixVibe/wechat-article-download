"""工具函数模块"""

import sys
import logging
import structlog
from typing import Any, Dict


def setup_logging(level: str = "INFO") -> None:
    """配置日志"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def format_size(size: int) -> str:
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"


def sanitize_filename(filename: str) -> str:
    """清理文件名"""
    import re
    forbidden_chars = r'[<>:"/\\|?*]'
    return re.sub(forbidden_chars, "_", filename)


def dict_to_json(data: Dict[str, Any]) -> str:
    """字典转JSON字符串"""
    import json
    return json.dumps(data, ensure_ascii=False, indent=2)
