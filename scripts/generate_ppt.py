# -*- coding: utf-8 -*-
"""
物业访客预约系统 - 项目汇报PPT生成脚本
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ==================== 颜色常量 ====================
BLUE_PRIMARY = RGBColor(0x3B, 0x82, 0xF6)  # 主色蓝
BLUE_DARK = RGBColor(0x1E, 0x40, 0xAF)  # 深蓝
BLUE_LIGHT = RGBColor(0xDB, 0xEA, 0xFE)  # 浅蓝背景
GRAY_900 = RGBColor(0x11, 0x18, 0x27)  # 深灰文字
GRAY_700 = RGBColor(0x37, 0x41, 0x51)  # 正文
GRAY_500 = RGBColor(0x6B, 0x72, 0x80)  # 次要文字
GRAY_200 = RGBColor(0xE5, 0xE7, 0xEB)  # 边框
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x10, 0xB9, 0x81)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
RED = RGBColor(0xEF, 0x44, 0x44)


def add_bg(slide, color=WHITE):
    """设置幻灯片背景色"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape(slide, left, top, width, height, fill_color, border_color=None, radius=None):
    """添加圆角矩形"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=14,
                 color=GRAY_900, bold=False, alignment=PP_ALIGN.LEFT):
    """添加文本框"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.alignment = alignment
    return txBox


def add_multi_text(slide, left, top, width, height, lines):
    """添加多行文本，lines = [(text, size, color, bold, align), ...]"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, (text, size, color, bold, align) in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.bold = bold
        p.alignment = align
        p.space_after = Pt(6)
    return txBox


def add_bullet_list(slide, left, top, width, height, items, font_size=13, color=GRAY_700):
    """添加项目符号列表"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.space_after = Pt(4)
    return txBox


# ==================== 创建PPT ====================
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


# ==================== 第1页：封面 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
add_bg(slide, WHITE)

# 左侧蓝色装饰条
add_shape(slide, Inches(0), Inches(0), Inches(0.4), Inches(7.5), BLUE_PRIMARY)

# 标题
add_multi_text(slide, Inches(1.2), Inches(1.8), Inches(8), Inches(4), [
    ("物业访客预约系统", 42, GRAY_900, True, PP_ALIGN.LEFT),
    ("", 10, GRAY_500, False, PP_ALIGN.LEFT),
    ("AI驱动的产品设计与实现", 28, BLUE_PRIMARY, True, PP_ALIGN.LEFT),
    ("", 10, GRAY_500, False, PP_ALIGN.LEFT),
    ("从一句话需求到完整前端原型", 16, GRAY_500, False, PP_ALIGN.LEFT),
])

# 右侧信息卡片
card = add_shape(slide, Inches(9.5), Inches(2), Inches(3.2), Inches(3.5), BLUE_LIGHT, BLUE_PRIMARY)
add_multi_text(slide, Inches(9.8), Inches(2.3), Inches(2.8), Inches(3), [
    ("技术栈", 12, GRAY_500, False, PP_ALIGN.LEFT),
    ("Vue 3 + TypeScript", 14, GRAY_700, True, PP_ALIGN.LEFT),
    ("Element Plus + Tailwind", 14, GRAY_700, True, PP_ALIGN.LEFT),
    ("Pinia状态管理", 14, GRAY_700, True, PP_ALIGN.LEFT),
    ("", 8, GRAY_500, False, PP_ALIGN.LEFT),
    ("AI工具", 12, GRAY_500, False, PP_ALIGN.LEFT),
    ("Claude Code + SDAD", 14, GRAY_700, True, PP_ALIGN.LEFT),
])

# 底部信息
add_text_box(slide, Inches(1.2), Inches(6.5), Inches(5), Inches(0.5),
             "2026年6月  |  前端原型演示", 12, GRAY_500)


# ==================== 第2页：选题背景 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

# 页面标题
add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "选题背景", 32, GRAY_900, True)
add_text_box(slide, Inches(0.8), Inches(1.1), Inches(8), Inches(0.4),
             "传统访客管理的四大痛点", 16, GRAY_500)

