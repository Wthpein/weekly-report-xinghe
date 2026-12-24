"""把 cv_*.jpg 压缩图注入 index.html 的 COV 对象（base64 内嵌，单文件交付用）。
用法：python build_covers.py
可重复执行：每次都整体替换 const COV = {...}; 这一段。
"""
import base64
import re
import pathlib

MAP = {
    "ss": "cv_ss.jpg",
    "fz": "cv_fz.jpg",
    "ly": "cv_ly.jpg",
    "mn": "cv_mn.jpg",
    "dz": "cv_dz.jpg",
}

here = pathlib.Path(__file__).parent
html_path = here / "index.html"

items = []
for key, name in MAP.items():
    data = (here / name).read_bytes()
    b64 = base64.b64encode(data).decode()
    items.append('  %s: "data:image/jpeg;base64,%s"' % (key, b64))

block = "const COV = {\n" + ",\n".join(items) + "\n};"

html = html_path.read_text(encoding="utf-8")
html, n = re.subn(r"const COV = \{[\s\S]*?\};", block, html, count=1)
assert n == 1, "COV 占位未找到"
html_path.write_text(html, encoding="utf-8")
print("injected covers:", len(items), "html bytes:", len(html.encode()))
