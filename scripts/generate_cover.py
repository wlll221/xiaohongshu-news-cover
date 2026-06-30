#!/usr/bin/env python3
"""
小红书资讯封面生成器
将新闻资讯/产品更新/技术动态转换为小红书风格的HTML封面卡片
"""

import base64
import io
import re
import sys
from pathlib import Path
from PIL import Image

# 配色方案（5色轮换）
COLOR_SCHEMES = [
    {"name": "紫色", "body_bg": "#E8E4EE", "desc": "技术/代码类"},
    {"name": "绿色", "body_bg": "#E2ECE5", "desc": "生态/自然类"},
    {"name": "红色", "body_bg": "#EBE1E1", "desc": "设计/创意类"},
    {"name": "蓝色", "body_bg": "#DDE7F0", "desc": "AI/智能类"},
    {"name": "黄色", "body_bg": "#EEE9DA", "desc": "未来/展望类"},
]

CARD_BG = "#F5F5F3"

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@300;400;500&display=swap');
  
  * {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }}
  
  body {{
    background: {body_bg};
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    padding: 20px;
    font-family: 'Noto Sans SC', sans-serif;
  }}
  
  .card {{
    width: 375px;
    height: 500px;
    background: {card_bg};
    border-radius: 20px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 8px 32px rgba(0,0,0,0.08);
  }}
  
  .text-section {{
    height: 55%;
    padding: 36px 32px 28px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    position: relative;
    z-index: 2;
  }}
  
  .brand-tag {{
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 2px;
    color: #999;
    margin-bottom: 16px;
    text-transform: uppercase;
  }}
  
  .main-title {{
    font-family: 'Noto Serif SC', serif;
    font-size: 28px;
    font-weight: 700;
    line-height: 1.3;
    color: #2C2C2C;
    margin-bottom: 8px;
    letter-spacing: -0.5px;
  }}
  
  .subtitle {{
    font-size: 11px;
    color: #888;
    letter-spacing: 1px;
    margin-bottom: 20px;
    font-weight: 300;
    flex-shrink: 0;
  }}
  
  .divider {{
    width: 24px;
    height: 2px;
    min-height: 2px;
    background: #2C2C2C;
    margin-bottom: 16px;
    flex-shrink: 0;
  }}
  
  .desc {{
    font-size: 12px;
    line-height: 1.8;
    color: #666;
    font-weight: 300;
  }}
  
  .desc p {{
    margin-bottom: 8px;
  }}
  
  .brand-icon {{
    position: absolute;
    top: 34px;
    right: 30px;
    width: 26px;
    height: 39px;
  }}
  
  .brand-icon svg {{
    width: 100%;
    height: 100%;
  }}
  
  .image-section {{
    height: 45%;
    position: relative;
    overflow: hidden;
  }}
  
  .image-section img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center top;
    display: block;
  }}
  
  .text-bg-gradient {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 90px;
    background: linear-gradient(
      to bottom,
      rgba(0,0,0,0) 0%,
      rgba(0,0,0,0.7) 100%
    );
    pointer-events: none;
    z-index: 1;
  }}
  
  .image-caption {{
    position: absolute;
    bottom: 18px;
    left: 28px;
    right: 28px;
    color: rgba(255,255,255,0.95);
    font-size: 11.5px;
    line-height: 1.7;
    font-weight: 400;
    letter-spacing: 0.5px;
    z-index: 2;
  }}
</style>
</head>
<body>
  <div class="card">
    <div class="text-section">
      <div class="brand-icon">
        {brand_svg}
      </div>
      
      <div class="brand-tag">{brand_tag}</div>
      
      <div class="main-title">{main_title}</div>
      
      <div class="subtitle">{subtitle}</div>
      
      <div class="divider"></div>
      
      <div class="desc">
        {desc_html}
      </div>
    </div>
    
    <div class="image-section">
      <img src="{image_data_uri}" alt="cover image">
      <div class="text-bg-gradient"></div>
      <div class="image-caption">{image_caption}</div>
    </div>
  </div>
