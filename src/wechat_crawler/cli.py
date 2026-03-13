"""CLI入口模块"""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from typing import Optional

from .config import Config
from .crawler import WeChatCrawler
from .auth import AuthManager

console = Console()


@click.group()
@click.pass_context
def cli(ctx):
    """微信公众号文章爬取工具"""
    ctx.ensure_object(dict)
    ctx.obj["config"] = Config()


@cli.command()
@click.pass_context
def login(ctx):
    """登录微信公众号"""
    crawler = WeChatCrawler(ctx.obj["config"])
    if crawler.login():
        console.print("[green]✅ 登录成功！[/green]")
    else:
        console.print("[red]❌ 登录失败[/red]")


@cli.command()
@click.pass_context
def check_login(ctx):
    """检查登录状态"""
    auth = AuthManager(ctx.obj["config"])
    if auth.is_logged_in():
        console.print("[green]✅ 已登录[/green]")
    else:
        console.print("[yellow]⚠️ 未登录，请先运行 login 命令[/yellow]")


@cli.command()
@click.option("--max-pages", "-m", type=int, default=None, help="最大翻页数")
@click.pass_context
def download(ctx, max_pages: Optional[int]):
    """下载文章"""
    try:
        crawler = WeChatCrawler(ctx.obj["config"])
        result = crawler.download_articles(max_pages)
        
        table = Table(title="下载结果")
        table.add_column("状态", style="green")
        table.add_column("数量", justify="right")
        table.add_row("成功下载", str(result["success"]))
        table.add_row("总数", str(result["total"]))
        table.add_row("输出目录", result["output_dir"])
        
        console.print(table)
        
        if result["success"] > 0:
            console.print(f"\n[green]✅ 成功下载 {result['success']}/{result['total']} 篇文章[/green]")
        else:
            console.print(f"\n[red]❌ 下载失败[/red]")
            
    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")


@cli.command()
@click.pass_context
def info(ctx):
    """显示系统信息"""
    config = ctx.obj["config"]
    
    table = Table(title="系统信息")
    table.add_column("配置项", style="cyan")
    table.add_column("值")
    table.add_row("输出目录", config.output_dir)
    table.add_row("最大翻页数", str(config.max_pages))
    table.add_row("浏览器无头模式", str(config.browser.headless))
    table.add_row("请求超时", f"{config.request.timeout}s")
    table.add_row("登录缓存时间", f"{config.cache.login_cache_hours}h")
    
    console.print(table)


if __name__ == "__main__":
    cli()
