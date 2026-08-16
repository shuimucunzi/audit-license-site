# -*- coding: utf-8 -*-
"""
授权码核心逻辑 —— 由原 JS / VB.NET 版本精确移植到 Python。

移植目标：生成结果与移动端网页版 (授权码生成器移动端网页版) 完全一致，
从而与 VSTO / VBA 端的解码校验保持兼容。

关键算法：
  - generate_auth_code_body : 2 大写 + 2 小写 + 2 数字 + 2 特殊字符，随机打乱
  - calculate_expiry_date   : 当前日期 + N 个月，格式 yyyyMMdd（模拟 JS Date.setMonth 溢出行为）
  - encode_string           : (明文 + PERSONALE_KEY) -> UTF-8 -> XOR -> Base64（对外展示/复制的授权码）
  - encrypt_string          : 逐字符 XOR（用于 VBA 授权文件内容）
  - is_valid_auth_code_format : 校验原始授权码格式
"""

import base64
import calendar
import secrets
from datetime import datetime

# ==================== 常量（与原版严格一致，切勿改动） ====================
# ⚠️ 密钥（ENCRYPTION_KEY / PERSONALE_KEY / ENCRYPT_KEY）经「读取开关」解析：
#    云端 → Streamlit Secrets(AUTH_ENCRYPTION_KEY 等)；本地 → data/auth_keys.json；
#    二者均无则回落空字符串（云端须补 Secrets，否则注册码生成失败）。
#    源码不再内置任何密钥明文。密钥须与桌面端（VSTO/VBA）一致；
#    仅当用不同值覆盖时才算「密钥轮转」，必须同步重发桌面插件，且旧注册码将失效。
# ⚠️ 字符集（_UPPERCASE / _LOWERCASE / _DIGITS / SPECIAL_CHARS）与期限表
#    （DURATION_OPTIONS）属于「格式契约」，改动会破坏授权码兼容性，切勿改动。
import lib.config as config

# 密钥在导入时由 config 解析（读取开关：云端 Secrets / 本地 JSON），任何异常已在
# config 内安全回落默认值，保证算法始终可用、与桌面端兼容。
ENCRYPTION_KEY, PERSONALE_KEY, ENCRYPT_KEY = config.get_auth_keys()

SPECIAL_CHARS = "!@#$%^&*()_+-=[]{}|;:,.<>?~"

_KEY_NAMES = ("AUTH_ENCRYPTION_KEY", "AUTH_PERSONALE_KEY", "AUTH_ENCRYPT_KEY")


def key_override_status() -> dict:
    """只读：返回 3 个密钥是否已配置（非空，True=已配置）。

    仅用于后台展示，绝不返回密钥明文。配置来源由 config.IS_CLOUD 区分：
    本地 → data/auth_keys.json；云端 → Secrets。源码已无内置默认值，
    因此「是否配置」即「是否已填（非空）」。
    """
    cur = (ENCRYPTION_KEY, PERSONALE_KEY, ENCRYPT_KEY)
    return {name: bool(cur[i].strip()) for i, name in enumerate(_KEY_NAMES)}

_UPPERCASE = "GBWRQNTKYIZSPXV"
_LOWERCASE = "nqoakvzyswmhrcx"
_DIGITS = "067189"

# 授权期限选项（文本 -> 月数）
DURATION_OPTIONS = {
    "1个月": 1,
    "3个月": 3,
    "6个月": 6,
    "12个月": 12,
}

_KEY_BYTES = ENCRYPTION_KEY.encode("utf-8")


