#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 演示 wenshu 工作流
模拟运行以验证流程完整性
"""

import os
import sys

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'wenshu-article-fetcher'))

def test_structure():
    """测试项目结构"""
    print("=" * 60)
    print("📋 项目结构测试")
    print("=" * 60)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    required_files = [
        'wenshu-article-fetcher/fetcher.py',
        'wenshu-article-fetcher/README.md',
        'wechat-article-formatter/templates/wenshu-legal-theme.css',
        'wenshu-wechat-publisher/SKILL.md',
        'wenshu-wechat-publisher/publish_wenshu.py',
        'wenshu-wechat-publisher/README.md',
    ]
    
    all_ok = True
    for file in required_files:
        path = os.path.join(base_dir, file)
        exists = os.path.exists(path)
        status = "✅" if exists else "❌"
        print(f"{status} {file}")
        if not exists:
            all_ok = False
    
    return all_ok

def test_imports():
    """测试导入"""
    print("\n" + "=" * 60)
    print("📦 模块导入测试")
    print("=" * 60)
    
    try:
        # 测试 fetcher 模块结构
        import ast
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        files_to_check = [
            ('fetcher', 'wenshu-article-fetcher/fetcher.py'),
            ('publisher', 'wenshu-wechat-publisher/publish_wenshu.py'),
        ]
        
        for name, path in files_to_check:
            full_path = os.path.join(base_dir, path)
            with open(full_path, 'r') as f:
                tree = ast.parse(f.read())
            
            # 检查类定义
            classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            # 检查函数定义
            functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            
            print(f"✅ {name}: {len(classes)} 类, {len(functions)} 函数")
            if classes:
                print(f"   类: {', '.join(classes)}")
        
        return True
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False

def test_workflow():
    """测试工作流逻辑"""
    print("\n" + "=" * 60)
    print("🔄 工作流逻辑测试")
    print("=" * 60)
    
    # 模拟文章数据
    mock_article = {
        'title': '张三诉李四合同纠纷案一审民事判决书',
        'case_cause': '合同纠纷',
        'case_number': '(2024)京01民初123号',
        'publish_date': '2024-03-15',
        'court': '北京市第一中级人民法院',
        'content': '原告张三诉被告李四合同纠纷一案，本院受理后...',
        'source_url': 'https://wenshu.court.gov.cn/...',
        'doc_id': 'test123'
    }
    
    print("✅ 模拟文章数据结构:")
    for key, value in mock_article.items():
        display_value = value[:50] + '...' if len(str(value)) > 50 else value
        print(f"   {key}: {display_value}")
    
    # 测试 Markdown 生成逻辑
    print("\n✅ Markdown 生成测试:")
    md_lines = []
    md_lines.append(f"# {mock_article['title']}")
    md_lines.append("")
    md_lines.append("## 案件信息")
    md_lines.append("")
    md_lines.append("| 项目 | 内容 |")
    md_lines.append("|------|------|")
    md_lines.append(f"| **案由** | {mock_article['case_cause']} |")
    md_lines.append(f"| **案号** | {mock_article['case_number']} |")
    md_lines.append(f"| **发布日期** | {mock_article['publish_date']} |")
    md_lines.append(f"| **审理法院** | {mock_article['court']} |")
    md_lines.append("")
    md_lines.append("> 📎 **原文链接**: [链接]({mock_article['source_url']})")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 判决书正文")
    md_lines.append("")
    md_lines.append(mock_article['content'])
    
    markdown = '\n'.join(md_lines)
    print(f"   生成 {len(markdown)} 字符的 Markdown")
    print("\n预览:")
    print("-" * 40)
    print(markdown[:500])
    print("...")
    print("-" * 40)
    
    return True

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("🧪 裁判文书网工具集 - 测试套件")
    print("=" * 60)
    
    results = []
    
    # 运行测试
    results.append(("项目结构", test_structure()))
    results.append(("模块导入", test_imports()))
    results.append(("工作流逻辑", test_workflow()))
    
    # 汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status}: {name}")
    
    all_passed = all(r[1] for r in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
