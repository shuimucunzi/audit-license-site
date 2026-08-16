# -*- coding: utf-8 -*-
"""数据持久化（JSON 文件，前后台共享）。

设计要点（前后台分离架构）：
  - 「内容」数据（使用说明书 / 功能更新）存放在仓库内的 data/content/ 目录，
    随 Git 提交；前台（部署到 Streamlit Cloud）直接读取，容器重建不丢。
  - 「敏感」数据（授权码密钥 / 网盘地址 / 后台登录密码）由本地「后台编辑器」
    写入 data/ 下、被 .gitignore 忽略的 JSON 文件：本地持久、不进仓库。
    - 前台在本地运行时读这些本地 JSON；部署到云端时读 Streamlit Secrets
      （读取开关见 lib/config.py 的 _json_or_secret）。即「本地 JSON / 云端 Secrets」。
  - 邮件通知 SMTP 配置属于纯服务端敏感配置，仅从 Streamlit Secrets（NOTIFY_*）
    读取，**不落本地 JSON 文件**（见 lib/config.get_notify_config + lib/notify.py）。
    申请成功时向前台配置的「通知邮箱」发送格式化邮件，不在仓库内持久任何申请明细，
    也不维护累计计数。

文件清单：
  data/content/manual.json   使用说明书（章节→功能项，嵌套结构）
  data/content/updates.json  功能更新（同结构）
  data/netdisk.json          网盘下载地址（本地，gitignored）
  data/auth_keys.json        授权码密钥（本地，gitignored）
  data/admin_auth.json       后台登录密码哈希（本地，gitignored）

⚠️ 安全：授权码算法/密钥只在 lib/auth_core.py 服务端运行，不在此文件。
"""

import hashlib
import hmac
import json
import os

from lib import config

# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA = os.path.join(_ROOT, "data")
_CONTENT = os.path.join(_DATA, "content")

# 内容（随仓库提交）
MANUAL_PATH = os.path.join(_CONTENT, "manual.json")
UPDATES_PATH = os.path.join(_CONTENT, "updates.json")

# 敏感（本地，gitignored，云端走 Secrets）
NETDISK_PATH = os.path.join(_DATA, "netdisk.json")
AUTH_KEYS_PATH = os.path.join(_DATA, "auth_keys.json")
ADMIN_AUTH_PATH = os.path.join(_DATA, "admin_auth.json")


# ---------------------------------------------------------------------------
# 通用 JSON 读写（原子写，避免半截文件）
# ---------------------------------------------------------------------------
def _read_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _max_id_in_book(book: dict) -> int:
    """返回章节与功能项中所有 id 的最大值（用于自增主键）。"""
    mx = 0
    for c in book.get("chapters", []):
        mx = max(mx, int(c.get("id", 0)))
        for i in c.get("items", []):
            mx = max(mx, int(i.get("id", 0)))
    return mx


# ---------------------------------------------------------------------------
# 内容书（manual / updates 共用逻辑）
# ---------------------------------------------------------------------------
def _load_book(path: str) -> dict:
    return _read_json(path, {"chapters": []})


def _flatten_chapters(book: dict) -> list[dict]:
    return [
        {"id": c["id"], "name": c["name"], "sort": c.get("sort", 0)}
        for c in sorted(book.get("chapters", []), key=lambda c: (c.get("sort", 0), c["id"]))
    ]


def _flatten_items(book: dict, chapter_id: int) -> list[dict]:
    for c in book.get("chapters", []):
        if c["id"] == chapter_id:
            return [
                {
                    "id": i["id"], "chapter_id": chapter_id, "name": i["name"],
                    "description": i.get("description", ""), "video_url": i.get("video_url", ""),
                    "sort": i.get("sort", 0),
                }
                for i in sorted(c.get("items", []), key=lambda i: (i.get("sort", 0), i["id"]))
            ]
    return []


def _book_add_chapter(path: str, name: str) -> int:
    book = _load_book(path)
    name = (name or "").strip()
    new_id = _max_id_in_book(book) + 1
    book.setdefault("chapters", []).append(
        {"id": new_id, "name": name, "sort": len(book["chapters"]) + 1, "items": []}
    )
    _write_json(path, book)
    return new_id


