<div align="center">
  <img src="./logo.png" alt="Desmos Offline Logo" width="100" />
  <h1>Desmos Offline</h1>
  <p>你的离线 Desmos 图形计算器</p>

  [![Python](https://img.shields.io/badge/Python-3.x-blue.svg?style=flat&logo=python)](#)
  [![Web](https://img.shields.io/badge/Web-HTML5-orange.svg?style=flat&logo=html5)](#)

</div>

## 项目简介

**Desmos Offline** 是广受欢迎的 Desmos 图形计算器的本地离线版本。

由于原版的网页计算器需要网络才能访问，且在没有网络连接或网络不稳定的环境下使用起来十分不便。本项目的创建就是为了能让你在完全离线的状态下，顺畅地使用功能完整的 Desmos 图形计算器。

**Windows 桌面版已发布**：请前往本仓库的 [Releases](../../releases) 页面下载最新版 `.exe` 离线免安装包。

---

## 核心特性

- **完全离线**：即点即用，无惧断网。
- **功能完整**：跟网页版的Desmos界面和功能一摸一样

---

## 快速开始

### 方式一：下载 Windows 桌面端

1. 访问本仓库的 [Releases](../../releases) 页面。
2. 下载最新的免安装版（如 `Desmos Offline.exe`）。
3. 确保软件与 `offline/` 文件夹处于同一目录（或直接使用打包好的完整包），双击即可运行。

### 方式二：本地源码运行

请先确保电脑已安装 Python 3 环境。

```bash
# 1. 克隆仓库
git clone https://github.com/Caitony-czc/Desmos-Offline.git
cd "Desmos Offline"

# 2. (可选) 如果想使用独立客户端窗口模式，需安装 webview
pip install pywebview

# 3. 启动应用（二选一）

# 模式 A：在系统默认浏览器中打开
python server.py

# 模式 B：以独立客户端窗口打开 (需安装 pywebview)
python app.py
```

-----

## 关于作者

**蔡Tony**
走在成长的路上，不断探索

- **我的网站**：[蔡Tony的空间](https://caitony.dpdns.org/)
- **GitHub**: [Caitony-czc](https://github.com/Caitony-czc)

-----

## 许可证 (License)

本项目基于 [MIT License](LICENSE) 开源。

项目中包含的 Desmos 前端资源版权归原公司（Desmos, Inc.）所有，本项目仅为提供便携化离线包装技术分享，供学习与技术交流使用，请遵守相关服务条款。
