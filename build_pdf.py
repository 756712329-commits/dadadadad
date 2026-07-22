# -*- coding: utf-8 -*-
"""
生成《TRAE + TradingView 接入完整指南》PDF
基于 B 站视频原理(CDP + Electron + MCP),适配 Windows + TRAE IDE
"""
from fpdf import FPDF
from fpdf.enums import XPos, YPos

FONT_PATH = "/workspace/fonts/NotoSansSC.otf"
OUTPUT_PATH = "/workspace/TRAE_TradingView_接入指南.pdf"

# 主色
COLOR_PRIMARY = (26, 115, 232)      # 蓝
COLOR_DARK = (32, 33, 36)           # 深灰文字
COLOR_MUTED = (95, 99, 104)         # 次要灰
COLOR_CODE_BG = (243, 244, 246)     # 代码块灰
COLOR_CODE_FG = (50, 50, 50)
COLOR_TIP_BG = (232, 240, 254)      # 提示蓝
COLOR_WARN_BG = (254, 232, 200)     # 警告橙
COLOR_DANGER_BG = (252, 232, 232)   # 危险红
COLOR_TABLE_HEAD = (26, 115, 232)
COLOR_TABLE_ALT = (240, 245, 255)


class GuidePDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(18, 18, 18)
        self.add_font("Noto", "", FONT_PATH)
        self.add_font("Noto", "B", FONT_PATH)  # OTF 内部已含 Bold,简单复用
        self.alias_nb_pages()

    # ---------- 元素 ----------
    def h1(self, text):
        self.set_text_color(*COLOR_PRIMARY)
        self.set_font("Noto", "B", 20)
        self.multi_cell(0, 10, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        # 下划线
        self.set_draw_color(*COLOR_PRIMARY)
        self.set_line_width(0.4)
        y = self.get_y()
        self.line(18, y, 192, y)
        self.ln(4)

    def h2(self, text):
        self.set_text_color(*COLOR_DARK)
        self.set_font("Noto", "B", 15)
        self.ln(2)
        self.multi_cell(0, 8, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def h3(self, text):
        self.set_text_color(*COLOR_PRIMARY)
        self.set_font("Noto", "B", 12.5)
        self.ln(1)
        self.multi_cell(0, 7, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def para(self, text):
        self.set_text_color(*COLOR_DARK)
        self.set_font("Noto", "", 10.5)
        self.multi_cell(0, 6, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

    def bullets(self, items):
        self.set_text_color(*COLOR_DARK)
        self.set_font("Noto", "", 10.5)
        for it in items:
            x = self.get_x()
            y = self.get_y()
            self.set_text_color(*COLOR_PRIMARY)
            self.cell(6, 6, "•")
            self.set_text_color(*COLOR_DARK)
            self.multi_cell(168, 6, it, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

    def numbered(self, items):
        self.set_text_color(*COLOR_DARK)
        self.set_font("Noto", "", 10.5)
        for i, it in enumerate(items, 1):
            self.set_text_color(*COLOR_PRIMARY)
            self.cell(7, 6, f"{i}.")
            self.set_text_color(*COLOR_DARK)
            self.multi_cell(167, 6, it, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.5)

    def code(self, code_text):
        self.ln(1)
        self.set_fill_color(*COLOR_CODE_BG)
        self.set_text_color(*COLOR_CODE_FG)
        self.set_font("Noto", "", 9.5)
        # 左边框线
        x0 = self.get_x()
        y0 = self.get_y()
        lines = code_text.split("\n")
        height = 5.2 * len(lines) + 3
        # 限制高度,避免超出页面
        page_h = self.h - self.b_margin
        if y0 + height > page_h:
            self.add_page()
            y0 = self.get_y()
        self.rect(18, y0, 174, height, style="F")
        self.set_draw_color(200, 200, 200)
        self.set_line_width(0.2)
        self.rect(18, y0, 174, height)
        self.set_xy(20, y0 + 1.5)
        for line in lines:
            self.set_x(20)
            self.multi_cell(170, 5.2, line if line else " ",
                            new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_y(y0 + height + 2)

    def callout(self, text, kind="tip"):
        bg = {"tip": COLOR_TIP_BG, "warn": COLOR_WARN_BG,
              "danger": COLOR_DANGER_BG}[kind]
        label = {"tip": "提示", "warn": "注意", "danger": "警告"}[kind]
        self.ln(1)
        y0 = self.get_y()
        page_h = self.h - self.b_margin
        if y0 + 14 > page_h:
            self.add_page()
            y0 = self.get_y()
        self.set_fill_color(*bg)
        self.rect(18, y0, 174, 12, style="F")
        self.set_xy(20, y0 + 1.5)
        self.set_text_color(*COLOR_PRIMARY)
        self.set_font("Noto", "B", 10.5)
        self.cell(20, 5, f"【{label}】")
        self.set_text_color(*COLOR_DARK)
        self.set_font("Noto", "", 10.5)
        self.multi_cell(150, 5, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_y(y0 + 14)

    def table(self, headers, rows, col_widths=None):
        self.ln(1)
        n = len(headers)
        if col_widths is None:
            total = 174
            col_widths = [total / n] * n
        # 表头
        self.set_font("Noto", "B", 10)
        self.set_fill_color(*COLOR_TABLE_HEAD)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True, align="C")
        self.ln()
        # 行
        self.set_font("Noto", "", 9.5)
        self.set_text_color(*COLOR_DARK)
        for ri, row in enumerate(rows):
            if ri % 2 == 1:
                self.set_fill_color(*COLOR_TABLE_ALT)
            else:
                self.set_fill_color(255, 255, 255)
            # 计算行高(考虑换行)
            cell_texts = [str(c) for c in row]
            max_lines = 1
            for i, t in enumerate(cell_texts):
                # 粗略估算行数
                chars_per_line = max(1, int(col_widths[i] / 1.8))
                lines = max(1, -(-len(t) // chars_per_line))
                max_lines = max(max_lines, lines)
            row_h = 6 * max_lines
            # 检查是否换页
            if self.get_y() + row_h > self.h - self.b_margin:
                self.add_page()
            x_start = self.get_x()
            for i, t in enumerate(cell_texts):
                self.set_xy(x_start + sum(col_widths[:i]), self.get_y())
                self.multi_cell(col_widths[i], 6, t, border=1, fill=True,
                                align="L", new_x=XPos.RIGHT, new_y=YPos.TOP)
            self.set_y(self.get_y() + row_h)
        self.ln(2)

    def hr(self):
        self.ln(2)
        self.set_draw_color(220, 220, 220)
        self.set_line_width(0.2)
        y = self.get_y()
        self.line(18, y, 192, y)
        self.ln(3)

    def footer(self):
        self.set_y(-12)
        self.set_text_color(*COLOR_MUTED)
        self.set_font("Noto", "", 8)
        self.cell(0, 5, f"第 {self.page_no()}/{{nb}} 页",
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def build():
    pdf = GuidePDF()

    # ============ 封面 ============
    pdf.add_page()
    pdf.ln(40)
    pdf.set_text_color(*COLOR_PRIMARY)
    pdf.set_font("Noto", "B", 32)
    pdf.multi_cell(0, 14, "TRAE × TradingView", align="C",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)
    pdf.set_text_color(*COLOR_DARK)
    pdf.set_font("Noto", "B", 22)
    pdf.multi_cell(0, 11, "接入完整操作指南", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(10)
    pdf.set_text_color(*COLOR_MUTED)
    pdf.set_font("Noto", "", 12)
    pdf.multi_cell(0, 7,
                   "让 AI 自己看盘、写 Pine 策略、出研报、远程复盘",
                   align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)
    pdf.multi_cell(0, 7, "基于 Chrome DevTools Protocol + MCP 桥接方案",
                   align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(60)
    # 信息卡
    pdf.set_draw_color(*COLOR_PRIMARY)
    pdf.set_line_width(0.4)
    pdf.rect(60, pdf.get_y(), 90, 38)
    pdf.set_xy(60, pdf.get_y() + 4)
    info = [
        ("目标平台", "Windows 10 / 11"),
        ("目标用户", "量化交易者 / 策略开发者"),
        ("核心工具", "TRAE IDE + TradingView Desktop"),
        ("文档版本", "v1.0 (2026-07)"),
    ]
    for k, v in info:
        pdf.set_x(64)
        pdf.set_text_color(*COLOR_MUTED)
        pdf.set_font("Noto", "", 10)
        pdf.cell(28, 7, k)
        pdf.set_text_color(*COLOR_DARK)
        pdf.set_font("Noto", "B", 10)
        pdf.cell(60, 7, v)
        pdf.ln(7)

    # ============ 目录 ============
    pdf.add_page()
    pdf.h1("目录")
    toc = [
        ("第一部分  原理与架构", 3),
        ("第二部分  前置准备清单", 4),
        ("第三部分  安装 TRAE IDE", 5),
        ("第四部分  安装 TradingView Desktop", 6),
        ("第五部分  安装 Node.js 运行环境", 7),
        ("第六部分  用调试端口启动 TradingView(关键)", 8),
        ("第七部分  安装 tradingview-mcp 桥接服务", 10),
        ("第八部分  在 TRAE 中配置 MCP", 11),
        ("第九部分  配置沙箱白名单", 12),
        ("第十部分  验证连接", 13),
        ("第十一部分  实战使用示例", 14),
        ("第十二部分  常见问题排查", 16),
        ("第十三部分  进阶玩法", 17),
        ("附录       命令速查 / 文件路径 / 参考链接", 18),
    ]
    pdf.set_font("Noto", "", 11)
    for title, page in toc:
        pdf.set_text_color(*COLOR_DARK)
        pdf.cell(140, 8, title)
        # 虚线
        pdf.set_text_color(*COLOR_MUTED)
        pdf.set_font("Noto", "", 9)
        dots = "." * max(2, int((40 - len(title)) / 2))
        pdf.cell(20, 8, dots, align="R")
        pdf.set_text_color(*COLOR_PRIMARY)
        pdf.set_font("Noto", "B", 11)
        pdf.cell(14, 8, str(page), align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # ============ 第一部分 ============
    pdf.add_page()
    pdf.h1("第一部分  原理与架构")

    pdf.h2("1.1 这套方案能做什么")
    pdf.para("把 TRAE IDE 中的 AI 智能体接入 TradingView Desktop 后,你可以用自然语言完成原本需要大量手工操作的事情:")
    pdf.bullets([
        "实时读取图表上的每一根 K 线、每一个指标数值(精确到代码层,不是猜像素)",
        "用自然语言切换标的、周期、添加指标、画趋势线、画水平线",
        "让 AI 直接写、编译、调试 Pine Script 策略代码并注入到图表",
        "扫描股票筛选器,自动过滤符合条件的标的",
        "每日盘后自动生成复盘报告(支撑/阻力位、关键形态、明日关注点)",
        "对图表截图并让 AI 做形态分析",
    ])

    pdf.h2("1.2 技术原理")
    pdf.para("这套方案不是黑入 TradingView,也不依赖 TradingView 官方开放 API(目前并不存在),而是利用了一个公开的工程事实:")
    pdf.bullets([
        "TradingView Desktop 是基于 Electron 构建的桌面应用,Electron 内核是 Chromium",
        "Chromium 内置了 Chrome DevTools Protocol (CDP) 调试接口",
        "启动时加 --remote-debugging-port=9222 参数,即暴露本地调试端口",
        "社区开源项目 tradingview-mcp(GitHub: tradesdontlie/tradingview-mcp)通过 CDP 读取 TradingView 的 DOM,",
        "MCP Server 把这些能力封装成 78 个标准工具供 AI 调用",
        "AI(TRAE/Claude)通过 MCP 协议调用这些工具,实现\"看得见图表、能下指令\"",
    ])
    pdf.callout("这跟自动化操控 Chrome 浏览器是同一个原理。CDP 是 Chromium 内置的标准调试接口,不是漏洞。", "tip")

    pdf.h2("1.3 整体架构")
    pdf.code("""┌─────────────────┐
│  TradingView    │   Electron 应用
│  Desktop        │   启动时加 --remote-debugging-port=9222
└────────┬────────┘
         │ CDP 协议 (localhost:9222)
         ▼
┌─────────────────┐
│  tradingview-mcp│   本地 MCP Server (Node.js)
│  (Bridge)       │   78 个工具:读图/写 Pine/画线/告警
└────────┬────────┘
         │ MCP 协议 (stdio)
         ▼
┌─────────────────┐
│   TRAE IDE      │   AI 智能体通过 .mcp.json 接入
│   (Agent)       │
└─────────────────┘""")

    pdf.h2("1.4 适合人群")
    pdf.bullets([
        "已有 Pine Script 策略基础,希望让 AI 加速开发/调优的交易者",
        "需要批量扫描多市场、多形态的复盘党",
        "想用 AI 自动出每日盘后研报、节省复盘时间的人",
    ])

    pdf.h2("1.5 重要限制")
    pdf.callout("tradingview-mcp 是 AI 分析师,不是交易机器人。它无法下单、无法连接券商、无法做实盘交易。所有买卖决策仍由你完成。", "danger")

    # ============ 第二部分 ============
    pdf.add_page()
    pdf.h1("第二部分  前置准备清单")

    pdf.h2("2.1 硬件与系统")
    pdf.table(
        ["项目", "最低要求", "推荐配置"],
        [
            ["操作系统", "Windows 10 64 位", "Windows 11"],
            ["内存", "8 GB", "16 GB 以上"],
            ["磁盘空间", "5 GB 空闲", "10 GB(含缓存)"],
            ["网络", "能访问 GitHub 与 TradingView", "稳定代理(可选)"],
        ],
        col_widths=[35, 65, 74]
    )

    pdf.h2("2.2 账号准备")
    pdf.bullets([
        "TRAE 账号(用于登录 TRAE IDE,可免费注册)",
        "TradingView 账号(必须使用付费版才能使用 Pine Script 回测/Bar Replay,最低 Essential 即可)",
        "GitHub 账号(可选,用于克隆仓库;不注册也可直接下载 ZIP)",
    ])

    pdf.h2("2.3 软件清单")
    pdf.table(
        ["软件", "版本", "用途", "获取方式"],
        [
            ["TRAE IDE", "最新稳定版", "AI 智能体宿主", "trae.cn/ide/download"],
            ["TradingView Desktop", "最新版", "图表终端(Electron)", "tradingview.com/desktop"],
            ["Node.js", "LTS v20+ (含 npm)", "运行 MCP Server", "nodejs.org"],
            ["Git", "任意版本", "克隆仓库(可选)", "git-scm.com"],
        ],
        col_widths=[30, 30, 60, 54]
    )

    pdf.h2("2.4 建议文件夹规划")
    pdf.para("为避免后续路径混乱,建议提前建好工作目录:")
    pdf.code(r"""C:\TradingAI\
├── tradingview-mcp\      # MCP 桥接项目
├── pine-scripts\         # 你的 Pine 策略库
├── reports\              # AI 生成的研报
└── logs\                 # 运行日志""")

    # ============ 第三部分 ============
    pdf.add_page()
    pdf.h1("第三部分  安装 TRAE IDE")

    pdf.h2("3.1 下载安装")
    pdf.numbered([
        "访问 https://www.trae.cn/ide/download",
        "下载 Windows 版安装包(.exe)",
        "双击运行,按提示完成安装(默认路径即可)",
        "首次启动会要求登录 TRAE 账号,按引导完成",
    ])

    pdf.h2("3.2 验证安装")
    pdf.para("安装完成后,打开 TRAE IDE,你应该能看到:")
    pdf.bullets([
        "顶部菜单栏(文件 / 编辑 / 视图 等)",
        "左侧活动栏(资源管理器 / 搜索 / 智能体 等)",
        "右侧对话面板(默认 AI 助手)",
        "右上角设置(齿轮图标)",
    ])
    pdf.callout("如果右侧没有对话面板,按 Ctrl+Shift+P 输入 \"SOLO\" 或 \"Chat\" 找到打开命令。", "tip")

    pdf.h2("3.3 关键概念区分")
    pdf.table(
        ["术语", "说明"],
        [
            ["IDE 模式", "传统编辑器布局,左侧文件树 + 中间代码 + 右侧 AI 对话"],
            ["SOLO 模式", "TRAE 独立 AI 工作台,沉浸式对话 + 工具调用"],
            ["智能体(Agent)", "TRAE 中执行任务的 AI,能读写文件、跑命令、调 MCP"],
            ["MCP", "Model Context Protocol,AI 调用外部工具的标准协议"],
        ],
        col_widths=[40, 134]
    )

    # ============ 第四部分 ============
    pdf.add_page()
    pdf.h1("第四部分  安装 TradingView Desktop")

    pdf.h2("4.1 为什么必须是 Desktop 版")
    pdf.callout("浏览器版 TradingView 无法使用!tradingview-mcp 通过 CDP 连接桌面端,Web 版没有可访问的调试端口。", "warn")

    pdf.h2("4.2 安装步骤")
    pdf.numbered([
        "访问 https://www.tradingview.com/desktop/ 下载 Windows 版安装包",
        "运行安装程序,按提示完成安装",
        "首次启动后使用 TradingView 账号登录",
        "在主界面新建一个图表标签页,任意添加一个标的(如 AAPL / 000001)",
        "保持这个图表标签页打开,后续 AI 会读取当前打开的图表",
    ])

    pdf.h2("4.3 付费版说明")
    pdf.para("TradingView 不同付费档位对 AI 工作流的影响:")
    pdf.table(
        ["档位", "能否用 MCP", "限制说明"],
        [
            ["免费版", "能", "Pine Script 编译次数受限,无 Bar Replay"],
            ["Essential", "能", "最低可用档,基础回测"],
            ["Pro+", "推荐", "支持 Bar Replay、多图表,适合复盘"],
            ["Premium", "最佳", "全部功能,适合重度策略开发"],
        ],
        col_widths=[30, 30, 114]
    )

    pdf.h2("4.4 完全退出 TradingView")
    pdf.callout("进行第六部分(调试端口启动)之前,请确保 TradingView 完全退出,包括系统托盘图标。右键托盘 → Quit,或在任务管理器结束所有 TradingView 进程。", "danger")

    # ============ 第五部分 ============
    pdf.add_page()
    pdf.h1("第五部分  安装 Node.js 运行环境")

    pdf.h2("5.1 下载")
    pdf.para("访问 https://nodejs.org/ 下载 LTS 版本(本指南编写时为 v20 LTS),不要使用 Current 版本。")

    pdf.h2("5.2 安装")
    pdf.numbered([
        "运行安装程序,一路 Next",
        "在 \"Tools for Native Modules\" 步骤可保持默认(不勾选)",
        "完成安装后,会自动配置 PATH 环境变量",
    ])

    pdf.h2("5.3 验证安装")
    pdf.para("打开 PowerShell(开始菜单搜索 PowerShell),执行:")
    pdf.code("node --version\nnpm --version")
    pdf.para("应看到类似输出:")
    pdf.code("v20.17.0\n10.8.2")
    pdf.callout("如果提示\"不是内部或外部命令\",请重启电脑让 PATH 生效,或重新安装并勾选 \"Add to PATH\"。", "warn")

    pdf.h2("5.4 (可选) 安装 Git")
    pdf.para("如果希望用 git clone 拉取仓库,访问 https://git-scm.com/ 下载 Windows 版 Git。也可以不装,直接在 GitHub 页面点 \"Download ZIP\"。")

    # ============ 第六部分 ============
    pdf.add_page()
    pdf.h1("第六部分  用调试端口启动 TradingView(关键)")
    pdf.callout("这是整个流程最关键的一步。如果不带调试端口启动,后续 MCP 连接会失败。", "danger")

    pdf.h2("6.1 方式一:创建专用快捷方式(推荐)")
    pdf.para("为 TradingView 创建一个带调试参数的快捷方式,以后双击它即可:")
    pdf.numbered([
        "在桌面空白处右键 → 新建 → 快捷方式",
        "在\"位置\"中粘贴下面的完整路径(请按你的实际安装路径调整):",
    ])
    pdf.code(r'"C:\Users\<你的用户名>\AppData\Local\Programs\TradingView\TradingView.exe" --remote-debugging-port=9222')
    pdf.numbered([
        "命名为 \"TradingView (Debug)\" 完成",
        "以后只用这个快捷方式启动 TradingView",
    ])

    pdf.h2("6.2 方式二:命令行启动")
    pdf.para("如果不确定安装路径,可在 PowerShell 用通配符查找:")
    pdf.code(r'Get-ChildItem "$env:LOCALAPPDATA\Programs\TradingView" -Filter "TradingView.exe" -Recurse | Select-Object -First 1 -ExpandProperty FullName')
    pdf.para("拿到路径后,启动:")
    pdf.code(r'& "C:\...\TradingView.exe" --remote-debugging-port=9222')

    pdf.h2("6.3 验证调试端口已开放")
    pdf.para("TradingView 启动后,在浏览器中访问:")
    pdf.code("http://localhost:9222/json/version")
    pdf.para("如果看到类似下面的 JSON 输出,说明端口已成功开放:")
    pdf.code("""{
   "Browser": "TradingView/8.x Chrome/xxx",
   "Protocol-Version": "1.3",
   "User-Agent": "...",
   "V8-Version": "...",
   "WebKit-Version": "...",
   "webSocketDebuggerUrl": "ws://localhost:9222/..."
}""")
    pdf.callout("如果页面打不开或返回空,说明 TradingView 没有用调试参数启动。请回到 6.1/6.2 检查。", "warn")

    pdf.h2("6.4 端口被占用怎么办")
    pdf.para("如果 9222 端口被其他程序占用,可以换一个端口(如 9223):")
    pdf.bullets([
        "启动 TradingView 时用 --remote-debugging-port=9223",
        "在第八部分的 .mcp.json 中也把端口改成 9223",
    ])

    pdf.h2("6.5 每次使用前检查清单")
    pdf.bullets([
        "TradingView Desktop 已用带调试参数的快捷方式启动",
        "http://localhost:9222/json/version 能返回 JSON",
        "至少打开了一个真实图表标签页(不是欢迎页)",
        "TradingView 窗口不要最小化(某些版本下最小化会暂停渲染)",
    ])

    # ============ 第七部分 ============
    pdf.add_page()
    pdf.h1("第七部分  安装 tradingview-mcp 桥接服务")

    pdf.h2("7.1 拉取项目")
    pdf.para("打开 PowerShell,切换到工作目录:")
    pdf.code("cd C:\\TradingAI\\")
    pdf.para("方式 A - 用 git clone(需安装 Git):")
    pdf.code("git clone https://github.com/tradesdontlie/tradingview-mcp.git")
    pdf.para("方式 B - 直接下载 ZIP:")
    pdf.bullets([
        "打开 https://github.com/tradesdontlie/tradingview-mcp",
        "点 Code → Download ZIP",
        "解压到 C:\\TradingAI\\tradingview-mcp",
    ])

    pdf.h2("7.2 安装依赖")
    pdf.code(r"cd C:\TradingAI\tradingview-mcp\nnpm install")
    pdf.callout("首次 npm install 会下载大量依赖,耐心等待。如遇网络问题,可临时换国内镜像:npm config set registry https://registry.npmmirror.com", "tip")

    pdf.h2("7.3 构建项目(若仓库需要)")
    pdf.para("若仓库根目录有 package.json 的 build 脚本,执行:")
    pdf.code("npm run build")
    pdf.para("若提示找不到 build 脚本,跳过此步即可。")

    pdf.h2("7.4 验证可启动")
    pdf.para("直接运行一次,观察是否有报错:")
    pdf.code("node dist/index.js")
    pdf.para("正常情况下会输出类似:")
    pdf.code("[tradingview-mcp] Server started, waiting for CDP at ws://localhost:9222")
    pdf.callout("看到这行就说明 MCP Server 正常。按 Ctrl+C 退出,后续由 TRAE 自动启动。", "tip")

    # ============ 第八部分 ============
    pdf.add_page()
    pdf.h1("第八部分  在 TRAE 中配置 MCP")

    pdf.h2("8.1 找到 .mcp.json 位置")
    pdf.para("TRAE IDE 支持两种作用域的 MCP 配置:")
    pdf.table(
        ["作用域", "路径", "生效范围"],
        [
            ["项目级(推荐)", "项目根目录\\.mcp.json", "仅当前项目"],
            ["用户级", "%USERPROFILE%\\.trae-cn\\settings.json", "所有项目"],
        ],
        col_widths=[35, 90, 49]
    )
    pdf.para("建议用项目级配置,把 .mcp.json 放在 C:\\TradingAI\\ 下。")

    pdf.h2("8.2 编辑 .mcp.json")
    pdf.para("在 C:\\TradingAI\\ 下新建 .mcp.json,填入:")
    pdf.code("""{
  "mcpServers": {
    "tradingview": {
      "command": "node",
      "args": [
        "C:\\\\TradingAI\\\\tradingview-mcp\\\\dist\\\\index.js"
      ],
      "env": {
        "CDP_PORT": "9222",
        "CDP_HOST": "localhost"
      }
    }
  }
}""")
    pdf.callout("JSON 中反斜杠需要双写(\\\\),否则会解析失败。如果你把项目放在其他路径,请同步修改 args 中的路径。", "warn")

    pdf.h2("8.3 重启 TRAE IDE")
    pdf.para("完全退出 TRAE IDE(不只是关窗口,要确保进程退出),重新打开。打开后,在右侧对话面板:"
    )
    pdf.bullets([
        "应能在智能体的工具列表中看到 tradingview 相关工具",
        "或在 TRAE 设置 → MCP 中看到 tradingview 服务状态为 connected",
    ])

    pdf.h2("8.4 验证 MCP 已加载")
    pdf.para("在 TRAE 对话框输入测试指令:")
    pdf.code("列出当前可用的 tradingview 工具")
    pdf.para("AI 应返回一长串工具名,如 get_ticker / set_timeframe / add_indicator / write_pine_script 等。")

    # ============ 第九部分 ============
    pdf.add_page()
    pdf.h1("第九部分  配置沙箱白名单")

    pdf.h2("9.1 为什么需要配沙箱白名单")
    pdf.para("TRAE IDE 默认在沙箱中运行 AI 命令。沙箱会限制网络访问,可能阻止 tradingview-mcp 连接 localhost:9222。把相关命令加白名单后,可绕过沙箱直接执行。")

    pdf.h2("9.2 配置步骤")
    pdf.numbered([
        "TRAE IDE 右上角点击设置(齿轮)图标,进入设置中心",
        "找到 \"自动运行\" 部分",
        "在 \"自动运行命令\" 处,选择 \"沙箱运行(支持白名单)\" 模式",
        "在 \"白名单作用于 IDE / SOLO\" 处,添加以下命令前缀:",
    ])
    pdf.code("""node
npm
git
tradingview-mcp""")
    pdf.callout("加白名单的命令会跳过沙箱,直接在系统中执行。仅对你信任的命令加白名单。", "warn")

    pdf.h2("9.3 (可选) 自定义 sandbox.json")
    pdf.para("如需更精细的文件访问控制,可编辑 sandbox.json:")
    pdf.code(r"""路径: %USERPROFILE%\.trae-cn\sandbox.json

示例片段:
{
  "filesystem": {
    "read": ["C:\\\\TradingAI\\\\"],
    "write": [
      "C:\\\\TradingAI\\\\pine-scripts\\\\",
      "C:\\\\TradingAI\\\\reports\\\\",
      "C:\\\\TradingAI\\\\logs\\\\"
    ]
  }
}""")
    pdf.para("系统会自动合并自定义配置与默认策略,自定义优先级更高。")

    # ============ 第十部分 ============
    pdf.add_page()
    pdf.h1("第十部分  验证连接")

    pdf.h2("10.1 健康检查")
    pdf.para("确保 TradingView Desktop 已用调试端口启动并打开了一个图表,然后在 TRAE 中输入:")
    pdf.code("运行 tv_health_check,告诉我 TradingView 是否连接成功")
    pdf.para("如果连接成功,会看到类似输出:")
    pdf.code("""cdp_connected: true
api_available: true
charts_visible: 1
current_symbol: NASDAQ:AAPL
current_timeframe: 1D""")

    pdf.h2("10.2 基础能力测试")
    pdf.para("依次测试以下指令,确认每条都能正常返回:")
    pdf.bullets([
        "把当前图表切换到 NVDA,周期 5 分钟,添加 200 SMA 和 RSI",
        "读取我 TradingView 自选股列表,告诉我今天涨幅最大的几只",
        "切到日线上,画出最重要的支撑位和阻力位",
        "给我一份 NVDA 今日盘后简报:发生了什么、关键位是否被突破、明日关注点",
    ])

    pdf.h2("10.3 测试 Pine Script 写入")
    pdf.para("试一个最简单的策略:")
    pdf.code("在当前图表注入一个 Pine Script v6 策略:RSI<30 买入,RSI>70 卖出,带 2% 止损。然后告诉我编译结果。")
    pdf.para("AI 应自动调用 write_pine_script 工具,编译通过后图表上会出现策略信号。")

    pdf.h2("10.4 截图分析")
    pdf.para("让 AI 截图当前图表并做形态分析:")
    pdf.code("截一张当前图表,告诉我你看到了哪些技术形态(头肩顶/双底/楔形等),并给出操作建议。")

    # ============ 第十一部分 ============
    pdf.add_page()
    pdf.h1("第十一部分  实战使用示例")

    pdf.h2("11.1 看盘:快速切换多标的")
    pdf.code("""依次把图表切到以下标的,每个停留 30 秒后报告
关键指标(MACD/RSI/成交量)状态:
- AAPL 1H
- TSLA 1H
- NVDA 1H
- BTCUSDT 1H
最后给我一个综合评分表。""")

    pdf.h2("11.2 写策略:从想法到回测")
    pdf.code("""帮我写一个 Pine Script v6 策略:
- 入场: 价格突破过去 20 根 K 线高点
- 出场: 价格跌破 10 周期 EMA
- 过滤: 成交量需大于 20 周期均量
- 时间框架: 1H
写完后注入当前图表并运行回测,
把回测结果(夏普、胜率、最大回撤)给我。""")

    pdf.h2("11.3 出研报:每日盘后自动复盘")
    pdf.code("""今天是交易日收盘后,请帮我:
1. 读取我的自选股列表(共 12 只)
2. 对每只票:
   - 日线收盘价、当日涨跌幅
   - 是否突破/跌破关键位
   - MACD 金叉/死叉
   - RSI 是否超买/超卖
3. 选出明日最值得关注的 3 只票并说明理由
4. 把报告保存为 C:\\TradingAI\\reports\\2026-07-22_daily.md""")

    pdf.h2("11.4 远程复盘:蒸馏顶级交易员")
    pdf.para("结合 TradingView 的 Bar Replay 功能,让 AI 帮你回放某交易员的历史交易:")
    pdf.code("""启动 Bar Replay,从 2025-01-01 开始,
按周播放,每周暂停一次,
让 AI 模拟一个价值交易员在这一周会怎么思考、
会找哪些入场机会、会如何管理仓位。
把每次的思考过程记录到 C:\\TradingAI\\reports\\replay_log.md。""")

    pdf.h2("11.5 批量筛选:扫描全市场")
    pdf.code("""扫描今天的美股市场,筛选出:
- 市值 > 50 亿
- 日涨幅 3% 到 8% 之间
- RSI 在 50-65(温和强势)
- 成交量 > 20 日均量 1.5 倍
列出符合条件的股票清单。""")

    # ============ 第十二部分 ============
    pdf.add_page()
    pdf.h1("第十二部分  常见问题排查")

    pdf.h2("Q1: tv_health_check 返回 cdp_connected: false")
    pdf.bullets([
        "检查 TradingView 是否用 --remote-debugging-port=9222 启动",
        "浏览器访问 http://localhost:9222/json/version 验证端口",
        "确认没有其他程序占用 9222 端口(netstat -ano | findstr 9222)",
        "如果端口被占用,改用 9223 并同步修改 .mcp.json",
    ])

    pdf.h2("Q2: MCP 服务在 TRAE 中显示 disconnected")
    pdf.bullets([
        "检查 .mcp.json 是否 JSON 语法正确(注意反斜杠双写)",
        "检查 node dist/index.js 能否手动运行成功",
        "查看 TRAE 输出面板(Output)的 MCP 日志",
        "完全退出 TRAE 再重启(不只是关窗口)",
    ])

    pdf.h2("Q3: AI 说找不到工具 / 工具不可用")
    pdf.bullets([
        "确认 .mcp.json 中的 args 路径与实际文件路径一致",
        "确认 node 命令在 PATH 中(终端执行 node --version 通过)",
        "确认项目已 npm install 完成",
        "如修改过 .mcp.json,必须重启 TRAE 才能生效",
    ])

    pdf.h2("Q4: 命令被沙箱拦截 / 网络访问被拒")
    pdf.bullets([
        "把对应命令前缀加到沙箱白名单(见第九部分)",
        "或在 sandbox.json 中放行 C:\\\\TradingAI\\\\ 目录",
        "失败时 TRAE 会询问是否沙箱外重试,可选择重试",
    ])

    pdf.h2("Q5: Pine Script 编译报错")
    pdf.bullets([
        "确认使用 v6 版本(部分老脚本用 v5,语法有差异)",
        "让 AI 把错误信息原文贴出来,逐条修复",
        "在 Pine Editor 中手动粘贴代码,可看到更详细报错",
    ])

    pdf.h2("Q6: TradingView 启动后端口没开放")
    pdf.bullets([
        "确认没有旧的 TradingView 进程残留(任务管理器结束所有 TradingView.exe)",
        "系统托盘里的 TradingView 图标也右键 Quit",
        "重新用调试快捷方式启动",
    ])

    pdf.h2("Q7: 操作很慢 / 频繁超时")
    pdf.bullets([
        "关闭不必要的其他扩展和程序,释放内存",
        "TradingView 图表标签页不要太多(2-3 个为佳)",
        "如使用远程桌面连接,带宽会影响响应速度",
    ])

    # ============ 第十三部分 ============
    pdf.add_page()
    pdf.h1("第十三部分  进阶玩法")

    pdf.h2("13.1 配合 Tushare MCP 拿国内市场数据")
    pdf.para("TradingView 在 A 股数据上有时不够全/不够准。可同时配置 Tushare MCP,AI 自动按市场选择数据源:")
    pdf.bullets([
        "美股 / 加密 / 外汇 → 用 TradingView MCP",
        "A 股 / 港股 / 国内期货 → 用 Tushare MCP(需 Tushare Pro token)",
    ])

    pdf.h2("13.2 自动化任务调度")
    pdf.para("结合 TRAE 的定时任务功能,可以让 AI 在每日盘后自动跑复盘:")
    pdf.bullets([
        "每日 16:00 自动运行复盘脚本",
        "把研报保存到 C:\\\\TradingAI\\\\reports\\\\YYYY-MM-DD_daily.md",
        "如有重要信号(突破/背离),触发桌面通知",
    ])

    pdf.h2("13.3 与其他 MCP 联动")
    pdf.table(
        ["MCP", "联动场景"],
        [
            ["filesystem", "管理本地 Pine 脚本库、研报归档"],
            ["git", "把策略版本管理起来,支持回滚"],
            ["fetch / brave-search", "AI 看盘同时抓最新新闻、财报"],
            ["数据库 (Postgres/SQLite)", "持久化历史信号、回测结果"],
        ],
        col_widths=[40, 134]
    )

    pdf.h2("13.4 多图表并行分析")
    pdf.para("打开多个 TradingView 标签页,AI 可在它们之间切换并交叉对比:")
    pdf.code("""打开三个标签页:
1. AAPL 1D
2. TSLA 1D
3. NVDA 1D
对比它们最近 60 天的形态,
找出哪个最强、哪个最弱,
推荐一个明天做多的票。""")

    pdf.h2("13.5 蒸馏交易员的完整工作流")
    pdf.bullets([
        "录制(或下载)目标交易员的实盘回放视频",
        "用 Bar Replay 还原当时的市场环境",
        "让 AI 在每个决策点停顿,推测交易员可能的判断逻辑",
        "把推测结果结构化:入场理由、止损位、目标位、仓位逻辑",
        "回测这个策略在历史数据上的表现",
        "若表现达标,固化为自己的 Pine Script 策略",
    ])

    # ============ 附录 ============
    pdf.add_page()
    pdf.h1("附录  命令速查 / 文件路径 / 参考链接")

    pdf.h2("A.1 命令速查表")
    pdf.table(
        ["命令", "用途"],
        [
            ["node --version", "检查 Node.js 是否安装"],
            ["npm --version", "检查 npm 是否可用"],
            ["npm install", "在 tradingview-mcp 目录安装依赖"],
            ["npm run build", "构建项目(如需要)"],
            ["node dist/index.js", "手动启动 MCP Server 测试"],
            ["git clone <url>", "克隆仓库"],
            ["netstat -ano | findstr 9222", "检查 9222 端口占用"],
            ["http://localhost:9222/json/version", "浏览器验证 CDP 端口"],
        ],
        col_widths=[80, 94]
    )

    pdf.h2("A.2 重要文件路径速查")
    pdf.table(
        ["文件", "路径"],
        [
            [".mcp.json (项目级)", "C:\\\\TradingAI\\\\.mcp.json"],
            ["settings.json (用户级)", "%USERPROFILE%\\\\.trae-cn\\\\settings.json"],
            ["sandbox.json", "%USERPROFILE%\\\\.trae-cn\\\\sandbox.json"],
            ["TradingView.exe", "%LOCALAPPDATA%\\\\Programs\\\\TradingView\\\\TradingView.exe"],
            ["tradingview-mcp", "C:\\\\TradingAI\\\\tradingview-mcp\\\\"],
            ["Pine 脚本库", "C:\\\\TradingAI\\\\pine-scripts\\\\"],
            ["研报输出", "C:\\\\TradingAI\\\\reports\\\\"],
        ],
        col_widths=[55, 119]
    )

    pdf.h2("A.3 参考链接")
    pdf.bullets([
        "TRAE 官网: https://www.trae.cn/",
        "TRAE 文档: https://docs.trae.cn/",
        "TRAE 下载: https://www.trae.cn/ide/download",
        "tradingview-mcp 项目: https://github.com/tradesdontlie/tradingview-mcp",
        "TradingView Desktop 下载: https://www.tradingview.com/desktop/",
        "Node.js 下载: https://nodejs.org/",
        "Chrome DevTools Protocol 文档: https://chromedevtools.github.io/devtools-protocol/",
        "MCP 协议规范: https://modelcontextprotocol.io/",
        "Tushare Pro(国内市场数据): https://tushare.pro/",
    ])

    pdf.h2("A.4 一句话启动流程(速记)")
    pdf.code("""1. 启动带调试端口的 TradingView
   "C:\\...\\TradingView.exe" --remote-debugging-port=9222

2. 打开一个图表标签页

3. 启动 TRAE IDE,打开 C:\\TradingAI\\ 项目

4. 在对话面板输入:
   运行 tv_health_check 并告诉我连接状态

5. 连接成功后,自然语言下指令即可。""")

    pdf.h2("A.5 安全提示")
    pdf.callout("tradingview-mcp 是社区开源项目,使用前请审阅源码。本指南基于公开资料整理,不构成投资建议。AI 分析结果仅供决策参考,实盘交易风险自负。", "danger")

    # ============ 输出 ============
    pdf.output(OUTPUT_PATH)
    print(f"PDF 已生成: {OUTPUT_PATH}")

    import os
    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"文件大小: {size_kb:.1f} KB,总页数: {pdf.page_no()}")


if __name__ == "__main__":
    build()
