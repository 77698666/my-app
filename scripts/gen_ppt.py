# -*- coding: utf-8 -*-
"""物业访客预约系统 — 8页精简PPT"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

NAVY   = RGBColor(0x1B, 0x2A, 0x4A)
BLUE   = RGBColor(0x2E, 0x6B, 0xE6)
ORANGE = RGBColor(0xF2, 0x8C, 0x28)
GREY   = RGBColor(0x5A, 0x63, 0x72)
LIGHT  = RGBColor(0xF4, 0xF6, 0xFA)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
FONT   = "微软雅黑"

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]

def slide():
    return prs.slides.add_slide(BLANK)

def rect(s, x, y, w, h, c, l=None):
    sp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = c
    if l is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = l
        sp.line.width = Pt(1)
    sp.shadow.inherit = False
    return sp

def rrect(s, x, y, w, h, c, l=None):
    sp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = c
    if l is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = l
        sp.line.width = Pt(1.25)
    sp.shadow.inherit = False
    return sp

def txt(s, x, y, w, h, t, sz, c, b=False, a=PP_ALIGN.LEFT, anc=MSO_ANCHOR.TOP, ls=1.0):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anc
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(2)
    for i, ln in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = a
        p.line_spacing = ls
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(sz)
        r.font.bold = b
        r.font.color.rgb = c
        r.font.name = FONT
    return tb

def footer(s, i, n):
    txt(s, Inches(0.5), Inches(7.05), Inches(6), Inches(0.35),
        "物业访客预约系统", 9, GREY)
    txt(s, Inches(11.3), Inches(7.05), Inches(1.6), Inches(0.35),
        f"{i:02d} / {n:02d}", 9, GREY, a=PP_ALIGN.RIGHT)

def title_bar(s, kicker, title):
    rect(s, Inches(0.5), Inches(0.55), Inches(0.12), Inches(0.95), BLUE)
    txt(s, Inches(0.78), Inches(0.5), Inches(8), Inches(0.4), kicker, 12, BLUE, b=True)
    txt(s, Inches(0.78), Inches(0.86), Inches(11.5), Inches(0.7), title, 28, NAVY, b=True)

N = 8
IMG_DIR = r"D:\code-final\docs\01-requirements-planning\images"
# fallback path
import os
if not os.path.isdir(IMG_DIR):
    IMG_DIR = r"D:\code-final\docs\01-需求与规划\images"

print(">>> P1 封面")
s = slide()
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, 0, Inches(0.35), SH, BLUE)
rect(s, Inches(0.9), Inches(2.0), Inches(2.2), Inches(0.10), ORANGE)
txt(s, Inches(0.9), Inches(2.25), Inches(11), Inches(1.4),
    "物业访客预约系统", 48, WHITE, b=True)
txt(s, Inches(0.95), Inches(3.55), Inches(11), Inches(0.7),
    "从预约提交到门岗放行的全流程闭环设计", 20, RGBColor(0xC6, 0xD4, 0xF0))
for i, t in enumerate(["线上预约", "凭证通行", "人车关联"]):
    rrect(s, Inches(0.95 + i * 2.0), Inches(4.6), Inches(1.75), Inches(0.6), BLUE)
    txt(s, Inches(0.95 + i * 2.0), Inches(4.6), Inches(1.75), Inches(0.6), t, 14, WHITE, b=True, a=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE)
txt(s, Inches(0.95), Inches(6.4), Inches(11), Inches(0.5),
    "项目交付团队    |    2026.06", 13, RGBColor(0x9F, 0xB0, 0xD0))
print(">>> P1 done")

print(">>> P2 项目概述")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "01 OVERVIEW", "项目概述与建设意义")
rrect(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(0.9), Inches(2.0), Inches(0.12), Inches(4.8), BLUE)
txt(s, Inches(1.2), Inches(2.15), Inches(5.0), Inches(0.5), "项目背景", 18, NAVY, b=True)
txt(s, Inches(1.2), Inches(2.8), Inches(5.0), Inches(3.6),
    "物业管理场景中，外来访客进出管理是日常安防的关键环节。\n\n"
    "当前依赖人工纸质登记与电话确认，存在四大痛点：\n\n"
    "① 登记效率低 — 高峰期排队等候\n"
    "② 被访人确认脱节 — 电话核实困难\n"
    "③ 记录难追溯 — 纸质归档检索困难\n"
    "④ 车辆管理缺位 — 人车信息散乱",
    13, GREY, ls=1.15)
rrect(s, Inches(6.8), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(6.8), Inches(2.0), Inches(0.12), Inches(4.8), ORANGE)
txt(s, Inches(7.1), Inches(2.15), Inches(5.0), Inches(0.5), "建设目标", 18, NAVY, b=True)
for i, g in enumerate(["访客预约线上化", "被访人在线确认", "凭证化高效核验", "车辆进出独立登记", "来访记录可追溯"]):
    rrect(s, Inches(7.1), Inches(2.85 + i * 0.8), Inches(5.0), Inches(0.65), WHITE)
    txt(s, Inches(7.3), Inches(2.85 + i * 0.8), Inches(4.6), Inches(0.65), f"0{i+1}  {g}", 14, NAVY, anc=MSO_ANCHOR.MIDDLE)
footer(s, 2, N)
print(">>> P2 done")

print(">>> P3 角色与流程")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "02 FLOW", "业务角色与核心流程")
roles = [
    ("访客", "计划进入园区的外来人员", "发起预约、查看凭证、取消预约"),
    ("被访人", "园区内接待访客的业主/员工", "确认或拒绝来访请求"),
    ("门岗", "出入口安防核验的保安人员", "核验身份、登记进出、车辆管理"),
]
for i, (name, desc, duty) in enumerate(roles):
    x = Inches(0.9 + i * 4.0)
    rrect(s, x, Inches(2.0), Inches(3.6), Inches(1.8), LIGHT)
    rect(s, x, Inches(2.0), Inches(3.6), Inches(0.10), BLUE)
    txt(s, x, Inches(2.2), Inches(3.6), Inches(0.5), name, 20, NAVY, b=True, a=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.2), Inches(2.75), Inches(3.2), Inches(0.4), desc, 11, GREY, a=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.2), Inches(3.2), Inches(3.2), Inches(0.45), duty, 12, BLUE, a=PP_ALIGN.CENTER)
steps = [
    ("1", "访客预约", "填写来访信息\n提交预约申请"),
    ("2", "被访人确认", "在线同意/拒绝\n生成通行凭证"),
    ("3", "门岗核验", "扫码/凭证码/手机号\n三种方式核验"),
    ("4", "进出登记", "人员到访/离场\n车辆进场/离场"),
]
for i, (no, title, desc) in enumerate(steps):
    x = Inches(0.9 + i * 3.1)
    rrect(s, x, Inches(4.3), Inches(2.7), Inches(2.5), WHITE, BLUE)
    rrect(s, x + Inches(0.9), Inches(4.1), Inches(0.9), Inches(0.45), BLUE)
    txt(s, x + Inches(0.9), Inches(4.1), Inches(0.9), Inches(0.45), no, 18, WHITE, b=True, a=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE)
    txt(s, x, Inches(4.65), Inches(2.7), Inches(0.5), title, 16, NAVY, b=True, a=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.15), Inches(5.2), Inches(2.4), Inches(1.2), desc, 12, GREY, a=PP_ALIGN.CENTER, ls=1.15)
footer(s, 3, N)
print(">>> P3 done")

print(">>> P4 流程详解")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "02 FLOW", "核心流程详解：预约到放行")
flows = [
    ("访客预约", "在线填写姓名、手机号、被访人、来访事由、\n来访时间、隊行人员及车辆信息，提交预约", BLUE),
    ("被访人确认", "收到待确认请求，在线同意或拒绝；\n确认后自动生成访客凭证（二维码+数字码）", RGBColor(0x00, 0x96, 0x88)),
    ("门岗核验", "扫码/凭证码/手机号三种方式调出预约；\n核验通过后执行到访登记", ORANGE),
    ("进出登记", "人员到访/离场登记 + 车辆进场/离场登记；\n人车离场关联：车辆未离场则人员不可离场", RGBColor(0xE5, 0x39, 0x35)),
]
for i, (title, desc, color) in enumerate(flows):
    y = Inches(2.0 + i * 1.3)
    rrect(s, Inches(0.9), y, Inches(11.5), Inches(1.1), LIGHT)
    rect(s, Inches(0.9), y, Inches(0.12), Inches(1.1), color)
    rrect(s, Inches(1.2), y + Inches(0.2), Inches(1.6), Inches(0.7), color)
    txt(s, Inches(1.2), y + Inches(0.2), Inches(1.6), Inches(0.7), title, 14, WHITE, b=True, a=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(3.1), y + Inches(0.08), Inches(9.0), Inches(0.95), desc, 13, GREY, ls=1.15)
footer(s, 4, N)
print(">>> P4 done")

print(">>> P5 设计思考：通行码+车辆")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "03 THINKING", "设计思考：通行码与外来车辆管理")
rrect(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(0.10), BLUE)
txt(s, Inches(1.2), Inches(2.2), Inches(5.0), Inches(0.5), "\U0001f511 通行码双重设计", 18, NAVY, b=True)
code_items = [
    ("二维码扫码核验", "门岗扫描访客凭证上的二维码，快速调出预约信息，\n操作效率高，适合正常网络环境"),
    ("数字凭证码备用", "手机没电、屏幕损坏、网络异常时，\n门岗可手动输入数字凭证码完成核验"),
    ("有效期绑定", "凭证有效期与预约来访时间段一致，\n过期自动失效，避免凭证滥用"),
]
for i, (t, d) in enumerate(code_items):
    y = Inches(2.9 + i * 1.25)
    rrect(s, Inches(1.2), y, Inches(5.0), Inches(1.05), WHITE)
    txt(s, Inches(1.4), y + Inches(0.08), Inches(4.6), Inches(0.4), t, 14, BLUE, b=True)
    txt(s, Inches(1.4), y + Inches(0.45), Inches(4.6), Inches(0.55), d, 11, GREY, ls=1.1)

rrect(s, Inches(6.8), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(6.8), Inches(2.0), Inches(5.6), Inches(0.10), ORANGE)
txt(s, Inches(7.1), Inches(2.2), Inches(5.0), Inches(0.5), "\U0001f697 外来车辆管理", 18, NAVY, b=True)
car_items = [
    ("人车关联登记", "预约时登记车牌号，门岗核对实际车牌，\n防止车辆冒用访客身份进入园区"),
    ("停车位分配", "车辆进场时门岗分配停车位，\n便于园区车辆调度与追溯"),
    ("人车离场关联", "人员离场前须先完成车辆离场登记，\n防止人员离场但车辆滞留园区"),
]
for i, (t, d) in enumerate(car_items):
    y = Inches(2.9 + i * 1.25)
    rrect(s, Inches(7.1), y, Inches(5.0), Inches(1.05), WHITE)
    txt(s, Inches(7.3), y + Inches(0.08), Inches(4.6), Inches(0.4), t, 14, ORANGE, b=True)
    txt(s, Inches(7.3), y + Inches(0.45), Inches(4.6), Inches(0.55), d, 11, GREY, ls=1.1)
footer(s, 5, N)
print(">>> P5 done")

print(">>> P6 设计思考：隊行+异常")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "03 THINKING", "设计思考：隊行人员与异常处理")
rrect(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(0.9), Inches(2.0), Inches(5.6), Inches(0.10), RGBColor(0x00, 0x96, 0x88))
txt(s, Inches(1.2), Inches(2.2), Inches(5.0), Inches(0.5), "\U0001f465 隊行人员动态管理", 18, NAVY, b=True)
txt(s, Inches(1.2), Inches(2.85), Inches(5.0), Inches(3.6),
    "设计方案\n"
    "隊行人数 > 0 时，动态展开对应数量的姓名输入项；\n"
    "改回 0 时自动收起并清空已填内容。\n\n"
    "思考\n"
    "① 安全追溯：万一有异常事件，能精确知道当时谁进了园区\n"
    "② 动态表单：按需展开，不干扰主流程填写体验\n"
    "③ 完整性校验：隊行人数 > 0 但姓名未填齐时阻止提交",
    13, GREY, ls=1.15)
rrect(s, Inches(6.8), Inches(2.0), Inches(5.6), Inches(4.8), LIGHT)
rect(s, Inches(6.8), Inches(2.0), Inches(5.6), Inches(0.10), RGBColor(0xE5, 0x39, 0x35))
txt(s, Inches(7.1), Inches(2.2), Inches(5.0), Inches(0.5), "⚠️ 异常场景拦截", 18, NAVY, b=True)
exceptions = [
    ("预约未生效", "状态为待确认/已拒绝/已取消时，门岗核验提示「预约未生效」"),
    ("预约已过期", "来访时间段已过期，核验提示「预约已过期」"),
    ("重复到访", "已登记到访的预约，再次到访登记时阻止操作"),
    ("车辆未离场", "人员离场时若车辆未先离场，阻止人员离场操作"),
    ("凭证失效", "预约取消后，门岗核验该凭证时提示预约未生效"),
]
for i, (t, d) in enumerate(exceptions):
    y = Inches(2.85 + i * 0.75)
    rrect(s, Inches(7.1), y, Inches(5.0), Inches(0.62), WHITE)
    txt(s, Inches(7.3), y + Inches(0.05), Inches(4.6), Inches(0.3), t, 12, RGBColor(0xE5, 0x39, 0x35), b=True)
    txt(s, Inches(7.3), y + Inches(0.32), Inches(4.6), Inches(0.28), d, 11, GREY)
footer(s, 6, N)
print(">>> P6 done")

print(">>> P7 技术实现")
s = slide()
rect(s, 0, 0, SW, SH, WHITE)
title_bar(s, "04 TECH", "技术实现方案")
stack = [
    ("Vue 3 + TypeScript", "组合式开发，类型安全"),
    ("Vite", "快速构建与热更新"),
    ("Element Plus + Tailwind", "UI 组件 + 原子化样式"),
    ("Pinia", "状态管理，三端数据联动"),
    ("Vue Router", "按角色视角划分路由"),
]
for i, (name, desc) in enumerate(stack):
    x = Inches(0.9 + i * 2.4)
    rrect(s, x, Inches(2.0), Inches(2.1), Inches(1.5), LIGHT, BLUE)
    txt(s, x, Inches(2.15), Inches(2.1), Inches(0.6), name, 13, NAVY, b=True, a=PP_ALIGN.CENTER)
    txt(s, x, Inches(2.75), Inches(2.1), Inches(0.6), desc, 11, GREY, a=PP_ALIGN.CENTER)
rrect(s, Inches(0.9), Inches(3.9), Inches(11.5), Inches(2.8), LIGHT)
rect(s, Inches(0.9), Inches(3.9), Inches(0.12), Inches(2.8), BLUE)
txt(s, Inches(1.2), Inches(4.05), Inches(5.0), Inches(0.5), "三端数据联动机制", 18, NAVY, b=True)
txt(s, Inches(1.2), Inches(4.6), Inches(5.5), Inches(1.8),
    "访客端、被访人端、门岗端共享同一数据来源（Pinia 状态管理）。\n\n"
    "预约状态变更（提交→确认→到访→离场→取消）即时反映到所有视图。\n\n"
    "本期前端模拟数据驱动，预留后端对接能力，\n"
    "后续接入真实服务时仅需替换数据来源。",
    13, GREY, ls=1.15)
img_path = IMG_DIR + "\\system-architecture.png"
if os.path.exists(img_path):
    im = Image.open(img_path)
    iw, ih = im.size
    box_w, box_h = Inches(5.0), Inches(2.4)
    scale = min(box_w / iw, box_h / ih)
    w = int(iw * scale)
    h = int(ih * scale)
    s.shapes.add_picture(img_path, Inches(7.2), Inches(4.15), w, h)
footer(s, 7, N)
print(">>> P7 done")

print(">>> P8 总结")
s = slide()
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, 0, Inches(0.35), SH, BLUE)
rect(s, Inches(0.9), Inches(1.5), Inches(2.2), Inches(0.10), ORANGE)
txt(s, Inches(0.9), Inches(1.75), Inches(11), Inches(0.8), "项目总结", 36, WHITE, b=True)
summaries = [
    ("流程闭环", "从访客预约→被访人确认→凭证生成→门岗核验→进出登记，实现完整闭环"),
    ("人车关联", "外来车辆独立登记，人车离场关联，解决车辆管理缺位问题"),
    ("凭证化通行", "二维码+数字凭证码双重设计，覆盖多种核验场景"),
    ("异常兆底", "预约过期、重复到访、车辆未离场等场景均有拦截逻辑"),
    ("三端联动", "访客端/被访人端/门岗端数据实时同步，角色权限隔离"),
]
for i, (t, d) in enumerate(summaries):
    y = Inches(2.8 + i * 0.88)
    rrect(s, Inches(0.9), y, Inches(11.5), Inches(0.75), RGBColor(0x24, 0x35, 0x56))
    txt(s, Inches(1.2), y + Inches(0.05), Inches(2.2), Inches(0.65), t, 16, ORANGE, b=True, anc=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(3.5), y + Inches(0.05), Inches(8.5), Inches(0.65), d, 14, RGBColor(0xC6, 0xD4, 0xF0), anc=MSO_ANCHOR.MIDDLE)
txt(s, Inches(0.95), Inches(6.5), Inches(11), Inches(0.5), "感谢聊听", 20, WHITE, a=PP_ALIGN.CENTER)
footer(s, 8, N)
print(">>> P8 done")

prs.save(r"D:\code-final\docs\物业访客预约系统-项目汇报.pptx")
print(">>> DONE: D:\\code-final\\docs\\物业访客预约系统-项目汇报.pptx")
