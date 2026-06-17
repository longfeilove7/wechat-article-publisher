# HTML海报生成技巧

用纯HTML+CSS+SVG生成海报，再用浏览器截图导出PNG。适用于：中标喜报、活动海报、通知公告等正式场合。

## 工作流

1. 写HTML文件（含内联CSS+SVG装饰）
2. `browser_navigate` 打开本地HTML文件
3. `browser_vision` 截图并分析效果
4. 复制截图到 `~/Documents/Hermes/`

## 设计规范

### 尺寸
- 标准海报：800×1120px（竖版）
- 横幅：1200×630px
- 手机壁纸：1080×1920px

### 配色方案（按场景）
| 场景 | 主色 | 辅色 | 金属色 |
|------|------|------|--------|
| 中标/喜报 | 中国红 `#b71c1c→#e53935` | 深红 `#8b0000` | 金色 `#FFD700` |
| 科技/商务 | 深蓝 `#0a1628→#1a3a5c` | 青色 `#00bcd4` | 银白 `#e0e0e0` |
| 教育/公益 | 蓝绿 `#00695c→#00897b` | 白色 | 金色点缀 |

### 装饰元素SVG模板

#### 祥云
```svg
<svg width="160" height="100" viewBox="0 0 160 100">
  <path d="M20,70 Q20,40 50,40 Q50,10 80,20 Q100,0 120,20 Q150,10 140,40 Q160,50 140,70 Z" 
        fill="rgba(255,215,0,0.6)"/>
</svg>
```

#### 华表
```svg
<svg width="50" height="500" viewBox="0 0 50 500">
  <rect x="18" y="80" width="14" height="380" rx="3" fill="rgba(255,215,0,0.7)"/>
  <path d="M10,80 Q10,50 25,40 Q40,50 40,80 Z" fill="rgba(255,215,0,0.8)"/>
  <circle cx="25" cy="35" r="10" fill="rgba(255,215,0,0.6)"/>
  <rect x="8" y="75" width="34" height="8" rx="4" fill="rgba(255,215,0,0.6)"/>
</svg>
```

#### 锦鲤
```svg
<svg width="120" height="80" viewBox="0 0 120 80">
  <ellipse cx="50" cy="30" rx="35" ry="18" fill="rgba(255,140,0,0.8)" 
           stroke="rgba(255,215,0,0.6)" stroke-width="1"/>
  <path d="M85,30 Q100,10 110,5 Q100,25 110,30 Q100,35 110,55 Q100,50 85,30Z" 
        fill="rgba(255,100,0,0.7)"/>
  <circle cx="22" cy="28" r="4" fill="#fff"/>
  <circle cx="22" cy="28" r="2" fill="#333"/>
</svg>
```

#### 角花边框
```svg
<svg width="60" height="60" viewBox="0 0 60 60">
  <path d="M0,0 L20,0 L20,4 L4,4 L4,20 L0,20Z" fill="rgba(255,215,0,0.5)"/>
</svg>
```

### 排版技巧
- 金色文字用 `text-shadow: 0 2px 4px rgba(0,0,0,0.4), 0 0 20px rgba(255,215,0,0.3)` 增加光晕
- 背景叠加多层 `radial-gradient` 增加质感
- 边框用双层（外层2px + 内层1px）增加精致感
- 信息卡片用 `backdrop-filter: blur(5px)` 半透明毛玻璃
- SVG装饰设置低opacity（0.12-0.35）避免喧宾夺主

## 注意事项

- 浏览器截图分辨率取决于viewport，可通过 `page.new_page(viewport={"width": 900, "height": 1200})` 控制
- `browser_vision` 截图质量足够用于社交媒体，但印刷需要更高分辨率
- 文件保存到 `~/Documents/Hermes/`（用户偏好）
