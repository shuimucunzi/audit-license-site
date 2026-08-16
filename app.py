# -*- coding: utf-8 -*-
"""陈迷审记 | 鉴微 —— 官网前台入口（自定义左侧导航，部署到 Streamlit Cloud）。

公开页面（session_state 路由）：首页 · APP下载 / 软件使用说明书 / 注册码申请
后台编辑器为独立本地程序（backend/admin_app.py），不随本前台部署。

⚠️ 安全：授权码算法仅在服务器端生成，前端只拿到结果串。
⚠️ 隐私：全站不含任何个人信息（姓名 / 事务所 / 电话 / 微信）。
"""

import html
import streamlit as st

from lib import auth_core as ac, config, db
from lib.apply import process_application, ApplicationError
from lib import notify
from lib.display import render_netdisk_rich
from lib.styles import (
    inject_global_css, hero, section_title, feature_cards,
)

# 仅允许 http/https 链接（防止 javascript:/data: 等注入到 href）
def _safe_url(url: str) -> bool:
    return bool(url) and url.startswith(("http://", "https://"))

st.set_page_config(
    page_title=f"{config.SITE_NAME} · 官网",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 注入统一主题（仅展示层 CSS，无算法 / 无密钥 / 无个人信息）
inject_global_css()
db.init_db()

# ===================== 启动自检：缺参即在页面顶部告警 =====================
# 每次启动（及每次页面刷新）检查实际生效配置；必填缺失 → 红色错误并列出缺哪个参数；
# 仅邮件通知缺失 → 黄色提示（不影响注册码）；齐全则不显示任何内容。
_missing_required = config.check_required_config()
if _missing_required:
    st.error(
        "⚠️ 站点配置不完整：**必填参数缺失**，注册码生成或下载链接将不可用。"
        "请在 Streamlit Cloud 的 **Settings → Secrets** 中补充以下项："
    )
    st.markdown("\n".join(
        f"- `{m}`（{config.REQUIRED_PARAM_LABELS.get(m, '')}）" for m in _missing_required
    ))
else:
    _missing_notify = config.check_notify_config()
    if _missing_notify:
        st.warning(
            "ℹ️ 邮件通知未完全配置（不影响注册码生成）：申请成功时不会给站长发邮件。"
            "如需开启，请在 Secrets 中补充以下 `NOTIFY_*` 项："
        )
        st.markdown("\n".join(
            f"- `{m}`（{config.NOTIFY_PARAM_LABELS.get(m, '')}）" for m in _missing_notify
        ))

# ============================ 路由状态 ============================
if "current_page" not in st.session_state:
    st.session_state["current_page"] = "home"


# ============================ 首页（产品展示落地页）============================
import os as _os

def page_home() -> None:
    _assets = _os.path.join(_os.path.dirname(__file__), "assets", "screenshots")

    # ── Hero：品牌 + Slogan + CTA ──
    hero(
        f"{config.SITE_NAME}",
        "基于 AI 大模型的智能化审计作业辅助工具2",
        pill="Excel · VSTO 智能审计插件",
    )
    st.markdown(
        '<div style="text-align:center;margin:-6px 0 18px;color:var(--muted);'
        'font-size:15px;letter-spacing:2px;">'
        '" <b>一次操作，一个 Skill</b> " —— 让专业经验成为可复用的数字资产</div>',
        unsafe_allow_html=True,
    )

    # CTA 双按钮
    cta1, cta2 = st.columns(2)
    with cta1:
        if st.button("🎫 立即申请注册码", type="primary", use_container_width=True):
            st.session_state["current_page"] = "apply"
            st.rerun()
    with cta2:
        if st.button("⬇️ 查看安装包下载", use_container_width=True):
            # 提示用户向下滚动
            st.toast("📦 请向下滚动至「安装包下载」区域")

    # ── ① 行业痛点 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("🔍 审计工作的双重困境")
        ct, ci = st.columns([7, 5])
        with ct:
            st.markdown(
                f'<p class="lead">审计工作中，高达 <b style="color:#dc2626;font-size:20px;">80%</b> '
                f'的时间被消耗在抽样、抽凭、底稿整理等可标准化的重复劳动上，'
                f'严重挤占了用于风险评估与专业判断的高价值时间。</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;">'
                '<div class="feat"><div class="ico">01</div>'
                '<b>人力压力：价值内耗</b><span>项目高峰期人手严重短缺，资深人员被迫深陷基础重复操作。</span></div>'
                '<div class="feat"><div class="ico">02</div>'
                '<b>知识复用困境</b><span>审计经验高度依赖个人，难以形成可复用的数字化资产。</span></div>'
                '</div>', unsafe_allow_html=True,
            )
        with ci:
            _p = _os.path.join(_assets, "shot_pain.jpeg")
            if _os.path.exists(_p):
                st.image(_p, caption="审计工作痛点", use_container_width=True)
        # ── 破局之道：移出 columns，填满整行宽度 ──
        st.markdown(
            '<div style="margin-top:16px;padding:14px 18px;'
            'background:#f0f7ff;border-left:4px solid var(--accent);'
            'border-radius:0 10px 10px 0;font-size:14px;line-height:1.85;">'
            '<b>🔑 破局之道：</b>将每一步审计操作沉淀为可复用的数字资产（Skill），'
            '让审计智慧从"个人记忆"变成"组织资产"，实现从重复劳动到知识复利的进化。</div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ② 四大核心特色 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("✨ 四大核心特色，重塑审计作业模式")
        feature_cards([
            ("🔄", "自成长闭环",
             "构建经验沉淀的正向循环。每一次使用都是一次进化，让工具越用越懂业务，越用越高效。"),
            ("💬", "一句话操作",
             "彻底打破技术壁垒，支持自然语言交互。像聊天一样下达指令，AI 即刻理解并执行，零门槛上手。"),
            ("🔗", "全链路闭环",
             "覆盖数据采集→智能抽凭→底稿生成→函证管理的完整流程。一站式作业体验，避免多系统割裂感。"),
            ("🎯", "行业深度定制",
             "专为审计场景打造，深度贴合中国审计准则与实务要求。更懂会计科目、底稿规范和事务所痛点。"),
        ])
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ③ 十大功能域 D0-D9 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("⚡ 十大功能域，D0-D9 全链路覆盖")
        st.markdown(
            '<p class="lead"><b>AI 自动路由</b> —— 用户只需提出需求，AI 便能自动识别并调度对应能力域，'
            '构建从基础操作到函证出具的完整作业主线，实现全流程智能化闭环。</p>',
            unsafe_allow_html=True,
        )
        _domains = [
            ("D0", "基础操作", "文件归档 / 目录创建 / 格式标准化"),
            ("D1", "数据清洗", "多源数据整理 / 异常值剔除 / 标准化处理"),
            ("D2", "高级功能", "复杂逻辑运算 / 跨表关联 / 深度分析"),
            ("D3", "报告图表", "趋势图 / 对比表等可视化报表一键生成"),
            ("D4", "审计导入", "灵活适配各类财务软件与多格式数据源"),
            ("D5", "凭证抽凭", "基于风险导向的智能抽样与自动核对"),
            ("D6", "审计查询", "全域账簿快速检索 / 多维度穿透查询"),
            ("D7", "底稿复核", "勾稽关系自动校验 / 合规性核查"),
            ("D8", "现金流·TB", "现金流量表编制 / 试算平衡表生成"),
            ("D9", "函证管理", "函证批量生成 / 发送追踪 / 结果匹配"),
        ]
        _dh = "".join(
            f'<div class="domain-item"><span class="domain-id">{d[0]}</span>'
            f'<b>{d[1]}</b><span>{d[2]}</span></div>' for d in _domains
        )
        st.markdown(f'<div class="domain-grid">{_dh}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ④ 效率对比 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("🚀 效率飞跃：从「天级」到「分钟级」")
        _effs = [
            ("数据整理", "半小时", "3 分钟", "10×"),
            ("现金流量表编制", "30 分钟", "5 分钟", "6×"),
            ("往来函证处理", "半天", "1 小时", "4×"),
            ("项目目录搭建", "2 小时", "10 分钟", "12×"),
        ]
        _th = (
            '<table class="eff-table"><thead><tr>'
            '<th>代表性任务</th><th>传统耗时</th><th>鉴微耗时</th><th>提速</th>'
            '</tr></thead><tbody>'
        )
        for n, o, nw, s in _effs:
            _th += f'<tr><td>{n}</td><td class="old">{o}</td><td class="new">{nw}</td><td class="speed">{s}</td></tr>'
        _th += '</tbody></table>'
        st.markdown(_th, unsafe_allow_html=True)

        # 质量提升
        st.markdown("<br>", unsafe_allow_html=True)
        _quals = [
            ("抽样科学化", "随机+金额分层双引擎，精准锁定高风险领域"),
            ("技能标准化", "参数与方法统一，确保输出质量稳定"),
            ("经验资产化", "个人经验转化为团队共享资产"),
            ("底稿规范化", "格式与命名自动统一，降低复核难度"),
        ]
        _qh = "".join(f'<div class="quality-item"><b>{q[0]}</b><span>{q[1]}</span></div>' for q in _quals)
        st.markdown(f'<div class="quality-grid">{_qh}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ⑤ 技术内核 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("🧠 强大的技术内核：五大特殊能力，一个编排中枢")
        _techs = [
            ("Skill 管理", "专业审计经验的自动沉淀与版本管理，支持迭代优化与一键回滚"),
            ("Plan 模式", "AI 先行制定详细执行方案，人工掌控执行开关，步骤可追溯、失败可恢复"),
            ("脚本引擎", "无缝集成 Python 与 Shell 环境，数据分析与系统控制深度融入工作流"),
            ("IMA 业务知识库", "企业制度、业务逻辑转化为 AI 上下文，提供精准建议"),
            ("MCP 生态扩展", "即插即用魔塔社区及各类外部工具，无限扩展审计工具箱"),
        ]
        _tg = "".join(f'<div class="tech-card"><b>{t[0]}</b><span>{t[1]}</span></div>' for t in _techs)
        st.markdown(f'<div class="tech-grid">{_tg}</div>', unsafe_allow_html=True)
        st.markdown(
            '<p style="margin-top:16px;text-align:center;font-size:14px;color:var(--muted);'
            'padding:14px 18px;background:linear-gradient(180deg,#f4f9ff,#eef3f9);border-radius:12px;">'
            '🧠 <b>统一编排中枢：AI 会话内核 (AiService)</b><br>'
            '<span style="font-size:13px;">作为系统的"智能大脑"，统一调度经验沉淀、方案规划、'
            '工具执行与知识检索，实现全流程协同与自动化闭环。</span></p>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ⑥ 安全执行 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("🛡️ 工程化的经验管理与安全执行")
        _ecol1, _ecol2 = st.columns(2)
        with _ecol1:
            st.markdown(
                '<div class="eng-card"><h4>📦 Skill 管理：让经验主动生长</h4>'
                '<ul><li>感知引擎 (Perception) — 精准捕捉意图</li>'
                '<li>版本控制 (Version) — 全量回溯对比</li>'
                '<li>自动修复 (AutoHealer) — 异常自愈</li>'
                '<li>安全扫描 (Security) — 实时拦截高危</li></ul>'
                '<p class="eng-tag">主动生长 · 版本可控 · 故障自愈 · 知识沉淀</p></div>',
                unsafe_allow_html=True,
            )
        with _ecol2:
            st.markdown(
                '<div class="eng-card"><h4>🎯 Plan 模式：让执行安全可控</h4>'
                '<ul><li>计划控制 (Controller) — 显式状态机管理</li>'
                '<li>智能生成 (Generator) — LLM 自动实例化方案</li>'
                '<li>断点续跑 (Checkpoint) — 失败自动回滚</li>'
                '<li>安全白名单 (Whitelist) — 操作留痕可溯</li></ul>'
                '<p class="eng-tag">状态机管控 · 人机协同 · 合规闭环 · 断点保护</p></div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ⑦ 能力延展 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("∞ 无限延展的能力边界")
        _exts = [
            ("Python · Shell 引擎",
             "完整的 Python/Shell 运行环境，复杂数据分析、可视化与机器学习任务即写即用"),
            ("IMA 智能知识库",
             "无缝接入腾讯 IMA OpenAPI，企业私有知识库转化为 AI 的专属记忆"),
            ("MCP 工具生态接入",
             "内置 MCP 客户端能力，魔塔社区等远端工具无缝集成，零代码扩展新能力"),
        ]
        _eg = "".join(f'<div class="ext-card"><b>{e[0]}</b><span>{e[1]}</span></div>' for e in _exts)
        st.markdown(f'<div class="ext-grid">{_eg}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ⑨ 三步获取并激活 ──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("🚀 三步获取并激活")
        st.markdown(
            '<p class="lead">无需注册账号，三步即可完成授权。</p>',
            unsafe_allow_html=True,
        )
        _steps = [
            ("①", "复制机器码", "打开软件「关于 / 授权」，复制本机机器码。"),
            ("②", "申请注册码", "在「注册码申请」页填入邮箱与机器码，立即生成。"),
            ("③", "粘贴激活", "将注册码填回软件授权窗口，完成激活。"),
        ]
        _sh = "".join(
            f'<div class="feat"><div class="ico">{s[0]}</div><b>{s[1]}</b><span>{s[2]}</span></div>'
            for s in _steps
        )
        st.markdown(f'<div class="step-grid">{_sh}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── ⑩ 安装包下载（默认折叠）──
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        section_title("⬇️ 安装包下载")
        st.markdown(
            '<p class="lead">本程序通过网盘分发。点击下方按钮展开，即可获取网盘下载地址。</p>',
            unsafe_allow_html=True,
        )
        with st.expander("📦 点击获取安装包下载", expanded=False):
            render_netdisk_rich(config.get_netdisk_url() or "")
        st.markdown("</div>", unsafe_allow_html=True)


# ============================ 软件使用说明书 ============================
def page_manual() -> None:
    hero("📖 软件使用说明书", "按功能章节浏览，逐层展开查看说明与视频教程")

    chapters = db.get_chapters()
    if not chapters:
        st.info("使用说明书内容正在整理中，敬请期待。")
        return

    # 章节 → 功能项，嵌套聚类展示
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        for ch in chapters:
            with st.expander(f"📂 {ch['name']}", expanded=False):
                items = db.get_items_by_chapter(ch["id"])
                if not items:
                    st.markdown(
                        '<p class="manual-tip">该章节暂未录入功能项。</p>',
                        unsafe_allow_html=True,
                    )
                    continue
                for it in items:
                    with st.expander(f"▸ {it['name']}", expanded=False):
                        desc = it.get("description") or ""
                        if desc:
                            # 转义用户输入，避免存储型 XSS（仅保留换行）
                            safe_desc = html.escape(desc).replace("\n", "<br>")
                            st.markdown(
                                f'<div class="manual-desc">{safe_desc}</div>',
                                unsafe_allow_html=True,
                            )
                        video = it.get("video_url") or ""
                        if video and _safe_url(video):
                            st.link_button("▶ 观看视频教程", video, use_container_width=False)
                        elif video:
                            st.caption("（视频链接地址异常，已隐藏）")
                        else:
                            st.caption("（暂无视频链接）")
        st.markdown("</div>", unsafe_allow_html=True)


# ============================ 功能更新 ============================
def page_updates() -> None:
    hero("📢 功能更新", "按更新章节浏览，逐层展开查看更新说明与视频教程")

    chapters = db.get_update_chapters()
    if not chapters:
        st.info("功能更新内容正在整理中，敬请期待。")
        return

    # 章节 → 功能项，嵌套聚类展示（与说明书一致）
    with st.container():
        st.markdown('<div class="sec">', unsafe_allow_html=True)
        for ch in chapters:
            with st.expander(f"📢 {ch['name']}", expanded=False):
                items = db.get_update_items_by_chapter(ch["id"])
                if not items:
                    st.markdown(
                        '<p class="manual-tip">该章节暂未录入功能项。</p>',
                        unsafe_allow_html=True,
                    )
                    continue
                for it in items:
                    with st.expander(f"▸ {it['name']}", expanded=False):
                        desc = it.get("description") or ""
                        if desc:
                            # 转义用户输入，避免存储型 XSS（仅保留换行）
                            safe_desc = html.escape(desc).replace("\n", "<br>")
                            st.markdown(
                                f'<div class="manual-desc">{safe_desc}</div>',
                                unsafe_allow_html=True,
                            )
                        video = it.get("video_url") or ""
                        if video and _safe_url(video):
                            st.link_button("▶ 观看视频教程", video, use_container_width=False)
                        elif video:
                            st.caption("（视频链接地址异常，已隐藏）")
                        else:
                            st.caption("（暂无视频链接）")
        st.markdown("</div>", unsafe_allow_html=True)


# ============================ 注册码申请 ============================
def page_apply() -> None:
    hero(
        "🎫 注册码申请",
        "无需注册，填写信息即可立即生成注册码（直接在本页展示，无需等待邮件）",
    )

    # 申请表单卡片（功能聚类：所有申请字段归集到一个卡片内，控件对齐）
    with st.container():
        st.markdown('<div class="form-card">', unsafe_allow_html=True)
        section_title("🔑 申请注册码")
        st.caption(
            "无需注册账号；仅「邮箱」与「机器码」为必填项。"
            "注册码生成后直接在本页展示；站长会收到一封申请通知邮件（不发给申请人）。"
        )
        st.markdown("<br>", unsafe_allow_html=True)

        # 反垃圾 honeypot：正常用户不可见、不会填；机器人填了则忽略本次申请
        st.markdown(
            '<style>input[aria-label="网址（请勿填写）"]'
            '{position:absolute;left:-9999px;height:0;width:0;opacity:0;}</style>',
            unsafe_allow_html=True,
        )
        _hp = st.text_input("网址（请勿填写）", key="hp_website", label_visibility="collapsed")

        # 必填信息：两列对齐
        col1, col2 = st.columns(2)
        with col1:
            email = st.text_input("邮箱 *", placeholder="用于核对注册码", key="email_input")
        with col2:
            machine_code = st.text_input(
                "机器码 *", placeholder="在软件「关于 / 授权」中复制本机机器码",
                key="mc_input",
            )

        # 授权期限（下拉选择）
        duration_options = list(ac.DURATION_OPTIONS.keys())
        duration = st.selectbox(
            "授权期限 *",
            duration_options,
            index=3,
            key="duration_sel",
        )
        months = ac.DURATION_OPTIONS[duration]
        expiry_preview = ac.format_expiry_date(ac.calculate_expiry_date(months))
        # 选择期限后，在「输入框」中实时显示所选期限与到期日。
        # 带 key 的 text_input 会优先读取 session_state 中已有的值；因此必须
        # 在渲染前把最新回显写回 session_state，否则切换下拉框时输入框不更新。
        st.session_state["duration_echo"] = f"{duration}（有效期至 {expiry_preview}）"
        st.text_input(
            "已选授权期限（实时回显）",
            value=st.session_state["duration_echo"],
            disabled=True,
            key="duration_echo",
            help="选择上方下拉框后，此处会立即显示所选期限与到期日。",
        )

        # 申请按钮（整宽，分组在下方）
        if st.button("🚀 申请注册码", type="primary", use_container_width=True, key="apply_btn"):
            # 反垃圾 honeypot：被机器人填了则判定为垃圾，不生成注册码
            if _hp and _hp.strip():
                st.warning("检测到异常提交，已忽略。")
            else:
                try:
                    result = process_application(email, machine_code, months)
                    result["machine_code"] = (machine_code or "").strip()
                    result["duration_label"] = duration
                    st.session_state["app_result"] = result
                    # 申请成功 → 向站长通知邮箱发送格式化邮件（失败静默，不影响展示）
                    try:
                        notify.send_application_email(
                            applicant_email=email,
                            machine_code=result["machine_code"],
                            duration_label=duration,
                            expiry_fmt=result["expiry_fmt"],
                            auth_code=result["enc"],
                        )
                    except Exception:
                        pass
                    st.rerun()
                except ApplicationError as e:
                    st.error(str(e))

        # 弹窗式卡片展示注册码与相关信息
        res = st.session_state.get("app_result")
        if res:
            st.markdown('<div class="auth-card">', unsafe_allow_html=True)
            st.markdown('<div class="auth-badge">✅</div>', unsafe_allow_html=True)
            st.markdown(
                '<h3 class="auth-title">注册码已生成</h3>', unsafe_allow_html=True
            )
            st.markdown(
                '<p class="auth-sub">请将下方注册码复制并填入软件的授权窗口。</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="auth-info">'
                f'<div><span>机器码</span><b>{html.escape(res["machine_code"])}</b></div>'
                f'<div><span>授权期限</span><b>{html.escape(str(res["duration_label"]))}</b></div>'
                f'<div><span>到期日</span><b>{html.escape(str(res["expiry_fmt"]))}</b></div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="auth-code-label">注册码</div>', unsafe_allow_html=True
            )
            st.code(res["enc"], language="text")
            st.download_button(
                "💾 下载注册码 (.txt)",
                data=res["enc"].encode("utf-8"),
                file_name=res["fname"],
                mime="text/plain",
                use_container_width=True,
            )
            if st.button("🔄 重新申请 / 关闭", use_container_width=True, key="close_card"):
                del st.session_state["app_result"]
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)


# ============================ 左侧导航（自定义按钮）============================
# 用可控按钮实现「首页」连点 5 次开后台；同时标题保持纯展示。
with st.sidebar:
    st.markdown(
        f'<div style="font-weight:800;font-size:18px;color:{config.PRIMARY};'
        f'padding:4px 2px 10px;">{config.SITE_NAME}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    if st.button("🏠 首页", key="nav_home", use_container_width=True):
        st.session_state["current_page"] = "home"
        st.rerun()

    if st.button("📖 软件使用说明书", key="nav_manual", use_container_width=True):
        st.session_state["current_page"] = "manual"
        st.rerun()

    if st.button("📢 功能更新", key="nav_updates", use_container_width=True):
        st.session_state["current_page"] = "updates"
        st.rerun()

    if st.button("🎫 注册码申请", key="nav_apply", use_container_width=True):
        st.session_state["current_page"] = "apply"
        st.rerun()


# ============================ 页面路由 ============================
page = st.session_state.get("current_page", "home")
if page == "manual":
    page_manual()
elif page == "updates":
    page_updates()
elif page == "apply":
    page_apply()
else:
    page_home()
