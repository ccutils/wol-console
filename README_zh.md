# 局域网网络唤醒控制台 (Wake-on-LAN Console)

[🇺🇸 English](README.md)

WOL 网络唤醒控制台是一个基于 Flask 构建的 Web 应用程序，允许您通过局域网唤醒（WOL）协议在网络上管理和唤醒设备。

## 功能特性

- **设备管理**：添加、编辑和删除设备（计算机/服务器）及其 MAC 和 IP 地址信息。
- **网络唤醒**：一键唤醒已配置的局域网设备。
- **用户认证**：使用 `Flask-Login` 提供安全的登录和注册系统。
- **后台管理**：支持用户管理与注册账号审核控制。
- **多语言（国际化）**：全面支持英文与简体中文切换（基于 `Flask-Babel`）。

## 技术栈

- **后端**：Python 3、Flask、SQLAlchemy、SQLite
- **前端**：HTML/CSS/JavaScript、Jinja2 模板
- **核心依赖**：`wakeonlan` 协议包，用于发送魔术包（Magic Packets）

## 安装部署

1. 克隆代码仓库并进入项目目录：
   ```bash
   git clone https://github.com/ccutils/wol-console.git
   cd wol-console
   ```

2. 创建并激活虚拟环境：
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. 安装项目依赖：
   ```bash
   pip install -r requirements.txt
   ```

4. 运行应用（推荐使用 Gunicorn 方式运行）：
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
   *（或者在开发模式下运行：`python app.py`）*

## 使用说明

1. 打开浏览器并访问 `http://localhost:5000`（或您部署的实际地址及端口）。
2. 注册一个新账户或直接登录。
3. 添加需要管理的设备，填写设备名称、MAC 地址和广播 IP。
4. 点击“唤醒”按钮，向目标设备发送魔术包。

## 开源协议

本项目基于 [Apache License 2.0](LICENSE) 协议开源。
