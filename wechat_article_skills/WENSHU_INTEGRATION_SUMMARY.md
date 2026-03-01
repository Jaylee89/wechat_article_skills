# 裁判文书网微信公众号发布工具 - 项目总结

## 项目概述

本项目为 `wechat_article_skills` 仓库优化，新增了一套完整的裁判文书网 (wenshu.court.gov.cn) 判决书获取、格式化并发布到微信公众号的工具链。

## 新增模块概览

### 1. wenshu-article-fetcher/ - 判决书获取模块

**文件清单：**
- `fetcher.py` - 主程序，用于从裁判文书网获取判决书
- `README.md` - 模块使用文档

**功能特性：**
- 使用 BeautifulSoup 解析 HTML 内容
- 自动提取：标题、案由、案号、发布日期、法院、正文内容
- 支持自定义 Cookies（SESSION, wzws_reurl）
- 随机延迟 100-500ms 避免反爬
- 输出为 Markdown 格式，可选 JSON 原始数据

**使用示例：**
```bash
python fetcher.py \
  --url "https://wenshu.court.gov.cn/website/wenshu/..." \
  --output ./articles \
  --json
```

### 2. wenshu-legal-theme.css - 法律文档主题

**位置：** `wechat-article-formatter/templates/wenshu-legal-theme.css`

**设计特点：**
- 配色：深红色 (#8B0000) + 深黑色 (#1a1a1a)，符合法律文书庄重风格
- 字体：宋体 (SimSun) 作为正文字体，黑体 (SimHei) 作为标题字体
- 特色样式：
  - 案件信息表格（红色表头）
  - 法院名称居中大字
  - 案号特殊样式
  - 重要条款高亮
  - 判决书正文自动首行缩进

**参考来源：** https://mp.weixin.qq.com/s/ucDuEsOX9vB15X7dwKYYxw

### 3. wenshu-wechat-publisher/ - 一体化发布模块

**文件清单：**
- `SKILL.md` - Claude Code 集成指南
- `publish_wenshu.py` - 一键发布脚本
- `README.md` - 模块使用文档
- `test_workflow.py` - 测试脚本

**功能特性：**
- 一键完成：获取 → 格式化 → 发布
- 智能摘要生成（自动提取案由/案号/日期）
- 支持自定义作者和封面图
- 模拟运行模式（dry-run）测试流程

**使用示例：**
```bash
python publish_wenshu.py \
  --url "https://wenshu.court.gov.cn/..." \
  --author "XX律师事务所" \
  --cover cover.png
```

## 完整工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│                     完整 Workflow                              │
└─────────────────────────────────────────────────────────────────┘

  用户提供一个裁判文书网 URL
           │
           ▼
┌─────────────────────┐
│  wenshu-article-    │  1. 获取判决书
│     fetcher         │    - 解析 HTML
│                     │    - 提取案件信息
│  fetcher.py         │    - 保存为 Markdown
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  wechat-article-    │  2. 格式化
│     formatter       │    - 使用 wenshu-legal 主题
│                     │    - Markdown → HTML
│ markdown_to_html.py │    - 内联 CSS 样式
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  wechat-draft-      │  3. 发布
│     publisher       │    - 上传封面图
│                     │    - 创建草稿
│  publisher.py       │    - 生成 media_id
└─────────┬───────────┘
          │
          ▼
     微信公众号草稿箱
          │
          ▼
    用户在微信后台预览并发布
```

## 文件结构

```
wechat_article_skills/
├── wenshu-article-fetcher/
│   ├── fetcher.py              # 判决书获取脚本
│   └── README.md               # 获取器文档
│
├── wenshu-wechat-publisher/
│   ├── SKILL.md                # Claude Code Skill 文档
│   ├── publish_wenshu.py       # 一键发布脚本
│   ├── README.md               # 发布器文档
│   └── test_workflow.py        # 测试脚本
│
├── wechat-article-formatter/
│   ├── templates/
│   │   └── wenshu-legal-theme.css   # 法律文档主题
│   └── scripts/
│       └── markdown_to_html.py      # 格式化脚本
│
└── wechat-draft-publisher/
    └── publisher.py              # 微信发布脚本
```

## 使用方法

### 方式一：分步执行

```bash
# 1. 获取判决书
cd wenshu-article-fetcher
python fetcher.py --url "https://wenshu.court.gov.cn/..." --output ./output

# 2. 格式化
cd ../wechat-article-formatter
python scripts/markdown_to_html.py \
  --input ../wenshu-article-fetcher/output/{案号}.md \
  --theme wenshu-legal \
  --output ../wenshu-article-fetcher/output/{案号}.html

# 3. 发布
cd ../wechat-draft-publisher
python publisher.py \
  --title "判决书标题" \
  --content ../wenshu-article-fetcher/output/{案号}.html \
  --author "法律文书"
```

### 方式二：一键执行

```bash
cd wenshu-wechat-publisher
python publish_wenshu.py --url "https://wenshu.court.gov.cn/..."
```

### 方式三：Claude Code 集成

在 Claude Code 中，直接说：
```
帮我获取这个判决书并发布到公众号：https://wenshu.court.gov.cn/...
```

Claude 会自动：
1. 读取 `wenshu-wechat-publisher/SKILL.md`
2. 执行完整的 fetch → format → publish 流程
3. 返回发布结果

## 依赖安装

```bash
pip install requests beautifulsoup4 markdown cssutils
```

## 配置说明

### 微信公众号配置

创建配置文件 `~/.wechat-publisher/config.json`：

```json
{
  "appid": "wx1234567890abcdef",
  "appsecret": "your_appsecret_here"
}
```

### IP 白名单

登录微信公众号后台 → 设置与开发 → 基本配置 → IP 白名单，添加当前服务器 IP。

## 测试结果

运行测试脚本验证安装：

```bash
cd wenshu-wechat-publisher
python test_workflow.py
```

**测试结果：**
- ✅ 项目结构测试：6/6 文件存在
- ✅ 模块导入测试：2 个类正常解析
- ✅ 工作流逻辑测试：Markdown 生成正常

## 注意事项

1. **Cookie 有效期**：SESSION cookie 可能会过期，需要定期更新
2. **访问频率**：工具已内置 100-500ms 随机延迟，避免触发反爬
3. **标题长度**：微信公众号标题限制 64 字符，超长会自动截断
4. **图片处理**：封面图会自动上传，内容中的图片需要手动处理

## 扩展建议

1. **批量获取**：可扩展 fetcher.py 支持从列表页批量获取多个判决书
2. **搜索功能**：可集成裁判文书网搜索 API，支持关键词搜索
3. **模板定制**：可根据不同法院/案件类型定制更多 CSS 主题
4. **自动发布**：可添加定时任务，实现判决书自动抓取和发布

## 许可证

与原项目保持一致：MIT License

---

**创建日期：** 2026-03-01  
**作者：** OpenClaw AI Assistant  
**版本：** 1.0.0
