#!/usr/bin/env python3
"""Draws Images/phone_app.png - a picture of the app screen, made from the same layout as the .aia
(build_aia.build_scm), so it always matches what App Inventor shows. Needs Chrome or Edge.

Run: python app_preview.py
"""
import html
import json
import os
import subprocess

import build_aia

ROOT = os.path.dirname(build_aia.HERE)
OUT = os.path.join(ROOT, "Images", "phone_app.png")
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
PHONE_W = 400


def col(ai):                       # "&HFFRRGGBB" -> "#RRGGBB"
    return "#" + ai[-6:]


def width(c):
    w = int(c.get("Width", "-1"))
    if w <= -1000:
        return f"{(-w - 1000)}%"
    return "100%" if w == -2 else (f"{w}px" if w > 0 else "auto")


def node(c):
    t = c["$Type"]
    if t in ("BluetoothClient", "Clock"):
        return ""
    if t == "HorizontalArrangement":
        return ('<div style="display:flex;justify-content:center;align-items:center;width:100%">' +
                "".join(node(k) for k in c.get("$Components", [])) + "</div>")
    txt = html.escape(c.get("Text", ""))
    st = f"width:{width(c)};"
    if "Height" in c and int(c["Height"]) > 0:
        st += f"height:{int(c['Height']) * 0.62:.0f}px;"
    fs = float(c.get("FontSize", 14)) * 0.95
    if t == "Label":
        st += (f"color:{col(c.get('TextColor', '&HFFFFFFFF'))};font-size:{fs}px;text-align:center;"
               f"font-weight:{'700' if c.get('FontBold') else '400'};flex:none;")
        return f'<div style="{st}">{txt}</div>'
    if t in ("Button", "ListPicker"):
        st += (f"background:{col(c['BackgroundColor'])};color:#fff;font-size:{fs * 0.78:.0f}px;font-weight:700;"
               "border-radius:9px;display:flex;align-items:center;justify-content:center;flex:none;"
               "box-shadow:0 2px 3px rgba(0,0,0,.4);")
        return f'<div style="{st}">{txt}</div>'
    if t == "Slider":
        p = (int(c["ThumbPosition"]) - int(c["MinValue"])) / (int(c["MaxValue"]) - int(c["MinValue"])) * 100
        return (f'<div style="width:{width(c)};height:22px;position:relative;margin:4px auto">'
                f'<div style="position:absolute;top:9px;left:0;right:0;height:4px;background:{col(c["ColorRight"])}"></div>'
                f'<div style="position:absolute;top:9px;left:0;width:{p}%;height:4px;background:{col(c["ColorLeft"])}"></div>'
                f'<div style="position:absolute;top:2px;left:calc({p}% - 9px);width:18px;height:18px;border-radius:9px;'
                f'background:{col(c["ColorLeft"])}"></div></div>')
    return ""


def main():
    form = json.loads(build_aia.build_scm().split("\n")[2])["Properties"]
    body = "".join(node(c) for c in form["$Components"])
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin:0; background:#e9e4e1; font-family:'Segoe UI',Roboto,Arial,sans-serif; }}
.phone {{ width:{PHONE_W}px; margin:26px auto; border-radius:38px; background:#111; padding:14px;
          box-shadow:0 14px 30px rgba(0,0,0,.35); }}
.bar {{ background:{col(form['PrimaryColor'])}; color:#fff; font-size:17px; font-weight:600; padding:12px 16px;
        border-radius:24px 24px 0 0; }}
.screen {{ background:{col(form['BackgroundColor'])}; padding:12px 10px 16px; border-radius:0 0 24px 24px;
           display:flex; flex-direction:column; align-items:center; gap:0; }}
</style></head><body><div class="phone"><div class="bar">{html.escape(form['Title'])}</div>
<div class="screen">{body}</div></div></body></html>"""
    tmp = os.path.join(ROOT, "Images", "_app.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(page)
    exe = next(b for b in BROWSERS if os.path.exists(b))
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--screenshot={OUT}", f"--window-size={PHONE_W + 80},676",
                    "file:///" + tmp.replace("\\", "/")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   timeout=60)
    os.remove(tmp)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
