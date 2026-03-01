---
name: wenshu-wechat-publisher
description: 裁判文书网判决书自动获取、格式化并发布到微信公众号的一体化工具。当用户说"获取判决书"、"发布法院文书"、"从裁判文书网抓取"或提到 wenshu 时使用。
allowed-tools: Read, Write, Bash
---

# 裁判文书网判决书发布工具（Claude 执行指南）

**目标**：一键完成从裁判文书网获取判决书 → 格式化 → 发布到微信公众号的完整流程。

**核心价值**：将原本需要手动复制、排版、发布的繁琐流程自动化，节省 90% 时间。

---

## ⚡ 执行流程（严格遵守）

### 步骤1：获取判决书URL

**用户场景**：
- 用户提供裁判文书网URL → 直接使用
- 用户只提供案号或关键词 → 提示用户需要完整URL

**支持的URL格式**：
```
https://wenshu.court.gov.cn/website/wenshu/181107ANFZ0BXSK4/index.html?docId=...
```

**如果用户未提供URL**：
```
请提供裁判文书网判决书的完整URL，格式如下：
https://wenshu.court.gov.cn/website/wenshu/.../index.html?docId=...

您可以通过以下方式获取：
1. 访问 https://wenshu.court.gov.cn
2. 搜索案件
3. 点击文书标题进入详情页
4. 复制浏览器地址栏中的URL
```

---

### 步骤2：获取判决书内容

**执行命令**：
```bash
cd /home/node/.openclaw/workspace/wechat_article_skills/wenshu-article-fetcher

python fetcher.py \
  --url "{用户提供的URL}" \
  --output ./output \
  --json
```

**预期输出**：
- Markdown文件：`{案号}.md`
- JSON文件：`{案号}.json`（可选）

**成功标志**：
```
✅ 页面获取成功 (xxxxx 字符)
📄 解析文章内容...
  📌 标题: xxx
  📋 案由: xxx
  📋 案号: xxx
  📋 发布日期: xxx
💾 已保存到: ./output/{案号}.md
```

---

### 步骤3：格式化为微信公众号HTML

**执行命令**：
```bash
cd /home/node/.openclaw/workspace/wechat_article_skills/wechat-article-formatter

python scripts/markdown_to_html.py \
  --input ../wenshu-article-fetcher/output/{案号}.md \
  --theme wenshu-legal \
  --output ../wenshu-article-fetcher/output/{案号}_formatted.html \
  --preview
```

**主题选择**：
- 始终使用 `wenshu-legal` 主题（法律文书专用主题）
- 红色强调、正式排版、适合法院判决书的风格

**成功标志**：
```
✅ 转换成功！
📄 输入文件: ../wenshu-article-fetcher/output/{案号}.md
📄 输出文件: ../wenshu-article-fetcher/output/{案号}_formatted.html
🎨 使用主题: wenshu-legal
🌐 已在浏览器中打开预览
```

---

### 步骤4：发布到微信公众号

**执行命令**：
```bash
cd /home/node/.openclaw/workspace/wechat_article_skills/wechat-draft-publisher

python publisher.py \
  --title "{判决书标题}" \
  --content ../wenshu-article-fetcher/output/{案号}_formatted.html \
  --author "法律文书" \
  --digest "{案由} - {案号}"
```

**标题处理**：
- 使用判决书标题
- 如果标题过长，自动截断到64字符

**摘要生成**：
- 格式：`案由：XXX | 案号：XXX | 发布日期：XXX`

---

### 步骤5：确认发布结果

**成功响应**：
```
✓ 草稿创建成功!
  media_id: xxx

========================================
✓ 发布成功！请前往微信公众号后台查看草稿
========================================

📱 下一步操作：
1. 登录微信公众号后台：https://mp.weixin.qq.com
2. 进入"草稿箱"
3. 找到刚发布的文章
4. 预览效果并确认
5. 发布或定时发送
```

**提供给用户的完整信息**：
```
✅ 判决书已成功发布到微信公众号草稿箱！

📋 发布信息：
- 标题：{判决书标题}
- 案号：{案号}
- 案由：{案由}
- 发布日期：{日期}

📁 生成的文件：
- Markdown: ./output/{案号}.md
- HTML: ./output/{案号}_formatted.html

📱 请前往微信公众号后台查看草稿
```

---

## 🔧 完整工作流脚本

**使用一体化脚本**（推荐）：
```bash
cd /home/node/.openclaw/workspace/wechat_article_skills/wenshu-wechat-publisher

python publish_wenshu.py \
  --url "https://wenshu.court.gov.cn/..." \
  --author "法律文书"
```

---

## ❌ 错误处理

### 获取阶段错误

| 错误 | 原因 | 解决方案 |
|-----|------|---------|
| `无法找到文章内容容器` | 网站结构变化 | 检查是否需要更新 fetcher.py |
| `请求失败，状态码: 403` | Cookie过期 | 提示用户更新 Cookie |
| `无法从 URL 中提取 docId` | URL格式错误 | 请用户提供正确的文书网URL |

### 发布阶段错误

| 错误 | 原因 | 解决方案 |
|-----|------|---------|
| `AppSecret error` | 配置错误 | 检查 `~/.wechat-publisher/config.json` |
| `invalid ip not in whitelist` | IP不在白名单 | 引导用户添加IP到公众号白名单 |
| `标题过长` | 标题超过64字符 | 工具会自动截断，已处理 |

---

## 📋 执行检查清单

- [ ] 已获取有效的裁判文书网URL
- [ ] 已成功获取并解析判决书内容
- [ ] 已转换为HTML格式（wenshu-legal主题）
- [ ] 已成功发布到微信公众号草稿箱
- [ ] 已向用户提供完整的后续操作指引

---

## 💡 使用示例

**完整对话示例**：

```
用户：帮我获取这个判决书并发布到公众号
      https://wenshu.court.gov.cn/website/wenshu/181107ANFZ0BXSK4/index.html?docId=xxx

Claude：好的，我来帮您完成这个 workflow。

       第一步：获取判决书内容...
       [执行 fetcher.py]
       
       第二步：格式化为公众号样式...
       [执行 markdown_to_html.py]
       
       第三步：发布到微信草稿箱...
       [执行 publisher.py]
       
       ✅ 完成！判决书已发布到公众号草稿箱。
       
       📋 信息概览：
       - 标题：XXX
       - 案号：XXX
       - 案由：XXX
       
       请前往微信公众号后台查看。
```

---

**记住**：这个 skill 的核心是**一键自动化**，让用户无需关心中间步骤，只需提供URL即可完成发布！
