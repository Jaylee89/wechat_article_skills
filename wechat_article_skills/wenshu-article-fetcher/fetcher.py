#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
裁判文书网 (wenshu.court.gov.cn) 文章获取器
用于获取法院判决书内容并转换为 Markdown 格式
"""

import argparse
import os
import sys
import re
import time
import random
from pathlib import Path
from typing import Optional, Dict, Tuple
from urllib.parse import urlencode, parse_qs, urlparse
import json

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("请先安装依赖: pip install requests beautifulsoup4")
    sys.exit(1)


class WenshuArticleFetcher:
    """裁判文书网文章获取器"""

    # 默认 Cookies
    DEFAULT_COOKIES = {
        'SESSION': '3fe8b8c3-ec29-41b6-a796-954a06623d4f',
        'wzws_reurl': 'L3dlYnNpdGUvd2Vuc2h1L2ltYWdlcy9mYXZpY29uLmljbw=='
    }

    # 请求头
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

    def __init__(self, cookies: Optional[Dict[str, str]] = None, delay_range: Tuple[int, int] = (100, 500)):
        """
        初始化获取器

        Args:
            cookies: 可选的自定义 cookies
            delay_range: 请求间隔延迟范围（毫秒）
        """
        self.cookies = cookies or self.DEFAULT_COOKIES
        self.delay_range = delay_range
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)
        self.session.cookies.update(self.cookies)

    def _random_delay(self):
        """添加随机延迟，避免触发反爬机制"""
        delay_ms = random.randint(self.delay_range[0], self.delay_range[1])
        delay_sec = delay_ms / 1000.0
        time.sleep(delay_sec)
        print(f"  ⏱️  延迟 {delay_ms}ms")

    def _extract_doc_id(self, url: str) -> str:
        """从URL中提取 docId"""
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        
        if 'docId' in query_params:
            return query_params['docId'][0]
        
        # 尝试从路径中提取
        match = re.search(r'docId=([^&]+)', url)
        if match:
            return match.group(1)
        
        raise ValueError(f"无法从 URL 中提取 docId: {url}")

    def fetch_article(self, url: str) -> Dict[str, str]:
        """
        获取裁判文书网文章

        Args:
            url: 裁判文书网文章URL

        Returns:
            包含文章信息的字典
        """
        print(f"🌐 正在获取文章: {url}")
        
        try:
            # 添加随机延迟
            self._random_delay()
            
            # 发送请求
            response = self.session.get(url, timeout=30)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                raise Exception(f"请求失败，状态码: {response.status_code}")
            
            print(f"✅ 页面获取成功 ({len(response.text)} 字符)")
            
            # 解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取内容
            article_data = self._parse_content(soup, url)
            
            return article_data
            
        except requests.RequestException as e:
            raise Exception(f"网络请求失败: {e}")
        except Exception as e:
            raise Exception(f"解析失败: {e}")

    def _parse_content(self, soup: BeautifulSoup, url: str) -> Dict[str, str]:
        """
        解析 HTML 内容

        Args:
            soup: BeautifulSoup 对象
            url: 原始URL

        Returns:
            解析后的文章数据字典
        """
        result = {
            'title': '',
            'case_cause': '',      # 案由
            'case_number': '',     # 案号
            'publish_date': '',    # 发布日期
            'court': '',           # 法院
            'content': '',         # 正文内容
            'source_url': url,
            'doc_id': ''
        }

        # 提取 docId
        try:
            result['doc_id'] = self._extract_doc_id(url)
        except:
            pass

        # 查找 PDF_box 容器
        pdf_box = soup.find('div', class_='PDF_box')
        
        if not pdf_box:
            # 尝试其他可能的容器
            pdf_box = soup.find('div', class_='detail_wrap')
        
        if not pdf_box:
            raise Exception("无法找到文章内容容器 (PDF_box)")

        print("📄 解析文章内容...")

        # 1. 提取标题 (PDF_title)
        title_div = pdf_box.find('div', class_='PDF_title')
        if title_div:
            result['title'] = title_div.get_text(strip=True)
            print(f"  📌 标题: {result['title'][:50]}...")

        # 2. 提取案件信息 (PDF_cut)
        case_info_div = pdf_box.find('div', class_='PDF_cut')
        if case_info_div:
            # 提取案由 (aydiv)
            ay_div = case_info_div.find('div', id='aydiv')
            if ay_div:
                result['case_cause'] = ay_div.get_text(strip=True)
                print(f"  📋 案由: {result['case_cause']}")

            # 提取案号 (ahdiv)
            ah_div = case_info_div.find('div', id='ahdiv')
            if ah_div:
                result['case_number'] = ah_div.get_text(strip=True)
                print(f"  📋 案号: {result['case_number']}")

            # 提取发布日期 (从表格中)
            table = case_info_div.find('table')
            if table:
                # 查找包含 "发布日期" 的单元格
                for td in table.find_all('td'):
                    text = td.get_text(strip=True)
                    if '发布日期' in text and td.find_next('td'):
                        result['publish_date'] = td.find_next('td').get_text(strip=True)
                        print(f"  📋 发布日期: {result['publish_date']}")
                        break

            # 提取法院信息
            court_labels = case_info_div.find_all(text=re.compile(r'法院'))
            for label in court_labels:
                # 查找相邻的内容
                parent = label.parent
                if parent:
                    next_elem = parent.find_next_sibling()
                    if next_elem:
                        result['court'] = next_elem.get_text(strip=True)
                        print(f"  📋 法院: {result['court']}")
                        break

        # 3. 提取正文内容 (PDF_pox)
        content_div = pdf_box.find('div', class_='PDF_pox')
        if content_div:
            # 获取所有段落
            paragraphs = []
            for p_div in content_div.find_all('div'):
                text = p_div.get_text(strip=True)
                if text:
                    paragraphs.append(text)
            
            result['content'] = '\n\n'.join(paragraphs)
            print(f"  📝 正文: {len(paragraphs)} 段落, {len(result['content'])} 字符")
        else:
            # 如果没有 PDF_pox，尝试直接获取所有文本
            result['content'] = pdf_box.get_text(separator='\n\n', strip=True)

        return result

    def to_markdown(self, article_data: Dict[str, str]) -> str:
        """
        将文章数据转换为 Markdown 格式

        Args:
            article_data: 文章数据字典

        Returns:
            Markdown 格式字符串
        """
        md_lines = []

        # 标题
        if article_data.get('title'):
            md_lines.append(f"# {article_data['title']}")
            md_lines.append("")

        # 案件信息表格
        md_lines.append("## 案件信息")
        md_lines.append("")
        md_lines.append("| 项目 | 内容 |")
        md_lines.append("|------|------|")
        
        if article_data.get('case_cause'):
            md_lines.append(f"| **案由** | {article_data['case_cause']} |")
        
        if article_data.get('case_number'):
            md_lines.append(f"| **案号** | {article_data['case_number']} |")
        
        if article_data.get('publish_date'):
            md_lines.append(f"| **发布日期** | {article_data['publish_date']} |")
        
        if article_data.get('court'):
            md_lines.append(f"| **审理法院** | {article_data['court']} |")

        md_lines.append("")

        # 原文链接
        if article_data.get('source_url'):
            md_lines.append(f"> 📎 **原文链接**: [{article_data['source_url']}]({article_data['source_url']})")
            md_lines.append("")

        # 分隔线
        md_lines.append("---")
        md_lines.append("")

        # 正文内容
        if article_data.get('content'):
            md_lines.append("## 判决书正文")
            md_lines.append("")
            md_lines.append(article_data['content'])

        return '\n'.join(md_lines)

    def save_to_file(self, article_data: Dict[str, str], output_dir: str = '.', filename: Optional[str] = None) -> str:
        """
        保存文章到文件

        Args:
            article_data: 文章数据
            output_dir: 输出目录
            filename: 可选的自定义文件名

        Returns:
            保存的文件路径
        """
        # 确定文件名
        if not filename:
            # 使用案号或标题生成文件名
            if article_data.get('case_number'):
                safe_name = re.sub(r'[^\w\u4e00-\u9fa5-]', '_', article_data['case_number'])
            elif article_data.get('title'):
                safe_name = re.sub(r'[^\w\u4e00-\u9fa5-]', '_', article_data['title'][:30])
            else:
                safe_name = f"wenshu_{article_data.get('doc_id', 'unknown')}"
            
            filename = f"{safe_name}.md"

        # 确保目录存在
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # 保存文件
        file_path = output_path / filename
        markdown_content = self.to_markdown(article_data)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        print(f"\n💾 已保存到: {file_path}")
        return str(file_path)


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description='裁判文书网文章获取器 - 获取法院判决书并转换为 Markdown',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例用法:
  # 获取指定URL的判决书
  python fetcher.py --url "https://wenshu.court.gov.cn/website/wenshu/..."

  # 指定输出目录
  python fetcher.py --url "https://wenshu.court.gov.cn/..." --output ./articles

  # 自定义文件名
  python fetcher.py --url "https://wenshu.court.gov.cn/..." --filename "case_001.md"

  # 使用自定义cookies
  python fetcher.py --url "..." --cookies "SESSION=xxx; wzws_reurl=xxx"

注意事项:
  - 访问频率限制：默认100-500ms随机延迟
  - 需要有效的 SESSION cookie 才能访问部分文书
        '''
    )

    parser.add_argument('-u', '--url', required=True,
                        help='裁判文书网文章URL')
    parser.add_argument('-o', '--output', default='.',
                        help='输出目录 (默认: 当前目录)')
    parser.add_argument('-f', '--filename',
                        help='输出文件名 (默认: 自动根据案号/标题生成)')
    parser.add_argument('-c', '--cookies',
                        help='自定义cookies (格式: "key1=value1; key2=value2")')
    parser.add_argument('--delay-min', type=int, default=100,
                        help='最小延迟 (毫秒, 默认: 100)')
    parser.add_argument('--delay-max', type=int, default=500,
                        help='最大延迟 (毫秒, 默认: 500)')
    parser.add_argument('--json', action='store_true',
                        help='同时输出JSON格式的原始数据')

    args = parser.parse_args()

    try:
        # 解析自定义cookies
        cookies = None
        if args.cookies:
            cookies = {}
            for cookie in args.cookies.split(';'):
                if '=' in cookie:
                    key, value = cookie.strip().split('=', 1)
                    cookies[key] = value

        # 创建获取器
        fetcher = WenshuArticleFetcher(
            cookies=cookies,
            delay_range=(args.delay_min, args.delay_max)
        )

        print("=" * 60)
        print("  裁判文书网文章获取器")
        print("=" * 60)
        print()

        # 获取文章
        article_data = fetcher.fetch_article(args.url)

        print()
        print("=" * 60)
        print("  获取结果")
        print("=" * 60)
        print()
        print(f"📌 标题: {article_data.get('title', 'N/A')}")
        print(f"📋 案由: {article_data.get('case_cause', 'N/A')}")
        print(f"📋 案号: {article_data.get('case_number', 'N/A')}")
        print(f"📋 发布日期: {article_data.get('publish_date', 'N/A')}")
        print(f"📋 法院: {article_data.get('court', 'N/A')}")
        print(f"📝 正文长度: {len(article_data.get('content', ''))} 字符")
        print()

        # 保存 Markdown
        file_path = fetcher.save_to_file(article_data, args.output, args.filename)

        # 可选：保存JSON
        if args.json:
            json_filename = Path(file_path).stem + '.json'
            json_path = Path(args.output) / json_filename
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(article_data, f, ensure_ascii=False, indent=2)
            print(f"💾 JSON已保存到: {json_path}")

        print()
        print("✅ 完成!")

    except KeyboardInterrupt:
        print("\n\n⚠️ 操作已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