def _book_chapter_exists(path: str, name: str) -> bool:
    name = (name or "").strip()
    return any(c["name"] == name for c in _load_book(path).get("chapters", []))


def _book_delete_chapter(path: str, chapter_id: int) -> None:
    book = _load_book(path)
    book["chapters"] = [c for c in book.get("chapters", []) if c["id"] != chapter_id]
    _write_json(path, book)


def _book_add_item(path: str, chapter_id: int, name: str, description: str, video_url: str) -> int | None:
    book = _load_book(path)
    ch = next((c for c in book.get("chapters", []) if c["id"] == chapter_id), None)
    if ch is None:
        return None
    name = (name or "").strip()
    new_id = _max_id_in_book(book) + 1
    ch.setdefault("items", []).append(
        {
            "id": new_id, "name": name, "description": description or "",
            "video_url": video_url or "", "sort": len(ch["items"]) + 1,
        }
    )
    _write_json(path, book)
    return new_id


def _book_update_item(path: str, item_id: int, name: str, description: str, video_url: str) -> None:
    book = _load_book(path)
    for c in book.get("chapters", []):
        for i in c.get("items", []):
            if i["id"] == item_id:
                i["name"] = (name or "").strip()
                i["description"] = description or ""
                i["video_url"] = video_url or ""
                _write_json(path, book)
                return


def _book_get_item(path: str, item_id: int) -> dict | None:
    book = _load_book(path)
    for c in book.get("chapters", []):
        for i in c.get("items", []):
            if i["id"] == item_id:
                return {
                    "id": i["id"], "chapter_id": c["id"], "name": i["name"],
                    "description": i.get("description", ""), "video_url": i.get("video_url", ""),
                    "sort": i.get("sort", 0),
                }
    return None


def _book_delete_item(path: str, item_id: int) -> None:
    book = _load_book(path)
    for c in book.get("chapters", []):
        before = len(c.get("items", []))
        c["items"] = [i for i in c.get("items", []) if i["id"] != item_id]
        if len(c.get("items", [])) != before:
            _write_json(path, book)
            return


# ---------------------------------------------------------------------------
# 密码哈希（纯函数；存储见 get_admin_hash / set_admin_hash）
# ---------------------------------------------------------------------------
def hash_password(pw: str) -> str:
    """对密码做 PBKDF2-HMAC-SHA256 + 随机 salt 哈希（防彩虹表 / 弱口令爆破）。"""
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000)
    return f"pbkdf2${salt.hex()}${dk.hex()}"


def verify_password(pw: str, stored: str | None) -> bool:
    """安全比对密码与哈希（恒定时间，兼容旧版无盐 SHA-256）。"""
    if not stored:
        return False
    try:
        algo, salt_hex, dk_hex = stored.split("$")
    except ValueError:
        return hmac.compare_digest(stored, hashlib.sha256(pw.encode("utf-8")).hexdigest())
    if algo != "pbkdf2":
        return False
    new_dk = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt_hex), 100_000)
    return hmac.compare_digest(new_dk.hex(), dk_hex)


# ---------------------------------------------------------------------------
# 初始化
# ---------------------------------------------------------------------------
def init_db() -> None:
    """确保内容 JSON 存在（仅当缺失时创建，绝不覆盖既有内容）。

    写入采用原子写；云端临时文件系统异常时静默跳过，不阻断启动。
    """
    if not os.path.exists(MANUAL_PATH):
        _write_json(MANUAL_PATH, {"chapters": []})
    if not os.path.exists(UPDATES_PATH):
        _write_json(UPDATES_PATH, {"chapters": []})


# ---------------------------------------------------------------------------
# 网盘地址（本地 JSON；前台读取走 config.get_netdisk_url 开关）
# ---------------------------------------------------------------------------
def get_netdisk() -> str:
    return _read_json(NETDISK_PATH, {}).get("netdisk_url", "") or ""