</body>
</html>
'''

FIGMA_SVG = '''<svg viewBox="0 0 38 57" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M19 28.5C19 23.2533 23.2533 19 28.5 19C33.7467 19 38 23.2533 38 28.5C38 33.7467 33.7467 38 28.5 38C23.2533 38 19 33.7467 19 28.5Z" fill="#1ABCFE"/>
          <path d="M0 47.5C0 42.2533 4.25329 38 9.5 38H19V47.5C19 52.7467 14.7467 57 9.5 57C4.25329 57 0 52.7467 0 47.5Z" fill="#0ACF83"/>
          <path d="M19 0V19H28.5C33.7467 19 38 14.7467 38 9.5C38 4.25329 33.7467 0 28.5 0H19Z" fill="#FF7262"/>
          <path d="M0 9.5C0 4.25329 4.25329 0 9.5 0H19V19H9.5C4.25329 19 0 14.7467 0 9.5Z" fill="#F24E1E"/>
          <path d="M0 28.5C0 23.2533 4.25329 19 9.5 19H19V38H9.5C4.25329 38 0 33.7467 0 28.5Z" fill="#A259FF"/>
        </svg>'''


def compress_image(image_path: str, max_width: int = 800, max_height: int = 450, quality: int = 85) -> str:
    """压缩图片并返回base64 data URI"""
    img = Image.open(image_path)
    
    # 计算缩放比例
    ratio = max_width / img.size[0]
    new_h = int(img.size[1] * ratio)
    
    # 限制高度
    if new_h > max_height:
        new_h = max_height
        ratio = max_height / img.size[1]
        max_width = int(img.size[0] * ratio)
    
    img_resized = img.resize((max_width, new_h), Image.LANCZOS).convert('RGB')
    buf = io.BytesIO()
    img_resized.save(buf, format='JPEG', quality=quality)
    img_b64 = base64.b64encode(buf.getvalue()).decode()
    
    return f"data:image/jpeg;base64,{img_b64}"


def generate_cover(
    main_title: str,
    subtitle: str,
    desc_lines: list,
    image_path: str,
    brand_tag: str = "FIGMA CONFIG 2026",
    image_caption: str = "",
    color_index: int = 0,
    brand_svg: str = None,
    output_path: str = None
) -> str:
    """
    生成小红书封面HTML
    
    Args:
        main_title: 主标题（如"代码层 / Code Layers"）
        subtitle: 副标题
        desc_lines: 描述文本列表（每段一个字符串）
        image_path: 配图路径
        brand_tag: 品牌标签
        image_caption: 图片底部说明文字
        color_index: 配色序号（0-4）
        brand_svg: 品牌Logo SVG（默认Figma）
        output_path: 输出文件路径
    
    Returns:
        生成的HTML文件路径
    """
    # 选择配色
    color_scheme = COLOR_SCHEMES[color_index % len(COLOR_SCHEMES)]
    
    # 处理描述文本
    desc_html = "\n        ".join([f"<p>{line}</p>" for line in desc_lines])
    
    # 压缩图片
    image_data_uri = compress_image(image_path)
    
    # 使用默认Figma SVG如果没有提供
    if brand_svg is None:
        brand_svg = FIGMA_SVG
    
    # 填充模板
    html = HTML_TEMPLATE.format(
        title=main_title.replace(" / ", " "),
        body_bg=color_scheme["body_bg"],
        card_bg=CARD_BG,
        brand_svg=brand_svg,
        brand_tag=brand_tag,
        main_title=main_title,
        subtitle=subtitle,
        desc_html=desc_html,
        image_data_uri=image_data_uri,
        image_caption=image_caption
    )
    
    # 输出文件
    if output_path is None:
        safe_name = re.sub(r'[^\w\s-]', '', main_title.split(" / ")[0]).strip().replace(" ", "_")
        output_path = f"./output/{safe_name}_cover.html"
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(html)
    print(f"封面已生成: {output_path}")
    print(f"配色: {color_scheme['name']} ({color_scheme['body_bg']})")
    
    return output_path


def batch_generate(covers: list, start_color_index: int = 0) -> list:
    """
    批量生成封面
    
    Args:
        covers: 封面配置列表，每项为dict包含main_title, subtitle, desc_lines, image_path等
        start_color_index: 起始配色序号
    
    Returns:
        生成的文件路径列表
    """
    output_paths = []
    for i, cover in enumerate(covers):
        color_index = (start_color_index + i) % len(COLOR_SCHEMES)
        path = generate_cover(color_index=color_index, **cover)
        output_paths.append(path)
    return output_paths


if __name__ == "__main__":
    # 示例用法
    if len(sys.argv) > 1:
        import json
        config = json.loads(sys.argv[1])
        if isinstance(config, list):
            batch_generate(config)
        else:
            generate_cover(**config)
    else:
        print("用法: python generate_cover.py '{json_config}'")
        print("或: python generate_cover.py '[{cover1}, {cover2}, ...]'")
