"""---
name: web_scraper
version: "1.0.0"
description: 网页抓取工具（增强版 web_search）
author: ClawX Team
tags: ['web', 'scrape', 'fetch']
commands: ["web_scraper"]
---"""

"""
Week 13 - Web Scraper
网页抓取工具（增强版 web_search）

功能:
- 抓取指定 URL 内容
- 转换为 Markdown 格式
- 可选截断/摘要
- 支持基本错误处理

命令:
- /web_scraper --url "https://example.com"
- /web_scraper --url "https://example.com" --format markdown
- /web_scraper --url "https://example.com" --max-chars 2000
"""

import json
from typing import Dict, Any, Optional

try:
    import web_fetch  # OpenClaw 内置工具
    HAS_WEB_FETCH = True
except ImportError:
    HAS_WEB_FETCH = False


class WebScraper:
    """网页抓取工具"""
    
    def __init__(self):
        self.name = "web_scraper"
        self.version = "1.0.0"
    
    def scrape(self, url: str, format: str = 'markdown', max_chars: Optional[int] = None) -> Dict[str, Any]:
        """抓取网页内容"""
        if not HAS_WEB_FETCH:
            return {
                'error': 'web_fetch 工具不可用',
                'suggestions': [
                    '确保 OpenClaw web_fetch 工具已启用',
                    '检查网络连接'
                ]
            }
        
        try:
            # 调用 OpenClaw 的 web_fetch 工具
            result = web_fetch(url=url, extract_mode=format, maxChars=max_chars or 10000)
            
            if 'error' in result:
                return result
            
            return {
                'url': url,
                'format': format,
                'content': result.get('content', ''),
                'truncated': result.get('truncated', False),
                'size': len(result.get('content', ''))
            }
        except Exception as e:
            return {
                'error': str(e),
                'url': url,
                'suggestions': [
                    '检查 URL 是否有效',
                    '确认目标网站可访问',
                    '尝试减少 max-chars 限制'
                ]
            }


def web_scraper_command(args: Dict[str, Any], context: Any) -> str:
    """
    网页抓取命令处理函数
    
    Args:
        args: 命令参数
            --url <str>: 目标 URL（必需）
            --format <str>: 输出格式（markdown/text，默认 markdown）
            --max-chars <int>: 最大字符数
        context: 上下文对象（未使用）
        
    Returns:
        JSON 格式的结果
    """
    url = args.get('url')
    if not url:
        return json.dumps({
            'error': '缺少必需参数 --url',
            'examples': [
                '/web_scraper --url "https://example.com"',
                '/web_scraper --url "https://example.com" --format markdown --max-chars 2000'
            ]
        }, indent=2, ensure_ascii=False)
    
    scraper = WebScraper()
    format_type = args.get('format', 'markdown')
    max_chars = args.get('max_chars')
    if max_chars:
        try:
            max_chars = int(max_chars)
        except ValueError:
            max_chars = None
    
    result = scraper.scrape(url, format=format_type, max_chars=max_chars)
    return json.dumps(result, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """占位函数，实际注册在 week13_patch.py 中进行"""
    pass


if __name__ == "__main__":
    print("Web Scraper 测试")
    print("=" * 60)
    print("功能：抓取网页内容，转为 Markdown")
    print("依赖：OpenClaw web_fetch 工具")
    
    scraper = WebScraper()
    print("\n可用:", scraper.name)
    print("版本:", scraper.version)