def set_netdisk(url: str) -> bool:
    _write_json(NETDISK_PATH, {"netdisk_url": url or ""})
    return True


# ---------------------------------------------------------------------------
# 授权码密钥（本地 JSON；前台读取走 config.get_auth_keys 开关）
# ---------------------------------------------------------------------------
def get_auth_keys_raw() -> dict:
    """返回本地 auth_keys.json 全文（后台编辑用，前台勿用）。"""
    return _read_json(AUTH_KEYS_PATH, {})


def set_auth_keys(encryption_key: str, personale_key: str, encrypt_key: str) -> bool:
    _write_json(AUTH_KEYS_PATH, {
        "encryption_key": encryption_key or "",
        "personale_key": personale_key or "",
        "encrypt_key": encrypt_key or "",
    })
    return True


# ---------------------------------------------------------------------------
# 后台登录密码（本地 JSON，哈希存储）
# ---------------------------------------------------------------------------
def get_admin_hash() -> str | None:
    return _read_json(ADMIN_AUTH_PATH, {}).get("password_hash") or None


def set_admin_hash(hash_str: str) -> bool:
    _write_json(ADMIN_AUTH_PATH, {"password_hash": hash_str})
    return True


# ---------------------------------------------------------------------------
# 使用说明书 —— 章节
# ---------------------------------------------------------------------------
def add_chapter(name: str) -> bool:
    _book_add_chapter(MANUAL_PATH, name)
    return True


def get_chapters() -> list[dict]:
    return _flatten_chapters(_load_book(MANUAL_PATH))


def chapter_exists(name: str) -> bool:
    return _book_chapter_exists(MANUAL_PATH, name)


def delete_chapter(chapter_id: int) -> bool:
    _book_delete_chapter(MANUAL_PATH, chapter_id)
    return True


# ---------------------------------------------------------------------------
# 使用说明书 —— 功能项
# ---------------------------------------------------------------------------
def add_item(chapter_id: int, name: str, description: str, video_url: str) -> bool:
    _book_add_item(MANUAL_PATH, chapter_id, name, description, video_url)
    return True


def update_item(item_id: int, name: str, description: str, video_url: str) -> bool:
    _book_update_item(MANUAL_PATH, item_id, name, description, video_url)
    return True


def get_items_by_chapter(chapter_id: int) -> list[dict]:
    return _flatten_items(_load_book(MANUAL_PATH), chapter_id)


def get_item(item_id: int) -> dict | None:
    return _book_get_item(MANUAL_PATH, item_id)


def delete_item(item_id: int) -> bool:
    _book_delete_item(MANUAL_PATH, item_id)
    return True


# ---------------------------------------------------------------------------
# 功能更新 —— 章节
# ---------------------------------------------------------------------------
def add_update_chapter(name: str) -> bool:
    _book_add_chapter(UPDATES_PATH, name)
    return True


def get_update_chapters() -> list[dict]:
    return _flatten_chapters(_load_book(UPDATES_PATH))


def update_chapter_exists(name: str) -> bool:
    return _book_chapter_exists(UPDATES_PATH, name)


def delete_update_chapter(chapter_id: int) -> bool:
    _book_delete_chapter(UPDATES_PATH, chapter_id)
    return True


# ---------------------------------------------------------------------------
# 功能更新 —— 功能项
# ---------------------------------------------------------------------------
def add_update_item(chapter_id: int, name: str, description: str, video_url: str) -> bool:
    _book_add_item(UPDATES_PATH, chapter_id, name, description, video_url)
    return True


def update_update_item(item_id: int, name: str, description: str, video_url: str) -> bool:
    _book_update_item(UPDATES_PATH, item_id, name, description, video_url)
    return True


def get_update_items_by_chapter(chapter_id: int) -> list[dict]:
    return _flatten_items(_load_book(UPDATES_PATH), chapter_id)


def get_update_item(item_id: int) -> dict | None:
    return _book_get_item(UPDATES_PATH, item_id)


def delete_update_item(item_id: int) -> bool:
    _book_delete_item(UPDATES_PATH, item_id)
    return True