# 四个痛点卡片
pain_points = [
    ("登记效率低", "访客到达后现场填写纸质单据\n门岗逐项手抄核对\n高峰期排队等候", ORANGE),
    ("确认脱节", "门岗需电话联系被访人核实身份\n无法确认时只能放行或拒绝\n存在安全隐患与误判", RED),
    ("记录难追溯", "纸质登记难以归档与检索\n访客来访历史缺乏完整记录\n事后追溯困难", GRAY_500),
    ("车辆管理缺位", "访客车辆进出缺少关联记录\n停车与离场信息散乱\n难以统一管理", BLUE_DARK),
]

for i, (title, desc, color) in enumerate(pain_points):
    x = Inches(0.8 + i * 3.1)
    y = Inches(2)
    card = add_shape(slide, x, y, Inches(2.8), Inches(3.8), WHITE, GRAY_200)

    # 顶部色条
    add_shape(slide, x, y, Inches(2.8), Inches(0.15), color)

    # 编号
    add_text_box(slide, x + Inches(0.3), y + Inches(0.4), Inches(0.5), Inches(0.5),
                 f"0{i+1}", 28, color, True)

    # 标题
    add_text_box(slide, x + Inches(0.3), y + Inches(1), Inches(2.2), Inches(0.4),
                 title, 18, GRAY_900, True)

    # 描述
    add_text_box(slide, x + Inches(0.3), y + Inches(1.5), Inches(2.2), Inches(2),
                 desc, 12, GRAY_500)

# 底部结论
add_shape(slide, Inches(0.8), Inches(6.2), Inches(11.7), Inches(0.8), BLUE_LIGHT)
add_text_box(slide, Inches(1.2), Inches(6.3), Inches(11), Inches(0.6),
             "→ 解决方案：建设物业访客预约系统，实现访客线上预约、被访人在线确认、凭证化通行与门岗高效核验",
             14, BLUE_DARK, True)


# ==================== 第3页：目标用户与核心场景 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "目标用户与核心场景", 32, GRAY_900, True)
add_text_box(slide, Inches(0.8), Inches(1.1), Inches(8), Inches(0.4),
             "三类角色，一条闭环", 16, GRAY_500)

# 三个角色卡片
roles = [
    ("访客", "计划进入园区的外来人员", [
        "在线填写来访信息发起预约",
        "查看预约状态与通行凭证",
        "取消不需要的预约",
    ], BLUE_PRIMARY),
    ("被访人", "园区内接待访客的业主或员工", [
        "查看收到的来访请求",
        "同意或拒绝来访请求",
        "拒绝时说明原因",
    ], GREEN),
    ("门岗", "负责出入口安防核验的保安", [
        "三种方式核验访客身份",
        "登记到访与离场",
        "车辆进出登记",
    ], ORANGE),
]

for i, (name, desc, items, color) in enumerate(roles):
    x = Inches(0.8 + i * 4.1)
    y = Inches(1.8)

    # 角色卡片
    card = add_shape(slide, x, y, Inches(3.8), Inches(4.5), WHITE, GRAY_200)

    # 角色名
    circle = add_shape(slide, x + Inches(0.3), y + Inches(0.3), Inches(0.6), Inches(0.6), color)
    add_text_box(slide, x + Inches(0.3), y + Inches(0.3), Inches(0.6), Inches(0.6),
                 name[0], 18, WHITE, True, PP_ALIGN.CENTER)

    add_text_box(slide, x + Inches(1.1), y + Inches(0.35), Inches(2.4), Inches(0.3),
                 name, 20, GRAY_900, True)
    add_text_box(slide, x + Inches(1.1), y + Inches(0.7), Inches(2.4), Inches(0.3),
                 desc, 11, GRAY_500)

    # 分隔线
    add_shape(slide, x + Inches(0.3), y + Inches(1.2), Inches(3.2), Inches(0.02), GRAY_200)

    # 功能列表
    for j, item in enumerate(items):
        add_text_box(slide, x + Inches(0.3), y + Inches(1.5 + j * 0.5), Inches(3.2), Inches(0.4),
                     f"✓ {item}", 13, GRAY_700)

