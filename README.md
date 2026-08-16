# 陈迷审记｜鉴微 · 官网

基于 Streamlit 的审计 AI 工具「鉴微」授权官网：产品展示落地页 + 注册码申请。

- 首页：产品介绍、四大核心特色、十大功能域 D0-D9、效率对比、技术内核、能力延展、愿景、三步获取与安装包下载。
- 注册码申请：仅填「邮箱 + 机器码 + 期限」，服务端即时生成注册码（算法仅在服务端，前端拿不到密钥）。
- 使用说明书 / 功能更新：由**本地后台编辑器**（`backend/`）维护章节 / 功能项与视频链接。

> 架构：前台 `app.py` 部署到 Streamlit Cloud；后台 `backend/` 仅本地运行，用于编辑各 JSON 配置并生成 Secrets 片段。前台无后台入口。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py                      # 前台（用户可见）
streamlit run backend/admin_app.py --server.port 8502   # 本地后台编辑器（可选）
```

## 部署到 Streamlit Community Cloud

1. 将本仓库推送到 GitHub（公开或私有均可）。
2. 打开 https://share.streamlit.io ，用 GitHub 登录，新建 App。
3. 选择本仓库，**Main file path** 填 `app.py`，**Python version** 选 `3.12`。
4. 在 **Advanced settings → Secrets** 填入（前台只依赖这 4 项；敏感配置云端走 Secrets，本地走 `data/*.json`）：

   ```toml
   SOFTWARE_DOWNLOAD_URL = "https://你的网盘分享链接"
   AUTH_ENCRYPTION_KEY = "K9#pL@2xR8!zQmN4vT6sY7wJ3gH5dF1cB"
   AUTH_PERSONALE_KEY = "K8#m2@Pq9$L!"
   AUTH_ENCRYPT_KEY = "K9#mP2$vL5@nQ8&wX3!zR7^bY4*J6%cM1+pN0=oH9-iG8_fD7;eA6:sB5?uC4~tV3"
   ```

   > 3 个 `AUTH_*` 必须与桌面 VSTO/VBA 插件密钥一致；**源码已不再内置默认密钥**，必须在此 Secrets 填齐（上例为当前可用值），改动须同步重发插件。

5. 点击 **Deploy**，约 1~2 分钟后得到 `https://<app名>.streamlit.app` 公网地址。

> 部署后前台只有四个公开页面（首页 / 说明书 / 功能更新 / 申请），无后台入口。内容维护见 `内容维护.md`，后台编辑器见 `backend/README.md`。

## 说明

- 注册码生成算法（XOR + Base64 + 到期日 + 8 位验证码）只在 `lib/auth_core.py` 服务端运行，密钥永不下发前端。
- 运行数据以 JSON 存储：`data/content/*.json` 随仓库持久（说明书 / 功能更新）；敏感配置本地 gitignored、云端走 Secrets。申请成功可向前台配置的「通知邮箱」发送格式化邮件（详见 `DEPLOY.md`），不在站内持久任何申请明细。
- 全站不含任何个人信息（姓名 / 电话 / 微信等）。
