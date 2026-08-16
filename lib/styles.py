# -*- coding: utf-8 -*-
"""统一视觉主题与全局 CSS —— 所有页面共用，保证风格一致且响应式。

⚠️ 安全边界：本文件**只注入展示层 CSS**，不包含任何授权码算法、
加密密钥或业务逻辑。授权码在服务器端（lib/auth_core.py）生成后，
仅把结果字符串下发到前端；浏览器自始至终拿不到算法本身。
"""

from lib.config import (
    PRIMARY, PRIMARY_DARK, ACCENT, GOLD, BG, CARD, TEXT, MUTED, BORDER,
)


def inject_global_css() -> None:
    """在每个页面顶部调用一次，注入全局样式（含响应式适配）。"""
    import streamlit as st
    css = f"""
    <style>
    :root {{
        --primary:{PRIMARY}; --primary-dark:{PRIMARY_DARK};
        --accent:{ACCENT}; --gold:{GOLD};
        --bg:{BG}; --card:{CARD}; --text:{TEXT}; --muted:{MUTED}; --border:{BORDER};
    }}

    /* ===== 基础 ===== */
    html, body, .stApp {{
        background: var(--bg) !important;
        color: var(--text);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
            "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
            "Helvetica Neue", Arial, sans-serif;
    }}
    .main .block-container {{ max-width: 1080px; padding: 1.25rem 1.5rem 4rem; }}
    ::selection {{ background: rgba(42,127,184,.25); }}

    /* ===== Hero ===== */
    .hero {{
        position: relative; border-radius: 20px; padding: 44px 40px;
        color: #fff; margin-bottom: 24px; overflow: hidden;
        background: linear-gradient(135deg, var(--primary-dark) 0%, var(--primary) 45%, var(--accent) 120%);
        box-shadow: 0 18px 40px -18px rgba(15,38,64,.55);
    }}
    .hero::after {{
        content: ""; position: absolute; right: -60px; top: -60px;
        width: 220px; height: 220px; border-radius: 50%;
        background: radial-gradient(circle, rgba(201,162,39,.35), transparent 70%);
    }}
    .hero h1 {{ font-size: 36px; margin: 0 0 10px; letter-spacing: 1px; font-weight: 800; }}
    .hero p {{ font-size: 16px; opacity: .92; margin: 4px 0; line-height: 1.7; }}
    .hero .pill {{
        display: inline-block; margin-top: 14px; padding: 6px 14px;
        border: 1px solid rgba(255,255,255,.35); border-radius: 999px;
        font-size: 13px; letter-spacing: 1px; backdrop-filter: blur(2px);
    }}

    /* ===== 区块卡片 ===== */
    .sec {{
        background: var(--card); border: 1px solid var(--border);
        border-radius: 16px; padding: 26px 28px; margin-bottom: 20px;
        box-shadow: 0 6px 24px -16px rgba(15,38,64,.25);
    }}
    .sec-title {{
        display: flex; align-items: center; gap: 10px;
        color: var(--primary); font-size: 21px; font-weight: 700; margin: 0 0 14px;
    }}
    .sec-title::before {{
        content: ""; width: 5px; height: 22px; border-radius: 3px;
        background: linear-gradient(var(--accent), var(--gold));
    }}
    .sec p.lead {{ color: var(--muted); line-height: 1.8; font-size: 15px; margin-top: 0; }}

    /* ===== 表单卡片（申请表单等聚类容器）===== */
    .form-card {{
        background: var(--card); border: 1px solid var(--border);
        border-radius: 16px; padding: 26px 28px; margin-bottom: 20px;
        box-shadow: 0 6px 24px -16px rgba(15,38,64,.25);
    }}

    /* ===== 特色卡片（响应式网格）===== */
    .feat-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 6px; }}
    /* 三步激活专用：3 列填满整宽 */
    .step-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 6px; }}
    .feat {{
        background: linear-gradient(180deg, #fbfdff, #f3f7fb);
        border: 1px solid var(--border); border-radius: 12px; padding: 16px;
        transition: transform .18s ease, box-shadow .18s ease;
    }}
    .feat:hover {{ transform: translateY(-4px); box-shadow: 0 12px 24px -16px rgba(15,38,64,.4); }}
    .feat .ico {{ font-size: 22px; }}
    .feat b {{ display: block; color: var(--accent); margin: 8px 0 4px; font-size: 15px; }}
    .feat span {{ color: var(--muted); font-size: 13.5px; line-height: 1.65; }}

    /* ===== 网盘下载卡片（默认折叠，点击展开）===== */
    .netdisk-card {{
        margin-top: 12px; padding: 18px 20px; border-radius: 14px;
        background: linear-gradient(135deg, #f4f9ff, #eef3f9);
        border: 1px solid var(--border);
    }}
    .netdisk-url {{
        font-size: 15px; word-break: break-all; line-height: 1.9;
        background: #fff; border: 1px dashed var(--accent); border-radius: 10px;
        padding: 12px 14px; margin: 8px 0 14px;
    }}
    .netdisk-url a {{ color: var(--accent); font-weight: 600; text-decoration: none; }}
    .netdisk-url a:hover {{ text-decoration: underline; }}

    /* ===== 表单美化 ===== */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {{
        border-radius: 10px !important; border: 1px solid var(--border) !important;
        padding: 10px 12px !important; background: #fff !important;
        transition: border-color .15s, box-shadow .15s;
    }}
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div:focus-within {{
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px rgba(42,127,184,.15) !important;
    }}
    /* 只读回显输入框（期限实时显示）更醒目 */
    .stTextInput > div > div > input:disabled {{
        background: #f3f8fd !important;
        color: var(--primary) !important;
        -webkit-text-fill-color: var(--primary) !important;
        font-weight: 600 !important;
        cursor: default !important;
    }}

    /* ===== 按钮美化 ===== */
    .stButton > button {{
        border-radius: 10px !important; font-weight: 600 !important; border: none !important;
        padding: .6rem 1.2rem !important;
        transition: transform .12s ease, box-shadow .12s ease, filter .12s ease;
    }}
    .stButton > button:hover {{ transform: translateY(-1px); filter: brightness(1.05); }}
    .stDownloadButton > button {{ border-radius: 10px !important; font-weight: 600 !important; }}
    .stLinkButton > a {{
        border-radius: 10px !important; font-weight: 600 !important; border: none !important;
        padding: .6rem 1.4rem !important;
        background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
        box-shadow: 0 10px 22px -14px rgba(21,50,79,.9);
    }}

    /* ===== 注册码弹窗卡片（生成后卡片式展示）===== */
    .auth-card {{
        margin: 18px 0; padding: 28px 30px; border-radius: 18px;
        background: linear-gradient(180deg, #ffffff 0%, #f5fbff 100%);
        border: 1px solid var(--border);
        box-shadow: 0 24px 50px -22px rgba(15,38,64,.45);
        animation: authPop .22s ease;
    }}
    @keyframes authPop {{
        from {{ transform: translateY(8px) scale(.97); opacity: 0; }}
        to   {{ transform: none; opacity: 1; }}
    }}
    .auth-card .auth-badge {{ text-align: center; font-size: 42px; line-height: 1; }}
    .auth-card .auth-title {{
        text-align: center; color: var(--primary); font-size: 22px;
        font-weight: 800; margin: 8px 0 4px;
    }}
    .auth-card .auth-sub {{ text-align: center; color: var(--muted); font-size: 14px; margin: 0 0 16px; }}
    .auth-card .auth-info {{
        display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 16px;
    }}
    .auth-card .auth-info > div {{
        background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px;
    }}
    .auth-card .auth-info span {{ display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; }}
    .auth-card .auth-info b {{ font-size: 14.5px; color: var(--text); word-break: break-all; }}
    .auth-card .auth-code-label {{ font-size: 13px; color: var(--muted); margin-bottom: 6px; }}
    .auth-card .stCodeBlock {{ font-size: 15px; }}

    /* ===== 首页右上角申请入口 ===== */
    .apply-entry-note {{ text-align: right; font-size: 12px; color: var(--muted); margin-top: -4px; }}

    /* ===== 使用说明书展开区 ===== */
    .manual-tip {{ color: var(--muted); font-size: 14px; line-height: 1.8; }}
    .manual-desc {{ color: var(--text); font-size: 14.5px; line-height: 1.85; margin-bottom: 10px; white-space: pre-wrap; }}

    /* ===== 表格美化 ===== */
    .stDataFrame {{ border-radius: 12px; overflow: hidden; }}

    /* ===== 后台设置块（标题化 + 渐变）===== */
    .setting-box {{
        background: linear-gradient(180deg, #fbfdff, #f3f7fb);
        border: 1px solid var(--border); border-radius: 14px;
        padding: 18px 20px; margin-top: 12px;
        box-shadow: inset 0 1px 0 #fff, 0 4px 16px -12px rgba(15,38,64,.2);
    }}
    .setting-box p:first-child {{ margin-top: 0; }}
    .setting-box p:first-child b {{
        display: block; color: var(--primary); font-size: 16px; font-weight: 800;
        padding-bottom: 8px; margin-bottom: 12px; border-bottom: 1px dashed var(--border);
    }}

    /* ===== 后台：统计卡片（申请记录）===== */
    .admin-stat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 8px 0 4px; }}
    .admin-stat {{
        background: linear-gradient(135deg, var(--primary-dark), var(--primary));
        color: #fff; border-radius: 14px; padding: 18px 16px; text-align: center;
        box-shadow: 0 10px 24px -16px rgba(15,38,64,.5);
    }}
    .admin-stat.accent {{ background: linear-gradient(135deg, var(--accent), var(--gold)); }}
    .admin-stat.gold {{ background: linear-gradient(135deg, var(--gold), #c8961f); }}
    .admin-stat .as-label {{ font-size: 13px; opacity: .88; }}
    .admin-stat .as-value {{ font-size: 30px; font-weight: 800; margin-top: 6px; letter-spacing: 1px; }}

    /* ===== 后台：列表行（章节 / 功能项）===== */
    .list-name {{
        display: inline-flex; align-items: center; gap: 6px;
        font-size: 14.5px; color: var(--text); font-weight: 600;
    }}
    .list-name b {{ color: var(--primary); }}

    /* ===== 后台：Tab 内容间距 ===== */
    .stTabs [data-baseweb="tab-panel"] {{ padding-top: 14px; }}

    /* ===== 登录卡片 ===== */
    .login-card {{
        max-width: 420px; margin: 7vh auto 0; background: var(--card);
        border: 1px solid var(--border); border-radius: 16px;
        padding: 32px 30px 26px; box-shadow: 0 18px 40px -22px rgba(15,38,64,.4);
        border-top: 4px solid var(--accent);
    }}
    .login-card .login-head {{ text-align: center; font-size: 34px; }}
    .login-card .login-title {{ text-align: center; font-size: 20px; font-weight: 800; color: var(--primary); margin-top: 6px; }}
    .login-card .login-sub {{ text-align: center; font-size: 13px; color: var(--muted); margin-top: 4px; margin-bottom: 14px; }}

    /* ===== 首页品牌标题：陈迷审记 | 鉴微（其中「鉴微」可点击暗门）===== */
    .brand-line {{ display: flex; align-items: center; justify-content: center; gap: 1px; flex-wrap: wrap; margin: 4px 0; }}
    .brand-line .brand-prefix {{ font-size: 34px; font-weight: 800; color: #fff; letter-spacing: 1px; margin-right: 4px; }}
    .brand-line .stButton {{ display: inline-block; }}
    .brand-line .stButton > button {{
        font-size: 34px !important; font-weight: 800 !important; line-height: 1 !important;
        background: transparent !important; border: none !important;
        color: #fff !important; padding: 0 .03em !important;
        box-shadow: none !important; letter-spacing: 1px;
    }}
    .brand-line .stButton > button:hover {{ color: var(--gold) !important; transform: translateY(-2px); }}

    /* ===== 网盘富文本链接 ===== */
    .netdisk-rich {{ font-size: 15px; line-height: 1.95; word-break: break-all; }}
    .netdisk-rich .nd-text {{ color: var(--text); }}
    .netdisk-rich .nd-link {{
        color: var(--accent); font-weight: 600; text-decoration: none;
        background: linear-gradient(transparent 62%, rgba(201,162,39,.4) 0);
        padding: 1px 4px; border-radius: 4px; margin: 0 2px;
    }}
    .netdisk-rich .nd-link:hover {{ background: var(--gold); color: #fff; }}

    /* ===== 后台品牌头 / 脚注 ===== */
    .admin-hero {{
        border-radius: 16px; padding: 22px 26px; margin-bottom: 18px; color: #fff;
        background: linear-gradient(135deg, var(--primary-dark) 0%, var(--primary) 50%, var(--accent) 130%);
        box-shadow: 0 16px 36px -18px rgba(15,38,64,.5);
    }}
    .admin-hero .admin-brand {{ font-size: 26px; font-weight: 800; letter-spacing: 1px; }}
    .admin-hero .admin-brand span {{ font-size: 16px; font-weight: 600; opacity: .9; margin-left: 8px; }}
    .admin-hero .admin-meta {{ font-size: 13px; opacity: .92; margin-top: 8px; line-height: 1.8; }}
    .admin-foot {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 18px; }}

    /* ===== 通用回显提示 ===== */
    .echo-tip {{ color: var(--accent); font-size: 13px; margin-top: 2px; }}

    /* ===== 侧边栏整体文字靠左 ===== */
    [data-testid="stSidebar"] {{ text-align: left !important; }}

    /* ===== 左侧导航按钮：按钮本身 + 内部文字均靠左 ===== */
    [data-testid="stSidebar"] .stButton > button,
    [data-testid="stSidebar"] .stButton > button > div {{
        justify-content: flex-start !important;
        text-align: left !important;
        width: 100% !important;
        padding-left: 16px !important;
        padding-right: 16px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
    }}
    [data-testid="stSidebar"] .stButton > button span {{
        justify-content: flex-start !important;
        text-align: left !important;
        width: 100% !important;
        display: inline-block !important;
    }}

    /* ===== 授权期限实时回显（水印框）===== */
    .duration-echo {{
        margin-top: 8px; padding: 12px 14px; border-radius: 10px;
        background: linear-gradient(180deg, #f3f8fd, #eaf2fa);
        border: 1px dashed var(--accent); color: var(--primary);
        font-size: 14.5px; line-height: 1.7;
    }}
    .duration-echo b {{ color: var(--accent); font-weight: 700; }}
    .duration-echo .de-label {{ font-size: 12px; color: var(--muted); }}

    /* ===== 后台管理大卡片 ===== */
    .admin-card {{
        background: var(--card); border: 1px solid var(--border);
        border-radius: 18px; padding: 22px 26px 26px; margin-bottom: 20px;
        box-shadow: 0 14px 36px -22px rgba(15,38,64,.4);
        border-top: 3px solid var(--accent);
    }}
    .admin-card .admin-card-title {{
        font-size: 21px; font-weight: 800; color: var(--primary);
        display: flex; align-items: center; gap: 8px; margin-bottom: 16px;
    }}

    /* ===== 产品展示：十大功能域网格 ===== */
    .domain-grid {{
        display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px;
        margin-top: 12px;
    }}
    .domain-item {{
        background: linear-gradient(180deg, #fbfdff, #f3f7fb);
        border: 1px solid var(--border); border-radius: 12px;
        padding: 14px 12px; text-align: center;
        transition: transform .18s ease, box-shadow .18s ease;
    }}
    .domain-item:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px -14px rgba(15,38,64,.4); }}
    .domain-item .domain-id {{
        display: inline-block; font-size: 11px; font-weight: 800;
        color: #fff; background: linear-gradient(135deg, var(--accent), var(--gold));
        padding: 2px 8px; border-radius: 99px; letter-spacing: 1px; margin-bottom: 6px;
    }}
    .domain-item b {{ display: block; color: var(--primary); font-size: 14px; font-weight: 700; margin: 4px 0 2px; }}
    .domain-item span {{ font-size: 12px; color: var(--muted); line-height: 1.6; }}

    /* ===== 产品展示：效率对比表 ===== */
    .eff-table {{
        width: 100%; border-collapse: collapse; margin-top: 8px;
        border-radius: 12px; overflow: hidden;
        box-shadow: 0 2px 12px -8px rgba(15,38,64,.25);
    }}
    .eff-table th {{
        background: var(--primary); color: #fff; padding: 12px 16px;
        font-size: 14px; font-weight: 700; text-align: left;
    }}
    .eff-table td {{
        padding: 12px 16px; font-size: 14px; border-bottom: 1px solid var(--border);
        background: #fff;
    }}
    .eff-table tr:last-child td {{ border-bottom: none; }}
    .eff-table td.old {{ color: #dc2626; text-decoration: line-through; opacity: .75; }}
    .eff-table td.new {{ color: #059669; font-weight: 700; }}
    .eff-table td.speed {{
        font-size: 13px; font-weight: 800; color: #fff;
        background: linear-gradient(135deg, var(--accent), var(--gold));
        text-align: center; border-radius: 8px;
    }}

    /* ===== 产品展示：质量提升网格 ===== */
    .quality-grid {{
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 14px;
    }}
    .quality-item {{
        background: linear-gradient(135deg, #f5fbff, #eef6fd);
        border: 1px solid rgba(42,127,184,.18); border-radius: 10px;
        padding: 14px 12px;
    }}
    .quality-item b {{ display: block; color: var(--accent); font-size: 13.5px; font-weight: 700; margin-bottom: 3px; }}
    .quality-item span {{ font-size: 12.5px; color: var(--muted); line-height: 1.65; }}

    /* ===== 产品展示：技术内核卡片 ===== */
    .tech-grid {{
        display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-top: 12px;
    }}
    .tech-card {{
        background: linear-gradient(180deg, #ffffff, #f9fcff);
        border: 1px solid var(--border); border-radius: 12px;
        padding: 16px 14px; transition: transform .18s ease;
    }}
    .tech-card:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px -14px rgba(15,38,64,.35); }}
    .tech-card b {{ display: block; color: var(--primary); font-size: 14.5px; font-weight: 700; margin-bottom: 5px; }}
    .tech-card b::before {{
        content: "⚙️ "; font-size: 16px;
    }}
    .tech-card span {{ font-size: 13px; color: var(--muted); line-height: 1.7; }}

    /* ===== 产品展示：工程化安全执行卡片 ===== */
    .eng-card {{
        background: linear-gradient(180deg, #fbfdff, #f3f7fb);
        border: 1px solid var(--border); border-radius: 14px;
        padding: 18px 20px; height: 100%;
    }}
    .eng-card h4 {{ color: var(--primary); font-size: 16px; font-weight: 800; margin: 0 0 10px; }}
    .eng-card ul {{ margin: 0; padding-left: 20px; font-size: 13.5px; line-height: 2; color: var(--text); }}
    .eng-card li {{ margin-bottom: 2px; }}
    .eng-tag {{
        margin-top: 10px; font-size: 12px; color: var(--accent); font-weight: 600;
        padding: 6px 12px; background: rgba(42,127,184,.08);
        border-radius: 99px; display: inline-block;
    }}

    /* ===== 产品展示：能力延展卡片 ===== */
    .ext-grid {{
        display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 12px;
    }}
    .ext-card {{
        background: linear-gradient(135deg, #f5fafd, #eef6fa);
        border: 1px solid rgba(42,127,184,.15); border-radius: 12px;
        padding: 18px 16px; transition: transform .18s ease;
    }}
    .ext-card:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px -14px rgba(15,38,64,.3); }}
    .ext-card b {{ display: block; color: var(--primary-dark); font-size: 15px; font-weight: 700; margin-bottom: 6px; }}
    .ext-card b::before {{ content: "∞ "; }}
    .ext-card span {{ font-size: 13px; color: var(--muted); line-height: 1.75; }}

    /* ===== 响应式（含新增展示组件）===== */
    /* 中等屏幕（平板）：四大特色与技术内核降为 2 列，避免拥挤 */
    @media (max-width: 900px) {{
        .feat-grid {{ grid-template-columns: repeat(2, 1fr); }}
        .step-grid {{ grid-template-columns: repeat(2, 1fr); }}
        .tech-grid {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    @media (max-width: 768px) {{
        .main .block-container {{ padding: 0.75rem 0.9rem 3rem; }}
        .hero {{ padding: 30px 22px; border-radius: 14px; }}
        .hero h1 {{ font-size: 26px; }}
        .sec {{ padding: 20px 18px; border-radius: 12px; }}
        .feat-grid {{ grid-template-columns: 1fr; }}
        .step-grid {{ grid-template-columns: 1fr; }}
        .auth-card .auth-info {{ grid-template-columns: 1fr; }}
        .domain-grid {{ grid-template-columns: repeat(2, 1fr); }}
        .quality-grid {{ grid-template-columns: 1fr 1fr; }}
        .tech-grid {{ grid-template-columns: 1fr; }}
        .ext-grid {{ grid-template-columns: 1fr; }}
        .eff-table {{ font-size: 12px; }}
        .eff-table th, .eff-table td {{ padding: 8px 10px; }}
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def hero(title: str, subtitle: str, pill: str = "") -> None:
    """渲染顶部 Hero 区块。"""
    import streamlit as st
    pill_html = f'<div class="pill">{pill}</div>' if pill else ""
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p>{pill_html}</div>',
        unsafe_allow_html=True,
    )


def section_title(text: str) -> None:
    """渲染带装饰条的区块标题。"""
    import streamlit as st
    st.markdown(f'<div class="sec-title">{text}</div>', unsafe_allow_html=True)


def feature_cards(items: list) -> None:
    """items: list of (icon, title, desc)。渲染响应式特色卡片网格。"""
    import streamlit as st
    cards = "".join(
        f'<div class="feat"><div class="ico">{ico}</div><b>{t}</b><span>{d}</span></div>'
        for ico, t, d in items
    )
    st.markdown(f'<div class="feat-grid">{cards}</div>', unsafe_allow_html=True)