# 核心流程
add_shape(slide, Inches(0.8), Inches(6.5), Inches(11.7), Inches(0.7), BLUE_LIGHT)
add_text_box(slide, Inches(1.2), Inches(6.55), Inches(11), Inches(0.5),
             "核心流程：访客在线预约 → 被访人确认 → 系统生成凭证 → 门岗扫码核验放行",
             14, BLUE_DARK, True, PP_ALIGN.CENTER)


# ==================== 第4页：需求梳理 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "需求梳理过程", 32, GRAY_900, True)

# 左侧：AI做了什么
add_shape(slide, Inches(0.8), Inches(1.5), Inches(5.8), Inches(5.5), BLUE_LIGHT)
add_text_box(slide, Inches(1.2), Inches(1.7), Inches(5), Inches(0.4),
             "🤖 AI完成的工作", 20, BLUE_DARK, True)

ai_items = [
    "输入一句话需求 → 生成完整SRS需求规格说明书",
    "自动识别业务角色（访客/被访人/门岗）",
    "设计6种预约状态的状态机",
    "生成功能清单（10个需求点）",
    "生成页面清单（15个页面）",
    "识别边界情况（过期、重复登记、空状态等）",
    "输出数据结构与状态流转方案",
]
add_bullet_list(slide, Inches(1.2), Inches(2.3), Inches(5), Inches(4), ai_items, 13, GRAY_700)

# 右侧：人工改了什么
add_shape(slide, Inches(7), Inches(1.5), Inches(5.8), Inches(5.5), WHITE, GRAY_200)
add_text_box(slide, Inches(7.4), Inches(1.7), Inches(5), Inches(0.4),
             "👤 人工修正与补充", 20, GRAY_900, True)

human_items = [
    "补充门岗核验的4个P0问题",
    "  → 查询后续流程、无结果文案",
    "  → 当日记录状态过滤、离场过期边界",
    "修正过期判断逻辑",
    "  → 已到访不应被过期拦截",
    "补充人车离场关联约束",
    "  → 车辆未离场时阻止人员离场",
    "细化UI细节（字号、间距、颜色）",
]
add_bullet_list(slide, Inches(7.4), Inches(2.3), Inches(5), Inches(4), human_items, 13, GRAY_700)


# ==================== 第5页：页面结构 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "页面结构", 32, GRAY_900, True)
add_text_box(slide, Inches(0.8), Inches(1.1), Inches(8), Inches(0.4),
             "单应用 + 角色切换，11个功能模块", 16, GRAY_500)

# 访客/被访人端
add_shape(slide, Inches(0.8), Inches(1.8), Inches(5.8), Inches(5), WHITE, BLUE_PRIMARY)
add_text_box(slide, Inches(1.2), Inches(2), Inches(5), Inches(0.4),
             "访客 / 被访人端", 20, BLUE_PRIMARY, True)

client_pages = [
    ("F03", "发起预约", "填写访客信息、被访人、来访时间"),
    ("F04", "我的预约", "按状态筛选查看预约记录"),
    ("F05", "预约详情与凭证", "查看凭证、二维码、数字码"),
    ("F06", "待确认列表", "被访人查看待处理请求"),
    ("F07", "确认/拒绝", "同意或拒绝来访请求"),
]

for i, (fid, name, desc) in enumerate(client_pages):
    y = Inches(2.6 + i * 0.8)
    add_shape(slide, Inches(1.2), y, Inches(0.8), Inches(0.5), BLUE_LIGHT)
    add_text_box(slide, Inches(1.2), y + Inches(0.05), Inches(0.8), Inches(0.4),
                 fid, 12, BLUE_PRIMARY, True, PP_ALIGN.CENTER)
    add_text_box(slide, Inches(2.2), y + Inches(0.05), Inches(1.5), Inches(0.4),
                 name, 14, GRAY_900, True)
    add_text_box(slide, Inches(3.8), y + Inches(0.08), Inches(2.5), Inches(0.4),
                 desc, 11, GRAY_500)

# 门岗核验端
add_shape(slide, Inches(7), Inches(1.8), Inches(5.8), Inches(5), WHITE, ORANGE)
add_text_box(slide, Inches(7.4), Inches(2), Inches(5), Inches(0.4),
             "门岗核验端", 20, ORANGE, True)

