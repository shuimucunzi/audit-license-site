# -*- coding: utf-8 -*-
"""站点配置（展示层 + 读取开关 + 后台入口令牌）。

⚠️ 安全红线：本文件**不含任何授权码算法**。授权码生成逻辑只在服务器端
（lib/auth_core.py）运行，浏览器永远拿不到。

⚠️ 隐私红线：本文件**不含任何个人信息**（姓名 / 事务所 / 电话 / 微信等）。

读取开关（前后台分离核心）：
  本地运行（IS_CLOUD=False）→ 读本地 JSON 文件（由后台编辑器写入）
  云端运行（IS_CLOUD=True） → 读 Streamlit Cloud Secrets
敏感项（授权码密钥 / 网盘地址）走此开关；邮件通知 SMTP 为纯服务端敏感配置，
仅从 Streamlit Secrets（本地回退环境变量）读取，不落本地 JSON 文件。
非敏感内容（说明书/更新）始终读仓库 JSON。
"""

import json
import os

# 项目根目录（lib/ 的上一级）
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _secret(key: str, default: str) -> str:
    """读取配置项：优先 Streamlit Cloud Secrets，回落到环境变量。

    Streamlit Community Cloud 的 Secrets（secrets.toml）不会自动注入为
    环境变量，因此部署到云端时只能通过 st.secrets 读取，配置才能持久生效。
    本地 / 容器环境则回退到 os.environ。任何异常都安全回落默认值。
    """
    try:
        import streamlit as st
        secrets = getattr(st, "secrets", None)
        if secrets is not None and key in secrets:
            return secrets[key]
    except Exception:
        pass
    return os.environ.get(key, default)


# ===================== 授权码密钥（不硬编码任何默认值） =====================
# ⚠️ 源码不再内置任何密钥明文。密钥来源：
#    云端 → Streamlit Secrets（AUTH_ENCRYPTION_KEY 等，必填）；
#    本地 → data/auth_keys.json（gitignored，由后台编辑器写入）；
#    二者均无则回落空字符串（此时云端注册码生成会失败，需补 Secrets）。
#   密钥须与桌面 VSTO/VBA 插件一致；一旦用不同值覆盖即「密钥轮转」，须同步重发插件。


def _json_or_secret(json_rel: str, json_key: str, secret_name: str, default: str) -> str:
    """读取开关：云端读 Secrets，本地读本地 JSON 文件。

    本地模式读取 ``data/<json_rel>`` 中的 ``json_key``；文件缺失 / 解析失败时
    安全回落 ``default``。任何异常都不抛出，保证前台启动不受影响。
    """
    if IS_CLOUD:
        return _secret(secret_name, default)
    path = os.path.join(_ROOT, json_rel)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get(json_key, default)
    except Exception:
        return default


def get_auth_keys() -> tuple[str, str, str]:
    """返回 (encryption_key, personale_key, encrypt_key)。

    云端 → Secrets(AUTH_ENCRYPTION_KEY 等)；本地 → data/auth_keys.json；
    二者均无则回落空字符串（云端必须配置 Secrets，否则注册码生成失败）。
    源码不含任何内置默认密钥。
    """
    return (
        _json_or_secret("data/auth_keys.json", "encryption_key", "AUTH_ENCRYPTION_KEY", ""),
        _json_or_secret("data/auth_keys.json", "personale_key", "AUTH_PERSONALE_KEY", ""),
        _json_or_secret("data/auth_keys.json", "encrypt_key", "AUTH_ENCRYPT_KEY", ""),
    )


def get_netdisk_url() -> str:
    """返回网盘下载地址：云端 → Secrets(SOFTWARE_DOWNLOAD_URL)；本地 → data/netdisk.json。"""
    return _json_or_secret("data/netdisk.json", "netdisk_url", "SOFTWARE_DOWNLOAD_URL", "")


def get_notify_config() -> dict:
    """返回邮件通知 SMTP 配置（端口为 int）。

    仅从 Streamlit Secrets（NOTIFY_*）读取，本地回退到环境变量；**不读写任何
    本地 JSON 文件**。邮件配置属于纯服务端敏感配置，统一在 Streamlit Cloud
    Secrets 中维护，避免以明文文件形式落在磁盘 / 仓库。未配置时字段为空字符串，
    前台不会发送邮件（静默跳过）。

    默认值针对 QQ 邮箱（发件邮箱使用 QQ 邮箱）：SMTP 主机 `smtp.qq.com`、端口 465(SSL)。
    """
    return {
        "smtp_host": _secret("NOTIFY_SMTP_HOST", "smtp.qq.com"),
        "smtp_port": int(_secret("NOTIFY_SMTP_PORT", "465") or 465),
        "smtp_user": _secret("NOTIFY_SMTP_USER", ""),
        "smtp_pass": _secret("NOTIFY_SMTP_PASS", ""),
        "notify_from": _secret("NOTIFY_FROM", ""),
        "notify_to": _secret("NOTIFY_TO", ""),
    }


