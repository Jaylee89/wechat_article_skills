#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
裁判文书网判决书一键发布工具
Orchestrates: fetch → format → publish to WeChat
"""

import argparse
import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Optional, Dict


class WenshuPublisher:
    """裁判文书网判决书发布器"""

    def __init__(self):
        """初始化路径"""
        self.base_dir = Path(__file__).parent.parent
        self.fetcher_dir = self.base_dir / 'wenshu-article-fetcher'
        self.formatter_dir = self.base_dir / 'wechat-article-formatter'
        self.publisher_dir = self.base_dir / 'wechat-draft-publisher'
        self.output_dir = self.fetcher_dir / 'output'
        
        # 确保输出目录存在
        self.output_dir.mkdir(exist_ok=True)

    def fetch_article(self, url: str, cookies: Optional[str] = None) -> Dict:
        """
        获取判决书
        
        Args:
            url: 裁判文书网URL
            cookies: 可选的自定义cookies
            
        Returns:
            文章数据字典
        """
        print("\n" + "="*60)
        print("📥 步骤 1/3: 获取判决书内容")
        print("="*60 + "\n")
        
        cmd = [
            sys.executable,
            str(self.fetcher_dir / 'fetcher.py'),
            '--url', url,
            '--output', str(self.output_dir),
            '--json'
        ]
        
        if cookies:
            cmd.extend(['--cookies', cookies])
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"❌ 获取失败: {result.stderr}", file=sys.stderr)
            raise Exception("获取判决书失败")
        
        # 查找生成的JSON文件
        json_files = list(self.output_dir.glob('*.json'))
        if not json_files:
            raise Exception("未找到生成的JSON文件")
        
        latest_json = max(json_files, key=lambda p: p.stat().st_mtime)
        
        with open(latest_json, 'r', encoding='utf-8') as f:
            article_data = json.load(f)
        
        print(f"✅ 获取成功: {article_data.get('title', 'Unknown')}")
        return article_data

    def format_article(self, article_data: Dict) -> str:
        """
        格式化为微信公众号HTML
        
        Args:
            article_data: 文章数据
            
        Returns:
            HTML文件路径
        """
        print("\n" + "="*60)
        print("🎨 步骤 2/3: 格式化为微信公众号样式")
        print("="*60 + "\n")
        
        # 确定输入输出文件
        case_number = article_data.get('case_number', 'unknown')
        safe_name = case_number.replace('/', '_').replace('\\', '_')
        
        md_file = self.output_dir / f"{safe_name}.md"
        html_file = self.output_dir / f"{safe_name}_formatted.html"
        
        if not md_file.exists():
            # 尝试查找最新的md文件
            md_files = list(self.output_dir.glob('*.md'))
            if md_files:
                md_file = max(md_files, key=lambda p: p.stat().st_mtime)
            else:
                raise Exception(f"未找到Markdown文件: {md_file}")
        
        cmd = [
            sys.executable,
            str(self.formatter_dir / 'scripts' / 'markdown_to_html.py'),
            '--input', str(md_file),
            '--theme', 'wenshu-legal',
            '--output', str(html_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"❌ 格式化失败: {result.stderr}", file=sys.stderr)
            raise Exception("格式化失败")
        
        print(f"✅ 格式化成功: {html_file}")
        return str(html_file)

    def publish_article(self, article_data: Dict, html_file: str, author: str = "法律文书", 
                       cover: Optional[str] = None, dry_run: bool = False) -> bool:
        """
        发布到微信公众号
        
        Args:
            article_data: 文章数据
            html_file: HTML文件路径
            author: 作者名
            cover: 封面图片路径
            dry_run: 是否只模拟运行
            
        Returns:
            是否成功
        """
        print("\n" + "="*60)
        print("📤 步骤 3/3: 发布到微信公众号")
        print("="*60 + "\n")
        
        if dry_run:
            print("⚠️  模拟运行模式，不会实际发布")
            print(f"📄 将发布的文件: {html_file}")
            print(f"📌 标题: {article_data.get('title', 'Unknown')}")
            print(f"👤 作者: {author}")
            return True
        
        # 构建摘要
        digest_parts = []
        if article_data.get('case_cause'):
            digest_parts.append(f"案由：{article_data['case_cause']}")
        if article_data.get('case_number'):
            digest_parts.append(f"案号：{article_data['case_number']}")
        if article_data.get('publish_date'):
            digest_parts.append(f"发布日期：{article_data['publish_date']}")
        
        digest = " | ".join(digest_parts) if digest_parts else ""
        
        cmd = [
            sys.executable,
            str(self.publisher_dir / 'publisher.py'),
            '--title', article_data.get('title', '法律文书'),
            '--content', html_file,
            '--author', author
        ]
        
        if digest:
            cmd.extend(['--digest', digest])
        
        if cover and os.path.exists(cover):
            cmd.extend(['--cover', cover])
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        print(result.stdout)
        
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        
        return result.returncode == 0

    def run(self, url: str, author: str = "法律文书", cookies: Optional[str] = None,
            cover: Optional[str] = None, dry_run: bool = False) -> bool:
        """
        执行完整 workflow
        
        Args:
            url: 裁判文书网URL
            author: 作者名
            cookies: 可选的自定义cookies
            cover: 可选的封面图片路径
            dry_run: 是否只模拟运行
            
        Returns:
            是否全部成功
        """
        try:
            # 步骤1: 获取
            article_data = self.fetch_article(url, cookies)
            
            # 步骤2: 格式化
            html_file = self.format_article(article_data)
            
            # 步骤3: 发布
            success = self.publish_article(article_data, html_file, author, cover, dry_run)
            
            if success:
                print("\n" + "="*60)
                print("✅ 全部完成！")
                print("="*60)
                print(f"\n📋 案件信息:")
                print(f"   标题: {article_data.get('title', 'N/A')}")
                print(f"   案号: {article_data.get('case_number', 'N/A')}")
                print(f"   案由: {article_data.get('case_cause', 'N/A')}")
                print(f"\n📁 生成的文件:")
                print(f"   Markdown: {self.output_dir}/{article_data.get('case_number', 'unknown').replace('/', '_')}.md")
                print(f"   HTML: {html_file}")
                print(f"\n📱 请前往微信公众号后台查看草稿")
                print(f"   https://mp.weixin.qq.com")
                return True
            else:
                print("\n❌ 发布失败", file=sys.stderr)
                return False
                
        except Exception as e:
            print(f"\n❌ 错误: {e}", file=sys.stderr)
            return False


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description='裁判文书网判决书一键发布工具 - 获取、格式化并发布到微信公众号',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例用法:
  # 基础用法
  python publish_wenshu.py --url "https://wenshu.court.gov.cn/..."

  # 指定作者
  python publish_wenshu.py --url "..." --author "XX律师事务所"

  # 使用自定义cookies
  python publish_wenshu.py --url "..." --cookies "SESSION=xxx; wzws_reurl=xxx"

  # 添加封面图
  python publish_wenshu.py --url "..." --cover cover.png

  # 模拟运行（不实际发布）
  python publish_wenshu.py --url "..." --dry-run

完整 workflow:
  1. 从裁判文书网获取判决书
  2. 转换为Markdown格式
  3. 使用 wenshu-legal 主题格式化为HTML
  4. 发布到微信公众号草稿箱
        '''
    )

    parser.add_argument('-u', '--url', required=True,
                        help='裁判文书网判决书URL')
    parser.add_argument('-a', '--author', default='法律文书',
                        help='文章作者（默认: 法律文书）')
    parser.add_argument('-c', '--cookies',
                        help='自定义cookies（格式: "key1=value1; key2=value2"）')
    parser.add_argument('--cover',
                        help='封面图片路径')
    parser.add_argument('--dry-run', action='store_true',
                        help='模拟运行，不实际发布')

    args = parser.parse_args()

    print("\n" + "="*60)
    print("  裁判文书网判决书一键发布工具")
    print("="*60)
    print(f"\n🌐 URL: {args.url}")
    print(f"👤 作者: {args.author}")
    if args.dry_run:
        print("⚠️  模式: 模拟运行（不实际发布）")

    publisher = WenshuPublisher()
    success = publisher.run(
        url=args.url,
        author=args.author,
        cookies=args.cookies,
        cover=args.cover,
        dry_run=args.dry_run
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
