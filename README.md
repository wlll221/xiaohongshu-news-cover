# xiaohongshu-news-cover

将新闻资讯、产品更新、技术动态等内容转换为小红书风格图文封面。

## 功能

- 支持从文本、文档链接或图片输入生成封面
- 375×500px（3:4 小红书标准比例）HTML 卡片
- 双语标题（中文 / English）
- 5色配色自动轮换（紫/绿/红/蓝/黄）
- 支持批量生成系列封面
- 图片自动压缩 + base64 内嵌，单文件可预览

## 快速开始

### 依赖

```bash
pip install Pillow
```

### 单张生成

```python
from scripts.generate_cover import generate_cover

generate_cover(
    main_title="代码层 / Code Layers",
    subtitle="代码层登上画布",
    desc_lines=["描述段落1", "描述段落2"],
    image_path="/path/to/image.png",
    brand_tag="YOUR BRAND",
    image_caption="图片说明文字",
    color_index=0  # 0=紫, 1=绿, 2=红, 3=蓝, 4=黄
)
```

### 批量生成

```python
from scripts.generate_cover import batch_generate

covers = [
    {"main_title": "...", "subtitle": "...", "desc_lines": [...], "image_path": "..."},
]
batch_generate(covers, start_color_index=0)
```

### 命令行

```bash
python scripts/generate_cover.py '{"main_title": "...", "subtitle": "...", "desc_lines": [...], "image_path": "..."}'
```

## 配色方案

| 序号 | 色系 | 背景色 | 适用场景 |
|-----|------|--------|---------|
| 0 | 紫色 | #E8E4EE | 技术/代码 |
| 1 | 绿色 | #E2ECE5 | 生态/自然 |
| 2 | 红色 | #EBE1E1 | 设计/创意 |
| 3 | 蓝色 | #DDE7F0 | AI/智能 |
| 4 | 黄色 | #EEE9DA | 未来/展望 |

## 输出

- 文件保存到 `./output/` 目录
- 自包含 HTML，所有图片 base64 内嵌
- 文件大小通常 < 500KB

## License

MIT
