# OPPO A7x PBBM00 预制镜像包 · v1.0.2

[完整安装教程](docs/INSTALL.md) · [启动问题排查](docs/DIAGNOSIS.md) · [来源和校验值](docs/RESOURCES.md)

**请在电脑上操作。不要在 ColorOS Recovery 里选择此 ZIP，也不要把 ZIP 直接交给 Fastboot。** 成品已经在 `out/pbbm00-system.img`，不用制作、合并或二次解压。只下载 GitHub 的 Source code 时不会有此文件，请改用[预制镜像包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/A7x-PBBM00-Android11-v1.0.2.zip)。

1. 对照 [SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/SHA256SUMS.txt) 校验下载包后完整解压。保留所有文件夹的相对位置。
2. 确认是已解锁的国行 PBBM00，原机版本 `PBBM00_11_C.22_241125`，有完整备份及可靠的原厂恢复方案。其他机型、版本、容量或状态不明请停止。
3. 准备 64 位 Python 3.11+ 和 [Google Platform-Tools](https://developer.android.com/tools/releases/platform-tools)。在 `flash.py` 所在目录运行 `python prepare.py --verify` 检查两份镜像。这一步只读本地文件。
4. 阅读[完整教程](docs/INSTALL.md)后再连接手机。按第 3 节执行只读核对，全部通过再考虑第 4 节清空安装。

**清空安装会清除 userdata 的全部数据。** 不要重新锁定引导加载程序。公开版移除了实机专用调试授权，做过离线校验，未重新上机。2021 年 1 月补丁的旧系统仅建议用于备用机实验。
