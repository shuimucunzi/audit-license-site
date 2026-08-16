# -*- coding: utf-8 -*-
"""申请成功后的邮件通知（仅服务端发送，失败绝不阻断授权码展示）。

设计要点：
  - 配置来源走 lib/config.get_notify_config：统一从 Streamlit Secrets(NOTIFY_*)
    读取，本地回退环境变量；不读写任何本地 JSON 文件。未配置时静默跳过，不影响申请流程。
  - 默认针对 QQ 邮箱（smtp.qq.com:465 / SSL）：`NOTIFY_SMTP_PASS` 须填**授权码**
    （非登录密码），`NOTIFY_FROM` 留空时自动等同 `NOTIFY_SMTP_USER`（QQ 要求发件账号=登录账号）。
  - 邮件发往「通知邮箱」（站长/管理员），内容是本次申请的结构化记录
    （申请人邮箱 / 机器码 / 期限 / 到期日 / 注册码）——用于在后台留痕，
    但**不落盘任何申请明细**（隐私优先，仅经邮件瞬时送达）。
  - 任何 SMTP 异常都捕获并返回 False，绝不向上抛出，保证前台注册码照常展示。
"""

import logging
import smtplib
import ssl

from email.message import EmailMessage

from lib import config

logger = logging.getLogger("notify")

_SITE_NAME = config.SITE_NAME


def _is_configured(cfg: dict) -> bool:
    """是否具备发送条件：必须有收件人 + SMTP 主机 + 账号。"""
    return bool(cfg.get("notify_to", "").strip()
                and cfg.get("smtp_host", "").strip()
                and cfg.get("smtp_user", "").strip())


def _build_message(cfg: dict, applicant_email: str, machine_code: str,
                   duration_label: str, expiry_fmt: str, auth_code: str) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = f"[{_SITE_NAME}] 收到一笔新的注册码申请"
    msg["From"] = cfg.get("notify_from") or cfg["smtp_user"]
    msg["To"] = cfg["notify_to"]
    body = (
        f"「{_SITE_NAME}」授权网站收到一笔新的注册码申请：\n\n"
        f"  申请人邮箱 ：{applicant_email}\n"
        f"  机器码     ：{machine_code}\n"
        f"  授权期限   ：{duration_label}\n"
        f"  到期日     ：{expiry_fmt}\n"
        f"  生成注册码 ：{auth_code}\n\n"
        "（此邮件由授权网站在申请成功时自动发送，仅作留痕，不在站内持久任何申请明细。）\n"
    )
    msg.set_content(body)
    return msg


def send_application_email(applicant_email: str, machine_code: str,
                           duration_label: str, expiry_fmt: str,
                           auth_code: str) -> bool:
    """申请成功后向通知邮箱发送格式化邮件。

    返回是否发送成功（未配置或发送失败均返回 False，不抛出）。
    调用方不得因本函数返回 False 而阻断注册码展示。
    """
    cfg = config.get_notify_config()
    if not _is_configured(cfg):
        logger.info("未配置邮件通知（notify_to/smtp_host/smtp_user 缺失），跳过发送。")
        return False
    try:
        msg = _build_message(cfg, applicant_email, machine_code,
                             duration_label, expiry_fmt, auth_code)
        host = cfg["smtp_host"].strip()
        port = int(cfg.get("smtp_port") or 465)
        user = cfg["smtp_user"].strip()
        pwd = cfg.get("smtp_pass") or ""
        ctx = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=ctx, timeout=15) as s:
                s.login(user, pwd)
                s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as s:
                s.starttls(context=ctx)
                s.login(user, pwd)
                s.send_message(msg)
        logger.info("申请通知邮件已发送至 %s", cfg["notify_to"])
        return True
    except Exception as e:  # noqa: BLE001 —— 邮件失败绝不影响授权码展示
        logger.warning("申请通知邮件发送失败：%s", e)
        return False


def diagnose_notify() -> tuple[bool, str]:
    """诊断邮件配置（站长本地排查用）：返回 (是否成功, 详细诊断信息)。

    与 send_application_email 不同，本函数**会返回完整异常**（含 traceback），
    用于定位「为什么申请成功却没收到邮件」。不阻断、不发送生产邮件之外的副作用。

    返回示例：
        (True,  "测试邮件已发送至 3806860342@qq.com")
        (False, "缺少必填项：NOTIFY_SMTP_PASS")
        (False, "SMTPAuthenticationError: (535, b'Authentication failed')\\n<Traceback...>")
    """
    import traceback

    cfg = config.get_notify_config()
    miss = []
    if not cfg["notify_to"].strip():
        miss.append("NOTIFY_TO（通知接收邮箱）")
    if not cfg["smtp_host"].strip():
        miss.append("NOTIFY_SMTP_HOST（SMTP 服务器）")
    if not cfg["smtp_user"].strip():
        miss.append("NOTIFY_SMTP_USER（SMTP 账号）")
    if not cfg["smtp_pass"].strip():
        miss.append("NOTIFY_SMTP_PASS（SMTP 授权码）")
    if miss:
        return False, "缺少必填项：" + "、".join(miss)

    try:
        msg = _build_message(cfg, "test@example.com", "TEST-MC-0001",
                             "1个月", "测试", "TESTCODE-DEMO")
        host = cfg["smtp_host"].strip()
        port = int(cfg.get("smtp_port") or 465)
        user = cfg["smtp_user"].strip()
        pwd = cfg.get("smtp_pass") or ""
        ctx = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=ctx, timeout=15) as s:
                s.login(user, pwd)
                s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as s:
                s.starttls(context=ctx)
                s.login(user, pwd)
                s.send_message(msg)
        return True, f"测试邮件已发送至 {cfg['notify_to']}"
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {e}\n{traceback.format_exc()}"
