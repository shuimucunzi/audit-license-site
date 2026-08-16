# -*- coding: utf-8 -*-
"""处理注册码申请：校验 -> 生成 -> 入库。供申请页调用，便于独立测试。

⚠️ 安全：授权码生成算法（lib/auth_core）**只在此服务器端执行**，
结果字符串（注册码）生成后才下发到前端；前端页面 / 浏览器中
不存在算法与密钥，无法获取或逆向分析。

⚠️ 隐私：申请表单仅收集「邮箱 + 机器码 + 期限」，不收集任何个人信息。
"""

import re

from lib import auth_core as ac
from lib import db


class ApplicationError(Exception):
    """申请信息不合法或生成失败。"""


# 必填项：仅邮箱与机器码；不收集姓名 / 单位等个人信息。
REQUIRED_FIELDS = {
    "email": "邮箱",
    "machine_code": "机器码",
}

# 邮箱格式（简单而稳妥的 RFC 风格校验，仅前端友好提示，不替代服务端校验）
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def process_application(email: str, machine_code: str,
                        duration_months: int) -> dict:
    """校验必填项 -> 生成注册码 -> 入库，返回用于展示的结果字典。

    返回结构：{"enc": 对外注册码, "expiry_fmt": 到期日(中文),
              "fname": 下载文件名}
    """
    db.init_db()

    values = {
        "email": (email or "").strip(),
        "machine_code": (machine_code or "").strip(),
    }
    missing = [label for key, label in REQUIRED_FIELDS.items() if not values[key]]
    if missing:
        raise ApplicationError("请填写必填项：" + "、".join(missing))

    if not _EMAIL_RE.match(values["email"]):
        raise ApplicationError("邮箱格式不正确，请检查后重试。")

    mc = values["machine_code"]
    raw = ac.generate_full_auth_code(mc, duration_months)
    if not ac.is_valid_auth_code_format(raw, mc):
        raise ApplicationError("注册码生成校验失败，请重试。")

    enc = ac.encode_string(raw)
    expiry_raw = ac.extract_expiry_date(raw, mc)
    expiry_fmt = ac.format_expiry_date(expiry_raw)

    # 不持久任何申请明细（隐私优先：不落盘邮箱/机器码/授权码）；
    # 申请成功后的邮件通知在页面层（app.py）调用 lib/notify，失败不影响展示。
    return {
        "enc": enc,
        "expiry_fmt": expiry_fmt,
        "fname": f"注册码_{mc[:10]}.txt",
    }
