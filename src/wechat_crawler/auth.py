"""认证管理模块"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any

from .config import Config
from .utils import sanitize_filename


class AuthManager:
    """认证管理器"""
    
    def __init__(self, config: Config):
        self.config = config
        self.cookie_file = Path(config.cache.cookie_file)
        self.cookie_file.parent.mkdir(parents=True, exist_ok=True)
    
    def save_cookies(self, cookies: list, token: str, fakeid: str = "") -> None:
        """保存cookies和token"""
        data = {
            "cookies": cookies,
            "token": token,
            "fakeid": fakeid,
            "saved_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(hours=self.config.cache.login_cache_hours)).isoformat()
        }
        with open(self.cookie_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_cookies(self) -> Optional[Dict[str, Any]]:
        """加载cookies"""
        if not self.cookie_file.exists():
            return None
        
        try:
            with open(self.cookie_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # 检查是否过期
            if "expires_at" in data:
                expires_at = datetime.fromisoformat(data["expires_at"])
                if datetime.now() > expires_at:
                    return None
            
            return data
        except Exception:
            return None
    
    def is_logged_in(self) -> bool:
        """检查是否已登录"""
        return self.load_cookies() is not None
    
    def clear_cookies(self) -> None:
        """清除cookies"""
        if self.cookie_file.exists():
            self.cookie_file.unlink()
