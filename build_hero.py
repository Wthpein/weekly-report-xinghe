# 生成首页横幅轮播图（base64 内嵌），可重复执行：只替换 HERO_SLIDES_START/END 之间的内容
import io, os, re, base64
from PIL import Image

HTML = r"C:\Users\X1C\Doubao\chats\2026-12-22\new-chat-3\周报网站\index.html"
LIB = r"D:\资料整理\女性向互动剧研发资料\07-锦书星河\02-概念图"
SIZE = (1600, 900)
Q = 58
START = "<!--HERO_SLIDES_START-->"
END = "<!--HERO_SLIDES_END-->"

SLIDES = [
    (os.path.join(LIB, "27-锦书星河-双世界主视觉.png"), "双世界主视觉 · 古今相隔一封信"),
    (os.path.join(LIB, "30-今夜有流星-天台约会.png"), "今夜有流星 · 天台约会"),
    ("hero_rain.jpg", "雨夜共伞 · 他把伞偏向她"),
    (os.path.join(LIB, "15-梁渡-伸手邀请登船.png"), "梁渡 · 伸手邀请登船"),
    ("hero_window.jpg", "月下窗边 · 一只纸鹤递过来"),
    (os.path.join(LIB, "26-古今相认.png"), "古今相认"),
    ("hero_girl.jpg", "灯会回眸 · 她先看到你"),
    (os.path.join(LIB, "07-望津城-水上灯会.png"), "望津城 · 水上灯会"),
]


def enc(p):
    im = Image.open(p).convert("RGB")
    w, h = im.size
    tw, th = 16, 9
    if w / h > tw / th:                      # 太宽就裁两边
        nw = int(h * tw / th)
        im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    else:                                    # 太高就裁上下
        nh = int(w * th / tw)
        im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
    im = im.resize(SIZE, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=Q, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


base = os.path.dirname(HTML)
html = io.open(HTML, encoding="utf-8").read()

assert html.count(START) == 1 and html.count(END) == 1, "标记不成对，先跑 repair_hero.py"

out = []
total = 0
for i, (src, alt) in enumerate(SLIDES):
    p = src if os.path.isabs(src) else os.path.join(base, src)
    b64, n = enc(p)
    total += n
    out.append('      <div class="slide%s"><img src="data:image/jpeg;base64,%s" alt="%s"></div>' %
               (" on" if i == 0 else "", b64, alt))

block = START + "\n" + "\n".join(out) + "\n      " + END
a = html.index(START)
b = html.index(END) + len(END)
html = html[:a] + block + html[b:]

io.open(HTML, "w", encoding="utf-8", newline="\n").write(html)
print("slides:", len(SLIDES), "| jpeg total KB:", round(total / 1024), "| html KB:", round(len(html.encode()) / 1024))
