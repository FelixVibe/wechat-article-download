"""核心爬虫模块"""

import re
import time
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse, parse_qs

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By

from .config import Config
from .auth import AuthManager
from .utils import sanitize_filename


class WeChatCrawler:
    """微信公众号文章爬虫"""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.auth = AuthManager(self.config)
        self.driver = None
        self.output_dir = Path(self.config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_browser_options(self) -> Options:
        """获取浏览器选项"""
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        
        if self.config.browser.headless:
            options.add_argument("--headless")
        
        options.add_argument(f"--window-size={self.config.browser.viewport_width},{self.config.browser.viewport_height}")
        options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        return options
    
    def login(self, headless: bool = False) -> bool:
        """登录微信公众号
        Args:
            headless: 是否无头模式，默认 False（显示浏览器窗口）
        """
        options = self._get_browser_options()
        if headless:
            options.add_argument("--headless=new")
        
        self.driver = webdriver.Chrome(options=options)
        
        try:
            self.driver.get("https://mp.weixin.qq.com/")
            print("请扫码登录微信公众号...")
            
            # 增加等待时间到120秒
            for i in range(120):
                time.sleep(1)
                current_url = self.driver.current_url
                
                if "cgi-bin/frame" in current_url or "cgi-bin/home" in current_url or "cgi-bin/contact" in current_url:
                    if "token=" in current_url:
                        parsed = urlparse(current_url)
                        params = parse_qs(parsed.query)
                        token = params.get("token", [""])[0]
                        
                        cookies = self.driver.get_cookies()
                        self.auth.save_cookies(cookies, token)
                        print("✅ 登录成功！")
                        return True
                
                if i % 10 == 0:
                    print(f"等待中... {i}秒")
            
            print("❌ 登录超时")
            return False
            
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
    
    def check_login(self) -> bool:
        """检查登录状态"""
        return self.auth.is_logged_in()
    
    def get_article_list(self, max_pages: Optional[int] = None) -> List[Dict[str, Any]]:
        """获取文章列表"""
        if max_pages is None:
            max_pages = self.config.max_pages
        
        # 加载cookies
        cookies_data = self.auth.load_cookies()
        if not cookies_data:
            raise ValueError("请先登录")
        
        token = cookies_data.get("token", "")
        fakeid = cookies_data.get("fakeid", "")
        
        options = self._get_browser_options()
        self.driver = webdriver.Chrome(options=options)
        
        all_articles = []
        
        try:
            # 访问主页
            self.driver.get("https://mp.weixin.qq.com/")
            time.sleep(2)
            
            # 添加cookies
            for cookie in cookies_data.get("cookies", []):
                try:
                    clean_cookie = {k: v for k, v in cookie.items() if k in ["name", "value", "domain", "path"]}
                    self.driver.add_cookie(clean_cookie)
                except:
                    pass
            
            self.driver.refresh()
            time.sleep(5)
            
            # 翻页获取文章
            for page_num in range(max_pages):
                begin = page_num * 10
                url = f"https://mp.weixin.qq.com/cgi-bin/appmsgpublish?sub=list&begin={begin}&count=10&token={token}&lang=zh_CN"
                
                print(f"获取第 {page_num + 1} 页 (开始位置: {begin})...")
                self.driver.get(url)
                time.sleep(3)
                
                page_source = self.driver.page_source
                
                # 提取文章
                pattern = r'<a\s+href="(https://mp\.weixin\.qq\.com/s/[^"]+)"[^>]*><span>([^<]+)</span>'
                matches = re.findall(pattern, page_source)
                
                page_articles = []
                for url, title in matches:
                    if url and title:
                        page_articles.append({"title": title.strip(), "link": url})
                
                if not page_articles:
                    print(f"第 {page_num + 1} 页没有找到文章")
                    break
                
                # 检查重复
                if page_num > 0:
                    first_title = page_articles[0].get("title", "")
                    if any(a.get("title") == first_title for a in all_articles):
                        print("检测到重复页面，结束翻页")
                        break
                
                all_articles.extend(page_articles)
                print(f"第 {page_num + 1} 页找到 {len(page_articles)} 篇文章，累计 {len(all_articles)} 篇")
                
                if len(page_articles) < 10:
                    print("已到达最后一页")
                    break
            
            return all_articles
            
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
    
    def get_article_content(self, url: str) -> Optional[Dict[str, Any]]:
        """获取文章内容"""
        cookies_data = self.auth.load_cookies()
        if not cookies_data:
            raise ValueError("请先登录")
        
        options = self._get_browser_options()
        self.driver = webdriver.Chrome(options=options)
        
        try:
            # 添加cookies
            self.driver.get("https://mp.weixin.qq.com/")
            time.sleep(2)
            
            for cookie in cookies_data.get("cookies", []):
                try:
                    clean_cookie = {k: v for k, v in cookie.items() if k in ["name", "value", "domain", "path"]}
                    self.driver.add_cookie(clean_cookie)
                except:
                    pass
            
            self.driver.get(url)
            time.sleep(3)
            
            html = self.driver.page_source
            
            # 提取标题
            title_match = re.search(r'<title>(.*?)</title>', html)
            title = title_match.group(1).replace(" - 微信公众平台", "").strip() if title_match else "无标题"
            
            # 提取正文
            content_match = re.search(r'id="js_content"[^>]*>(.*?)</div>', html, re.DOTALL)
            content = content_match.group(1) if content_match else ""
            content = self._clean_content(content)
            
            # 提取作者
            author_match = re.search(r'id="js_author_name"[^>]*>(.*?)</a>', html)
            author = author_match.group(1).strip() if author_match else "未知"
            
            # 提取日期
            date_match = re.search(r'var\s+create_time\s*=\s*"([^"]+)"', html)
            if not date_match:
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})\s*\d{2}:\d{2}', html)
            date = date_match.group(1).strip() if date_match else datetime.now().strftime("%Y-%m-%d")
            
            return {
                "title": title,
                "content": content,
                "author": author,
                "date": date,
                "url": url
            }
            
        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
    
    def _clean_content(self, html_content: str) -> str:
        """清理HTML内容"""
        if not html_content:
            return ""
        
        content = html_content
        
        # 删除script和style
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        
        # 处理图片
        content = re.sub(r'<img[^>]*src="([^"]*)"[^>]*>', r'![图片]($1)', content)
        
        # 处理链接
        content = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'[\2]($1)', content)
        
        # 处理标题
        content = re.sub(r'<h[1-6][^>]*>(.*?)</h[1-6]>', lambda m: f"{'#' * int(m.group(0)[2])} {m.group(1)}\n\n", content)
        
        # 处理段落和换行
        content = re.sub(r'</p>', '\n\n', content)
        content = re.sub(r'<p[^>]*>', '', content)
        content = re.sub(r'<br\s*/?>', '\n', content, flags=re.IGNORECASE)
        
        # 删除其他标签
        content = re.sub(r'<[^>]+>', '', content)
        
        # 清理特殊字符
        replacements = {
            '&nbsp;': ' ', '&amp;': '&', '&lt;': '<', '&gt;': '>',
            '&quot;': '"', '&#39;': "'"
        }
        for old, new in replacements.items():
            content = content.replace(old, new)
        
        # 清理空白
        content = re.sub(r'\r\n', '\n', content)
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r'  +', ' ', content)
        content = content.strip()
        
        # 清理多余空行
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        content = '\n\n'.join(lines)
        
        return content
    
    def save_article(self, article: Dict[str, Any]) -> Path:
        """保存文章为Markdown"""
        title = sanitize_filename(article["title"])
        date = article["date"]
        
        filename = f"{date}_{title}.md"
        filepath = self.output_dir / filename
        
        content = f"""# {article["title"]}

**作者**：{article["author"]}  
**日期**：{date}  
**链接**：{article["url"]}

---

{article["content"]}
"""
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        return filepath
    
    def download_articles(self, max_pages: Optional[int] = None) -> Dict[str, Any]:
        """下载文章"""
        print(f"开始下载文章，最多 {max_pages or self.config.max_pages} 页...")
        
        articles = self.get_article_list(max_pages)
        if not articles:
            return {"success": 0, "total": 0, "error": "未找到文章"}
        
        print(f"\n共 {len(articles)} 篇文章，开始下载...")
        
        success_count = 0
        for i, article in enumerate(articles, 1):
            print(f"[{i}/{len(articles)}] {article['title'][:50]}...")
            
            try:
                content = self.get_article_content(article["link"])
                if content:
                    filepath = self.save_article(content)
                    print(f"  ✅ 已保存: {filepath.name}")
                    success_count += 1
            except Exception as e:
                print(f"  ❌ 下载失败: {e}")
            
            time.sleep(self.config.request.request_delay)
        
        return {
            "success": success_count,
            "total": len(articles),
            "output_dir": str(self.output_dir)
        }
