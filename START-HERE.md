# OPPO A7x PBBM00 · Android 11 GApps v1.1.0

[完整安装教程](docs/INSTALL.md) · [启动问题排查](docs/DIAGNOSIS.md) · [来源和校验值](docs/RESOURCES.md)

**本包已内置 Google Play 服务、服务框架、商店和设置向导。** 想要不带 Google 服务的版本，请下载 [Vanilla v1.0.2 原版](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.2)。两版请分开解压，切勿混用。

在电脑上解压 [GApps 成品 ZIP](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/A7x-PBBM00-Android11-GApps-v1.1.0.zip)。系统镜像为 `out/pbbm00-system.img`。不需要自行制作、合并或另刷 GApps。不要将 ZIP 交给 Recovery 或 Fastboot。GitHub 的 Source code 不含成品镜像。

1. 用 [v1.1.0 SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/SHA256SUMS.txt) 校验 ZIP 后完整解压，保留所有文件夹的相对位置。
2. 确认是已解锁的国行 PBBM00，原机版本 `PBBM00_11_C.22_241125`，有完整备份及可靠的原厂恢复方案。其他机型、版本、容量或状态不明请停止。
3. 准备 64 位 Python 3.11+ 和 [Google Platform-Tools](https://developer.android.com/tools/releases/platform-tools)。在 `flash.py` 所在目录运行 `python prepare.py --verify` 检查两份镜像。这一步只读本地文件。
4. 确认看到两行 `OK` 和 `GApps v1.1.0`，再连接手机。按[完整教程](docs/INSTALL.md)第 3 节执行只读核对，全部通过再考虑第 4 节清空安装。首次设置和 Play 商店验收见第 5 节。

**安装和切换版本均会清空 userdata。** 不要重新锁定引导加载程序。本包系统已在一台匹配的 PBBM00 上进入桌面，正常重启前后均能打开 Play 商店到未登录页。未测试账号登录、下载或认证。2021 年 1 月补丁的旧系统仅建议用于备用机实验。