# ===================== 启动自检（缺参即显示）=====================
# 检查「已解析后的实际生效值」：本地 → data/*.json；云端 → Secrets。两者通用，
# 因此在本地和云端都能正确判断「站点是否可正常工作」。仅当缺失时由前台页面渲染
# 告警；配置齐全则不显示任何内容，不打扰正常使用。
REQUIRED_PARAM_LABELS = {
    "AUTH_ENCRYPTION_KEY": "授权码密钥1",
    "AUTH_PERSONALE_KEY": "授权码密钥2",
    "AUTH_ENCRYPT_KEY": "授权码密钥3",
    "SOFTWARE_DOWNLOAD_URL": "网盘下载地址",
}

NOTIFY_PARAM_LABELS = {
    "NOTIFY_TO": "通知接收邮箱",
    "NOTIFY_SMTP_HOST": "SMTP 服务器",
    "NOTIFY_SMTP_USER": "SMTP 账号",
    "NOTIFY_SMTP_PASS": "SMTP 授权码",
}


def check_required_config() -> list[str]:
    """返回缺失的必填参数名（基于实际生效的解析值）。空列表=配置完整。

    必填项 = 3 个授权码密钥 + 网盘下载地址。任意缺失都会导致核心功能不可用
    （注册码生成失败 / 首页下载链接空白）。
    """
    missing = []
    enc, per, encr = get_auth_keys()
    if not enc.strip():
        missing.append("AUTH_ENCRYPTION_KEY")
    if not per.strip():
        missing.append("AUTH_PERSONALE_KEY")
    if not encr.strip():
        missing.append("AUTH_ENCRYPT_KEY")
    if not get_netdisk_url().strip():
        missing.append("SOFTWARE_DOWNLOAD_URL")
    return missing


def check_notify_config() -> list[str]:
    """返回缺失的邮件通知必填项（NOTIFY_*）。空列表=邮件可发送。

    仅检查 4 个关键项（收件人 / SMTP 主机 / 账号 / 授权码）；端口有默认 465、
    发件人可自动等同账号，故不计为缺失。
    """
    cfg = get_notify_config()
    miss = []
    if not cfg["notify_to"].strip():
        miss.append("NOTIFY_TO")
    if not cfg["smtp_host"].strip():
        miss.append("NOTIFY_SMTP_HOST")
    if not cfg["smtp_user"].strip():
        miss.append("NOTIFY_SMTP_USER")
    if not cfg["smtp_pass"].strip():
        miss.append("NOTIFY_SMTP_PASS")
    return miss


# ===================== 部署环境检测 =====================
# Streamlit Community Cloud 会注入环境变量 STREAMLIT_CLOUD=true；
# 也可在 Secrets 中设置 DEPLOY_ENV=cloud 强制云端模式（用于本地临时验证 Secrets 路径）。
# 兜底：若 Streamlit Secrets 中存在任一专属密钥，也强制云端模式——
#   即使 STREAMLIT_CLOUD 环境变量缺失也不会把云端误判为本地，导致网盘链接空白。
#   （本地若用 .streamlit/secrets.toml 配置这些密钥做测试，同样会被判为云端，符合预期。）
def _cloud_by_secrets() -> bool:
    try:
        import streamlit as st
        secrets = getattr(st, "secrets", None)
        if secrets is None:
            return False
        return any(
            k in secrets
            for k in ("AUTH_ENCRYPTION_KEY", "AUTH_PERSONALE_KEY",
                      "AUTH_ENCRYPT_KEY", "SOFTWARE_DOWNLOAD_URL")
        )
    except Exception:
        return False


IS_CLOUD = (
    os.environ.get("STREAMLIT_CLOUD", "") == "true"
    or _secret("DEPLOY_ENV", "") == "cloud"
    or _cloud_by_secrets()
)

# ===================== 站点信息（仅展示，无个人信息）=====================
SITE_NAME = "陈迷审记 | 鉴微"
SITE_SUBTITLE = "智能化审计作业辅助工具"
SOFTWARE_NAME = "鉴微"
SOFTWARE_VERSION = "v1.0.0"
SITE_DESC = (
    "「鉴微」是一款面向审计人员的智能化辅助工具，以 Excel（VSTO 插件）形式运行。"
    "用一句话描述需求，即可自动完成数据清洗、凭证抽凭、现金流量表编制、"
    "询证函生成等重复性工作。"
)

# ===================== 主题色板（仅展示层，与算法无关）=====================
PRIMARY = "#15324f"        # 深海军蓝（主色）
PRIMARY_DARK = "#0f2640"
ACCENT = "#2a7fb8"         # 青蓝（交互 / 强调）
GOLD = "#c9a227"           # 暖金（点缀 / 高亮）
BG = "#eef2f7"             # 页面背景
CARD = "#ffffff"           # 卡片背景
TEXT = "#1f2937"           # 正文
MUTED = "#6b7280"          # 次要文字
BORDER = "#e3e8ef"         # 描边