guard_pages = [
    ("F08", "核验入口", "扫码/凭证码/姓名手机号查询"),
    ("F09", "核验结果与放行", "展示信息、到访/离场登记"),
    ("F10", "车辆进出登记", "车牌核对、停车位分配"),
    ("F11", "当日进出记录", "访客记录 + 车辆记录"),
]

for i, (fid, name, desc) in enumerate(guard_pages):
    y = Inches(2.6 + i * 0.8)
    add_shape(slide, Inches(7.4), y, Inches(0.8), Inches(0.5), RGBColor(0xFE, 0xF3, 0xC7))
    add_text_box(slide, Inches(7.4), y + Inches(0.05), Inches(0.8), Inches(0.4),
                 fid, 12, ORANGE, True, PP_ALIGN.CENTER)
    add_text_box(slide, Inches(8.4), y + Inches(0.05), Inches(1.5), Inches(0.4),
                 name, 14, GRAY_900, True)
    add_text_box(slide, Inches(10), y + Inches(0.08), Inches(2.5), Inches(0.4),
                 desc, 11, GRAY_500)


# ==================== 第6页：核心流程 - 状态机 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "核心流程：状态机", 32, GRAY_900, True)
add_text_box(slide, Inches(0.8), Inches(1.1), Inches(8), Inches(0.4),
             "一条预约的完整生命周期", 16, GRAY_500)

# 状态节点
states = [
    ("待确认", Inches(1), Inches(3), ORANGE),
    ("已通过", Inches(4), Inches(3), BLUE_PRIMARY),
    ("已到访", Inches(7), Inches(3), GREEN),
    ("已离场", Inches(10), Inches(3), GRAY_500),
    ("已拒绝", Inches(4), Inches(5.5), RED),
    ("已取消", Inches(7), Inches(5.5), GRAY_200),
]

for name, x, y, color in states:
    shape = add_shape(slide, x, y, Inches(2), Inches(1), color)
    add_text_box(slide, x, y + Inches(0.25), Inches(2), Inches(0.5),
                 name, 18, WHITE, True, PP_ALIGN.CENTER)

# 箭头说明
add_text_box(slide, Inches(2.8), Inches(2.5), Inches(1.5), Inches(0.3),
             "被访人确认", 10, GRAY_500, False, PP_ALIGN.CENTER)
add_text_box(slide, Inches(5.8), Inches(2.5), Inches(1.5), Inches(0.3),
             "门岗到访登记", 10, GRAY_500, False, PP_ALIGN.CENTER)
add_text_box(slide, Inches(8.8), Inches(2.5), Inches(1.5), Inches(0.3),
             "门岗离场登记", 10, GRAY_500, False, PP_ALIGN.CENTER)
add_text_box(slide, Inches(3.5), Inches(4.3), Inches(2), Inches(0.3),
             "被访人拒绝", 10, RED, False, PP_ALIGN.CENTER)
add_text_box(slide, Inches(6.5), Inches(4.3), Inches(2), Inches(0.3),
             "访客取消", 10, GRAY_500, False, PP_ALIGN.CENTER)

# 设计亮点
add_shape(slide, Inches(0.8), Inches(6.2), Inches(11.7), Inches(1), BLUE_LIGHT)
add_multi_text(slide, Inches(1.2), Inches(6.3), Inches(11), Inches(0.8), [
    ("设计亮点", 14, BLUE_DARK, True, PP_ALIGN.LEFT),
    ("三种核验方式（扫码/凭证码/姓名手机号）  |  人车分离登记，独立又关联  |  状态跨角色实时联动", 12, GRAY_700, False, PP_ALIGN.LEFT),
])


# ==================== 第7页：AI使用过程 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "AI使用过程", 32, GRAY_900, True)
add_text_box(slide, Inches(0.8), Inches(1.1), Inches(8), Inches(0.4),
             "工具链：Claude Code + SDAD技能系统", 16, GRAY_500)

# 表格数据
table_data = [
    ("阶段", "AI完成", "人工介入", "耗时"),
    ("需求分析", "生成SRS文档、功能清单、状态机", "补充边界场景", "30分钟"),
    ("设计方案", "数据结构、页面清单、交互方案", "调整业务规则", "20分钟"),
    ("前端实现", "11个功能模块完整代码", "UI微调、交互修正", "2小时"),
    ("代码审查", "自动调用code-reviewer", "确认修复建议", "15分钟"),
]