# ---------------------------------------------------------------------------
# 授权码主体：2 大写 + 2 小写 + 2 数字 + 2 特殊字符，打乱
# ---------------------------------------------------------------------------
def generate_auth_code_body() -> str:
    chars = [
        secrets.choice(_UPPERCASE),
        secrets.choice(_UPPERCASE),
        secrets.choice(_LOWERCASE),
        secrets.choice(_LOWERCASE),
        secrets.choice(_DIGITS),
        secrets.choice(_DIGITS),
        secrets.choice(SPECIAL_CHARS),
        secrets.choice(SPECIAL_CHARS),
    ]
    # Fisher-Yates 打乱（等价于原 JS 实现）
    for i in range(len(chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)


# ---------------------------------------------------------------------------
# 到期日计算：模拟 JS 的 Date.setMonth 溢出行为
#   例如 1月31日 + 1月 -> 3月 x 日（因 2 月天数不足会向后溢出）
# ---------------------------------------------------------------------------
def _js_add_months(dt: datetime, months: int) -> datetime:
    total = (dt.month - 1) + months
    year = dt.year + total // 12
    month = total % 12 + 1
    day = dt.day
    days_in_month = calendar.monthrange(year, month)[1]
    if day <= days_in_month:
        return dt.replace(year=year, month=month, day=day)
    # 溢出到下个月
    overflow = day - days_in_month
    total2 = (month - 1) + 1
    year2 = year + total2 // 12
    month2 = total2 % 12 + 1
    return dt.replace(year=year2, month=month2, day=overflow)


def calculate_expiry_date(duration_months: int, base: datetime | None = None) -> str:
    now = base or datetime.now()
    expiry = _js_add_months(now, duration_months)
    return f"{expiry.year:04d}{expiry.month:02d}{expiry.day:02d}"


# ---------------------------------------------------------------------------
# 生成完整原始授权码：机器码 + 8 位验证码 + 8 位到期日(yyyyMMdd)
# ---------------------------------------------------------------------------
def generate_full_auth_code(machine_code: str, duration_months: int,
                            base: datetime | None = None) -> str:
    if not machine_code:
        return ""
    body = generate_auth_code_body()
    expiry = calculate_expiry_date(duration_months, base=base)
    return machine_code + body + expiry


# ---------------------------------------------------------------------------
# XOR + Base64 编码（对外展示/复制/交付给客户的授权码）
# ---------------------------------------------------------------------------
def _xor_crypt(data: bytes) -> bytes:
    return bytes(b ^ _KEY_BYTES[i % len(_KEY_BYTES)] for i, b in enumerate(data))


def encode_string(text: str) -> str:
    if not text:
        return ""
    combined = text + PERSONALE_KEY
    data = combined.encode("utf-8")
    encrypted = _xor_crypt(data)
    return base64.b64encode(encrypted).decode("ascii")


# ---------------------------------------------------------------------------
# 逐字符 XOR 加密（用于 VBA 授权文件内容）
# ---------------------------------------------------------------------------
def encrypt_string(text: str, key: str = ENCRYPT_KEY) -> str:
    if not text:
        return ""
    key_len = len(key)
    return "".join(
        chr(ord(c) ^ ord(key[i % key_len])) for i, c in enumerate(text)
    )


# ---------------------------------------------------------------------------
# 校验原始授权码格式
# ---------------------------------------------------------------------------
def is_valid_auth_code_format(auth_code: str, machine_code: str) -> bool:
    if len(auth_code) != len(machine_code) + 16:
        return False
    if not auth_code.startswith(machine_code):
        return False

    body = auth_code[len(machine_code):len(machine_code) + 8]
    upper = lower = digit = special = 0
    for c in body:
        if "A" <= c <= "Z":
            upper += 1
        elif "a" <= c <= "z":
            lower += 1
        elif "0" <= c <= "9":
            digit += 1
        elif c in SPECIAL_CHARS:
            special += 1
        else:
            return False
    if not (upper == 2 and lower == 2 and digit == 2 and special == 2):
        return False

    expiry = auth_code[len(machine_code) + 8:len(machine_code) + 16]
    if len(expiry) != 8 or not expiry.isdigit():
        return False
    try:
        year = int(expiry[0:4])
        month = int(expiry[4:6])
        day = int(expiry[6:8])
        datetime(year, month, day)  # 校验日期有效性
        if year < 2000 or year > 2100:
            return False
    except ValueError:
        return False
    return True


# ---------------------------------------------------------------------------
# 辅助：提取 / 格式化到期日
# ---------------------------------------------------------------------------
def extract_expiry_date(auth_code: str, machine_code: str) -> str:
    if len(auth_code) >= len(machine_code) + 16:
        return auth_code[len(machine_code) + 8:len(machine_code) + 16]
    return ""


def format_expiry_date(expiry_str: str) -> str:
    if len(expiry_str) == 8:
        return f"{expiry_str[0:4]}年{expiry_str[4:6]}月{expiry_str[6:8]}日"
    return expiry_str


def build_vba_file_content(machine_code: str, raw_auth_code: str,
                           encoded_auth_code: str) -> str:
    """生成保存到文件的授权记录文本（含用于 VBA 的加密内容）。"""
    now = datetime.now()
    expiry_str = extract_expiry_date(raw_auth_code, machine_code)
    formatted = format_expiry_date(expiry_str)
    lines = [
        "授权码生成记录",
        "=" * 52,
        f"生成时间: {now:%Y-%m-%d %H:%M:%S}",
        f"机器码: {machine_code}",
        f"原始授权码: {raw_auth_code}",
        f"授权码(交付客户): {encoded_auth_code}",
        f"验证部分: {raw_auth_code[len(machine_code):len(machine_code) + 8]}",
        f"到期日: {formatted}",
        "",
        "加密后内容（用于VBA授权文件）:",
        encrypt_string(raw_auth_code, ENCRYPT_KEY),
    ]
    return "\n".join(lines)
