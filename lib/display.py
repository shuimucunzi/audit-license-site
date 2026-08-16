# -*- coding: utf-8 -*-
"""展示层辅助：网盘地址富文本渲染。

将后台配置的网盘地址（可能是一段包含多个链接的说明文字）以「文字形式」展示：
  · 自动提取其中的 http/https 链接并高亮；
  · 点击高亮链接在新标签页跳转至解析出的网址；
  · 若某段链接无法解析（协议不被允许等），以提示框告知用户自行复制打开。

⚠️ 仅做展示，不包含任何授权码算法 / 密钥。
"""

import html
import re

import streamlit as st

# 提取 http/https 链接（排除常见中英文句末标点，避免把句号等吞进 URL）
URL_RE = re.compile(r"https?://[^\s，。、）)】\]]+")


def safe_url(url: str) -> bool:
    """仅允许 http/https，防止 javascript:/data: 等注入。"""
    return bool(url) and url.startswith(("http://", "https://"))


def render_netdisk_rich(text: str) -> None:
    """以文字形式展示网盘地址，自动高亮可点击链接，解析失败给出提示。"""
    if not text or not text.strip():
        st.info("下载地址暂未配置，请联系管理员。")
        return

    out = []
    warns = []
    pos = 0
    for m in URL_RE.finditer(text):
        # 链接前的纯文本
        seg = text[pos:m.start()]
        if seg:
            out.append(f'<span class="nd-text">{html.escape(seg)}</span>')
        url = m.group(0)
        if safe_url(url):
            out.append(
                f'<a class="nd-link" href="{html.escape(url)}" '
                f'target="_blank" rel="noopener noreferrer">{html.escape(url)}</a>'
            )
        else:
            # 链接无法解析：按纯文本展示，并收集到提示列表
            out.append(f'<span class="nd-text">{html.escape(url)}</span>')
            warns.append(url)
        pos = m.end()
    tail = text[pos:]
    if tail:
        out.append(f'<span class="nd-text">{html.escape(tail)}</span>')

    st.markdown(
        '<div class="netdisk-rich">' + "".join(out) + "</div>",
        unsafe_allow_html=True,
    )

    if warns:
        st.warning(
            "⚠️ 以下链接无法解析，请复制后自行打开：\n" + "\n".join(warns)
        )

    # 提供整段文本的复制入口（点击右上角复制图标即可）
    st.code(text, language="text")