# 创建表格
table = slide.shapes.add_table(
    len(table_data), 4,
    Inches(0.8), Inches(1.8),
    Inches(11.7), Inches(3)
).table

# 设置表格样式
for i, row_data in enumerate(table_data):
    for j, cell_text in enumerate(row_data):
        cell = table.cell(i, j)
        cell.text = cell_text

        # 设置段落格式
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(13)
            if i == 0:  # 表头
                paragraph.font.bold = True
                paragraph.font.color.rgb = WHITE
            else:
                paragraph.font.color.rgb = GRAY_700
            paragraph.alignment = PP_ALIGN.CENTER

        # 设置单元格背景
        if i == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE_PRIMARY
        elif i % 2 == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE_LIGHT

# 效率对比
add_shape(slide, Inches(0.8), Inches(5.2), Inches(5.5), Inches(1.8), WHITE, GREEN)
add_multi_text(slide, Inches(1.2), Inches(5.4), Inches(5), Inches(1.5), [
    ("效率对比", 16, GREEN, True, PP_ALIGN.LEFT),
    ("", 6, GRAY_500, False, PP_ALIGN.LEFT),
    ("传统开发预估：2-3周", 14, GRAY_500, False, PP_ALIGN.LEFT),
    ("AI辅助完成：1天", 18, GREEN, True, PP_ALIGN.LEFT),
    ("效率提升约 10-15 倍", 14, GRAY_700, False, PP_ALIGN.LEFT),
])

add_shape(slide, Inches(6.8), Inches(5.2), Inches(5.7), Inches(1.8), WHITE, BLUE_PRIMARY)
add_multi_text(slide, Inches(7.2), Inches(5.4), Inches(5), Inches(1.5), [
    ("代码产出", 16, BLUE_PRIMARY, True, PP_ALIGN.LEFT),
    ("", 6, GRAY_500, False, PP_ALIGN.LEFT),
    ("Vue组件：15个", 14, GRAY_700, False, PP_ALIGN.LEFT),
    ("Pinia Store：2个", 14, GRAY_700, False, PP_ALIGN.LEFT),
    ("TypeScript类型：完整定义", 14, GRAY_700, False, PP_ALIGN.LEFT),
    ("总代码量：约2000行", 14, GRAY_700, False, PP_ALIGN.LEFT),
])


# ==================== 第8页：人工修改与心得 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "人工修改与心得", 32, GRAY_900, True)

# 左侧：AI做得好的
add_shape(slide, Inches(0.8), Inches(1.5), Inches(5.8), Inches(2.5), RGBColor(0xEC, 0xFD, 0xF5))
add_text_box(slide, Inches(1.2), Inches(1.7), Inches(5), Inches(0.4),
             "✅ AI做得好的", 18, GREEN, True)

good_items = [
    "一次性生成完整的业务闭环代码",
    "状态机设计准确，覆盖所有状态转换",
    "组件化程度高，代码可维护性好",
    "表单校验、边界处理逻辑完整",
]
add_bullet_list(slide, Inches(1.2), Inches(2.2), Inches(5), Inches(1.5), good_items, 13, GRAY_700)

# 右侧：需要人工修正的
add_shape(slide, Inches(7), Inches(1.5), Inches(5.8), Inches(2.5), RGBColor(0xFE, 0xF2, 0xF2))
add_text_box(slide, Inches(7.4), Inches(1.7), Inches(5), Inches(0.4),
             "🔧 需要人工修正的", 18, RED, True)

fix_items = [
    "门岗核验的过期判断逻辑",
    "车辆离场与人员离场的关联约束",
    "部分UI细节（字号、间距、颜色）",
    "业务术语的准确性",
]
add_bullet_list(slide, Inches(7.4), Inches(2.2), Inches(5), Inches(1.5), fix_items, 13, GRAY_700)

