# R-Markdown Editor Design Patterns for WeChat

Extracted from well-formatted WeChat articles using the R-Markdown editor.

## Card Layout

```css
/* Main card */
margin: 0px 0px 30px;
box-shadow: rgba(15,23,42,0.05) 0px 10px 24px;
border-radius: 14px;
border: 1px solid rgba(229,231,235,0.9);
overflow: hidden;
background: linear-gradient(135deg, rgb(248,250,252) 0%, rgb(238,244,251) 100%);

/* Inner content area */
padding: 20px;
background: rgba(255,255,255,0.92);
```

## Typography

| Element | Size | Weight | Color | Spacing |
|---------|------|--------|-------|---------|
| Category tag | 10px | 800 | #6c5ce7 | 2.4px uppercase |
| Title | 28px | 900 | rgb(17,24,39) | -0.5px |
| Subtitle | 14px | 400 | rgb(71,85,105) | normal |
| Topic tag | 10px | 700 | #576B95 | 0.02em |
| Reading time label | 10px | 800 | rgb(148,163,184) | 0.4px |
| Body text | 16px | 400 | #333 | 0.01em |

## Reading Time Indicator

```css
/* Purple box */
display: inline-block;
width: 64px;
height: 64px;
line-height: 64px;
text-align: center;
border-radius: 10px;
background-color: #6c5ce7;
box-shadow: rgba(15,23,42,0.16) 0px 12px 24px;

/* Number inside */
font-size: 30px;
color: rgb(255,255,255);
font-weight: 900;
letter-spacing: -1px;
```

## Topic Tags

```css
display: inline-block;
margin: 0px 8px 0px 0px;
font-size: 10px;
color: #576B95;
font-weight: 700;
letter-spacing: 0.02em;
```

## Chapter Headers

```css
/* Chapter number */
font-size: 10px;
color: #6c5ce7;
letter-spacing: 2.4px;
text-transform: uppercase;
font-weight: 800;

/* Chapter title */
font-size: 20px;
font-weight: 900;
color: rgb(17,24,39);
line-height: 1.2;
```

## Color Palette

| Role | Color | Usage |
|------|-------|-------|
| Primary accent | #6c5ce7 | Tags, buttons, indicators |
| Text primary | rgb(17,24,39) | Titles, headings |
| Text secondary | rgb(71,85,105) | Subtitles, descriptions |
| Text muted | rgb(148,163,184) | Labels, metadata |
| Topic link | #576B95 | Hashtag links |
| Background gradient start | rgb(248,250,252) | Card backgrounds |
| Background gradient end | rgb(238,244,251) | Card backgrounds |
| Border | rgba(229,231,235,0.9) | Card borders |

## Box Shadows

```css
/* Subtle shadow for cards */
box-shadow: rgba(15,23,42,0.05) 0px 10px 24px;

/* Stronger shadow for elevated elements */
box-shadow: rgba(15,23,42,0.16) 0px 12px 24px;

/* Light shadow for depth */
box-shadow: rgba(15,23,42,0.04) 0px 12px 30px;
```

## Gradient Backgrounds

```css
/* Card background (light blue-gray) */
background: linear-gradient(135deg, rgb(248,250,252) 0%, rgb(238,244,251) 100%);

/* Purple tint for highlights */
background: linear-gradient(120deg, rgba(108,92,231,0.1) 0%, rgba(108,92,231,0.16) 100%);

/* Progress bar gradient */
background: linear-gradient(90deg, rgba(148,163,184,0.35), rgba(148,163,184,0.85));
```

## Poster Design Application

When creating promotional posters (二维码海报、推广图), apply these patterns:

1. **Use card layout** with rounded corners (14px) and subtle shadow
2. **Purple accent color** for tags and interactive elements
3. **Clear typography hierarchy**: Title > Subtitle > Description > Metadata
4. **Reading time indicator** as a visual anchor
5. **Gradient backgrounds** instead of solid colors
6. **Topic/category tags** with consistent styling

## Pillow Implementation Notes

```python
# Font loading (Arch Linux)
try:
    font_bold = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", size)
    font_regular = ImageFont.truetype("/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", size)
except:
    font_bold = ImageFont.truetype("/usr/share/fonts/google-noto-cjk/NotoSansCJK-Bold.ttc", size)
    font_regular = ImageFont.truetype("/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc", size)

# Rounded rectangle with shadow
def draw_shadowed_rounded_rect(draw, x, y, w, h, radius=14, shadow_offset=4):
    # Draw shadow layers
    for i in range(shadow_offset):
        alpha = int(20 * (shadow_offset - i) / shadow_offset)
        draw.rounded_rectangle(
            [x+i, y+i, x+w+i, y+h+i],
            radius=radius,
            fill=(15, 23, 42, alpha)
        )
    # Draw main rectangle
    draw.rounded_rectangle(
        [x, y, x+w, y+h],
        radius=radius,
        fill='white'
    )
```
