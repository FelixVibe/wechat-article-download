"""配置管理模块"""

from pathlib import Path
from pydantic import BaseModel, Field
from typing import Optional


class BrowserConfig(BaseModel):
    """浏览器配置"""
    headless: bool = False  # 默认显示浏览器窗口，方便扫码登录
    timeout: int = 30
    slowmo: Optional[int] = None
    viewport_width: int = 1920
    viewport_height: int = 1080


class CacheConfig(BaseModel):
    """缓存配置"""
    login_cache_hours: int = 12
    cookie_file: str = "data/cookies.json"
    state_file: str = "data/browser_state.json"


class RequestConfig(BaseModel):
    """请求配置"""
    timeout: int = 15
    retry_times: int = 3
    retry_delay: float = 1.0
    request_delay: float = 1.0


class Config(BaseModel):
    """全局配置"""
    browser: BrowserConfig = Field(default_factory=BrowserConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    request: RequestConfig = Field(default_factory=RequestConfig)
    output_dir: str = "wechat_articles"
    max_pages: int = 20
    
    @classmethod
    def load(cls) -> "Config":
        """加载配置"""
        return cls()
    
    def save(self, path: str = "config.json") -> None:
        """保存配置到文件"""
        import json
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.model_dump_json(indent=2))