# 核心体会
add_shape(slide, Inches(0.8), Inches(4.3), Inches(11.7), Inches(2.8), BLUE_LIGHT)
add_multi_text(slide, Inches(1.5), Inches(4.5), Inches(10.5), Inches(2.5), [
    ("核心体会", 20, BLUE_DARK, True, PP_ALIGN.LEFT),
    ("", 8, GRAY_500, False, PP_ALIGN.LEFT),
    ("AI是 \"80分的执行者\"，人是 \"20分的决策者\"", 24, BLUE_DARK, True, PP_ALIGN.CENTER),
    ("", 8, GRAY_500, False, PP_ALIGN.LEFT),
    ("需求越清晰，AI产出越准确。", 16, GRAY_700, False, PP_ALIGN.CENTER),
    ("给AI一句话需求 → 生成80分成品；人工补15分业务细节 → 拿到95分", 14, GRAY_500, False, PP_ALIGN.CENTER),
    ("AI的价值不是替代人，而是把人从重复劳动中解放出来，让人专注于决策和创新", 14, GRAY_500, False, PP_ALIGN.CENTER),
])


# ==================== 第9页：待改进与规划 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(5), Inches(0.6),
             "待改进与后续规划", 32, GRAY_900, True)

# 当前不足
add_shape(slide, Inches(0.8), Inches(1.5), Inches(5.8), Inches(4.5), WHITE, RED)
add_text_box(slide, Inches(1.2), Inches(1.7), Inches(5), Inches(0.4),
             "⚠️ 当前不足", 18, RED, True)

issues = [
    ("纯前端Mock", "没有真实后端服务，数据不持久化"),
    ("无真实扫码", "扫码功能为模拟实现"),
    ("缺少管理后台", "无PC端统计报表、审批流程"),
    ("无消息推送", "缺少微信/短信通知能力"),
]

for i, (title, desc) in enumerate(issues):
    y = Inches(2.3 + i * 0.8)
    add_text_box(slide, Inches(1.2), y, Inches(2), Inches(0.3),
                 f"• {title}", 14, GRAY_900, True)
    add_text_box(slide, Inches(1.5), y + Inches(0.3), Inches(4.5), Inches(0.3),
                 desc, 12, GRAY_500)

# 后续规划
add_shape(slide, Inches(7), Inches(1.5), Inches(5.8), Inches(4.5), WHITE, GREEN)
add_text_box(slide, Inches(7.4), Inches(1.7), Inches(5), Inches(0.4),
             "🎯 后续规划", 18, GREEN, True)

plans = [
    ("接入后端服务", "实现数据持久化、用户认证"),
    ("集成扫码SDK", "支持真实二维码扫描"),
    ("开发管理后台", "PC端统计报表、审批流程"),
    ("消息通知", "接入微信/短信推送"),
    ("数据分析", "访客流量统计、高峰时段分析"),
]

for i, (title, desc) in enumerate(plans):
    y = Inches(2.3 + i * 0.7)
    add_text_box(slide, Inches(7.4), y, Inches(2.5), Inches(0.3),
                 f"✓ {title}", 14, GRAY_900, True)
    add_text_box(slide, Inches(7.7), y + Inches(0.3), Inches(4.5), Inches(0.3),
                 desc, 12, GRAY_500)


# ==================== 第10页：致谢 ====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)

# 蓝色装饰条
add_shape(slide, Inches(0), Inches(3.2), Inches(13.333), Inches(1.2), BLUE_PRIMARY)

add_multi_text(slide, Inches(0), Inches(2.5), Inches(13.333), Inches(2.5), [
    ("谢谢！", 48, WHITE, True, PP_ALIGN.CENTER),
])

add_multi_text(slide, Inches(0), Inches(5), Inches(13.333), Inches(1.5), [
    ("物业访客预约系统 — AI驱动的产品设计与实现", 18, GRAY_500, False, PP_ALIGN.CENTER),
    ("", 8, GRAY_500, False, PP_ALIGN.CENTER),
    ("AI让 \"从0到1\" 的成本趋近于零，但 \"从1到100\" 依然需要人的判断", 14, GRAY_500, False, PP_ALIGN.CENTER),
])


# ==================== 保存文件 ====================
output_path = r"D:\code-final\docs\物业访客预约系统-项目汇报-优化版.pptx"
prs.save(output_path)
print(f"PPT已生成: {output_path}")
