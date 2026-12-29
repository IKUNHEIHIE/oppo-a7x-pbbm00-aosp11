# OPPO A7x PBBM00 刷入 PHH AOSP 11

[返回首页](../README.md) · [故障排查](DIAGNOSIS.md) · [资源校验](RESOURCES.md)

本教程从**已解锁、原厂 boot / recovery / vendor / odm 完整、可进入 Fastboot** 的国行 PBBM00 开始。示例使用 Windows PowerShell 和官方 Platform-Tools。公开补丁经过离线校验，真机成功记录来自带专用调试配置的同源适配版。请先读到底，再操作。

## 1. 判断能不能开始

- 只在本人有权处理的手机上操作。机型、固件记录、容量或解锁状态不符，立即停止。教程不包括解锁、降级、跳过账户验证或恢复丢失的设备密钥。
- 在原系统“关于手机”保存型号和版本。实测记录为 `PBBM00`、`PBBM00_11_C.22_241125`。已刷其他系统时查原机记录。Fastboot 的产品名不能替代底包版本核验。无法确认就不要继续。
- 将相册、下载、聊天、验证器恢复码和应用资料移出手机，实际打开几份备份验证可读。确认知道原机账号和密码。若旧系统无法启动且数据仍重要，先做数据恢复评估。
- **先准备回退路线。** 核实有该机型、地区和版本可用的原厂完整恢复方案，或已确认 OPPO 服务网点可处理。先确认能进入原厂 Recovery 及再次返回 Fastboot。仓库不提供原厂救砖包。若没有可靠退路，到此停止。
- 电量建议在 60% 以上，用可靠的数据线直连电脑，关闭休眠，暂时断开其他手机。电脑留出至少 5 GiB 可用空间，使用 NTFS 等支持大文件的本地目录。

## 2. 下载成品并校验

本节默认使用 v1.0.2 预制镜像包。它和 v1.0.1 工具生成的公开镜像逐字节一致，已经装好这版的读者无需重刷。ZIP 只能在电脑上解压。**不要将 ZIP 交给 Recovery，也不要把它当成 fastboot 的输入文件。**

1. 安装 [64 位 Python 3.11 或更新版本](https://www.python.org/downloads/)，Windows 安装时启用 PATH。无需 pip、WSL 或 Android 源码。
2. 从 [Google Platform-Tools 下载页](https://developer.android.com/tools/releases/platform-tools) 获取 Windows ZIP。解压得到含 `fastboot.exe` 和 `adb.exe` 的 `platform-tools` 文件夹。保留同目录 DLL。驱动异常时参考 [Android OEM USB 驱动说明](https://developer.android.com/studio/run/oem-usb)。
3. 在 [v1.0.2 发布页](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/tag/v1.0.2) 下载 [A7x-PBBM00-Android11-v1.0.2.zip](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/A7x-PBBM00-Android11-v1.0.2.zip) 和同一页的 [SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/SHA256SUMS.txt)。不要选 Source code。在下载目录打开 PowerShell。

```powershell
Get-FileHash .\A7x-PBBM00-Android11-v1.0.2.zip -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

逐字符对比 ZIP 对应行的 SHA-256，忽略大小写。校验不符就停止。完整解压到独立空目录，保留子文件夹结构。在解压后的目录找到 `prepare.py`，把 `platform-tools` 文件夹放在它旁边。下列是关键文件。

```text
A7x-PBBM00-Android11-v1.0.2/
  prepare.py
  flash.py
  out/
    pbbm00-system.img
  assets/
    pbbm00.delta.xz
    userdata-blank.img
  platform-tools/
    fastboot.exe
    adb.exe
    …
```

在 `prepare.py` 所在目录打开 PowerShell。下文所有指令都在这个目录执行。若系统只有 `py` 启动器，可把 `python` 换成 `py -3`。每一步都先检查结果，出现红字或错误就停下。

```powershell
python --version
.\platform-tools\fastboot.exe --version
.\platform-tools\adb.exe version
python .\prepare.py --verify
```

最后一条只检查已经解压的两个镜像。看到两行 `OK` 后，**直接进入第 3 节**，不需要下载原包或运行制作命令。缺少 `out/pbbm00-system.img` 时先核对是否下载了上方指定附件、是否完整解压。`.img` 是 Android sparse 格式，保留原样即可。

<details>
<summary>可选路线：使用轻量工具包，自行制作相同镜像</summary>

仅在需要自己制作时，另取 [v1.0.1 工具包](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/A7x-PBBM00-v1.0.1.zip)，按 [v1.0.1 对应校验清单](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/SHA256SUMS.txt) 核对后解压到空目录。同样准备 Platform-Tools。在该工具目录运行 `python .\prepare.py --download`。

该命令优先从 PHH 的 v300.l Release 下载约 465 MiB 的原包。上游不可用、下载中断或校验失败时，工具丢弃该文件，再从本仓库下载一次，重新检查长度和 SHA-256。两处都失败时停止，不生成可刷文件。整个过程只在电脑上进行，临时原包随任务结束清理。

**只使用本仓库备份**时，将 `--download` 替换为 `--mirror`。此选项从 v1.0.1 开始提供。

**完全离线制作**时，提前下载[本仓库原包备份](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/system-roar-arm64-ab-vanilla.img.xz)或 [PHH 原始文件](https://github.com/phhusson/treble_experimentations/releases/download/v300.l/system-roar-arm64-ab-vanilla.img.xz)。保留完整文件名，放到 `prepare.py` 旁边，不要解压。确认已安装 Python，已准备好 Platform-Tools。用以下两条命令替代 `--download`，第一条输出应与 `SHA256SUMS.txt` 中原包对应行一致。此方法也适用于旧版 v1.0.0 工具包。

```powershell
Get-FileHash .\system-roar-arm64-ab-vanilla.img.xz -Algorithm SHA256
python .\prepare.py --source .\system-roar-arm64-ab-vanilla.img.xz
```

上述三种方法任选一种。已有正确输出时工具只复核，不覆盖文件。`--source` 不发起网络请求，本地原包有误时停止，也不会改写原包。接着运行离线检查。

```powershell
python .\prepare.py --verify
```

</details>

两条路线都应得到相同的两个文件。`out\pbbm00-system.img` 为 2,282,325,564 字节，另一个是 541,292 字节的 `assets\userdata-blank.img`。核对[完整哈希表](RESOURCES.md)。`.delta.xz`、PHH 原包和空白数据镜像均不能作为系统镜像直接刷入。

## 3. 进入 Fastboot 并只读核对

如果 Android 仍能用，在开启 USB 调试并确认自己电脑的授权后，可执行 `.\platform-tools\adb.exe devices -l`。只连接一台设备且显示 `device` 时，执行 `.\platform-tools\adb.exe reboot bootloader`。

如果已经在 ColorOS 恢复模式，本次实测方法是保持 USB 连接，点“重启手机”，屏幕刚黑时按住音量下，出现背光黑屏就松开。若卡在开机标志且**确认没有任何写入、安装或更新正在进行**，本次样机用电源键加音量上长按约 10 秒强制重启，黑屏时松开两键，随即按住音量下数秒。不同固件按键行为可能有差异，最终以电脑识别为准。

```powershell
.\platform-tools\fastboot.exe devices
```

应当恰好有一行“本机序列号  fastboot”。无输出、问号、多个设备或状态不符，都不要继续。拔插重试仅限没有写入的时候。确认后保存当前终端变量，输入的是自己手机显示的序列号，请勿截图公开。

```powershell
$fb = (Resolve-Path .\platform-tools\fastboot.exe).Path
$sn = Read-Host "请输入本机 Fastboot 序列号"
python .\flash.py check --fastboot "$fb" --serial "$sn"
```

`check` 只校验文件，调用 `fastboot devices` 和带序列号的 `getvar`。预期五项全部通过。

| 读取项 | 必须符合 | 不满足时 |
| --- | --- | --- |
| `product` | `oppo6771_18011` | 核对原机型号和连接对象 |
| `unlocked` | `yes` | 停止，不尝试强刷 |
| `battery-soc-ok` | `yes` | 先充电再复查 |
| `partition-size:system` | `0xd4000000` | 查清分区布局 |
| `partition-size:userdata` | `0x1b8abfbe00` | 绝不能套用此空白镜像 |

分区大小可带或不带 `0x` 前缀。型号、底包还须人工核对。不要为通过检查而修改常量。更换数据线、重开终端或重进 Fastboot 后，重新执行本节。

## 4. 清空安装（不可撤销）

> [!WARNING]
> 下面这条命令会覆盖系统，永久清除整机用户数据。包括应用、相册和共享存储。已经在正常使用适配系统的手机无需执行。需要保留数据的读者请止步于上面的 `check`。

```powershell
python .\flash.py install-clean --fastboot "$fb" --serial "$sn"
```

工具再次核对文件和手机，要求输入原机完整固件版本号，再输入带本机序列号的清除确认词。只在确定有备份且准备好回退时确认。第一次写入前可按回车取消。写入过程中保持数据线连接，不按键，不强制结束程序。

工具执行的顺序如下，供审查用，无需重复手动执行。

| 顺序 | 操作 | 目的 |
| --- | --- | --- |
| 1 | `flash system`，输入为已校验的公开版系统 | 写入适配系统。系统写入失败，流程停止，不继续擦除数据 |
| 2 | 再次核验同一台设备及其分区容量 | 防止误操作其他设备 |
| 3 | `erase userdata` | 清除旧数据。此步完成后旧资料已丢失 |
| 4 | `flash userdata`，输入为空白 ext4 稀疏镜像 | 让 Android 首次启动时见到空白文件系统和 `/data/convert_fbe` |
| 5 | 保留 Fastboot | 由操作者核对结果，无自动重启 |

脚本不写 boot、recovery、vendor、odm、vbmeta、metadata、基带和校准分区。切勿另跑通用教程里的 `-w`、擦除其他分区或重新上锁。样机诊断版的 system 分成 18 段，分段数量随工具和镜像变化。单个 `OKAY` 不能代表全部写入成功。

**看到报错、超时、USB 断开或缺少最后的成功提示，就保持 Fastboot，先看[中断处理](DIAGNOSIS.md)。** 在同一终端检查 `$LASTEXITCODE` 为 `0` 且确实看到“两分区写入成功”后，再单独执行下一条。

```powershell
& $fb -s $sn reboot
```

## 5. 首次启动和验收

1. 松开所有按键，等待首次初始化。解锁机可能先显示 Orange State。不要因为 USB 暂时消失就强制重启。若反复出现两轮 OPPO 标志后回到 Recovery，记录画面和时间，先看[排查表](DIAGNOSIS.md)。
2. 进入桌面后滑动屏幕、打开设置，核对 Android 11 和补丁 2021-01-05。先不登录重要账户。用系统自带功能做一个无敏感内容的小改动，例如调低屏幕超时时间。
3. 从电源菜单正常重启一次。确认可以解锁、再次进入设置、刚才的改动仍在。正常重启验证可以发现只能第一次开机的问题。
4. 依次测试触控、休眠唤醒、充电、相机、扬声器、麦克风、Wi-Fi、蓝牙、指纹、SIM 通话与蜂窝网络。单独记录失败项，不要把进桌面当作全部硬件兼容。

可选的电脑检查需要在手机上启用开发者选项、开启 USB 调试，并确认自己电脑的授权。公开包没有预置授权。运行 `.\platform-tools\adb.exe devices -l`，确认状态为 `device` 后输入实际 ADB 序列号。它可能与 Fastboot 的不同。

```powershell
$adb = (Resolve-Path .\platform-tools\adb.exe).Path
$id = Read-Host "请输入本机 ADB 序列号"
& $adb -s $id shell getprop sys.boot_completed
& $adb -s $id shell getprop ro.hardware.egl
& $adb -s $id shell dumpsys SurfaceFlinger | Select-String '^GLES:'
& $adb -s $id shell getprop ro.crypto.state
& $adb -s $id shell getprop ro.crypto.type
& $adb -s $id shell getprop ro.adb.secure
& $adb -s $id shell getenforce
```

样机对照值依次为 `1`、`mali`、含 `Mali-G72 MP3` 的 GLES 行、`encrypted`、`file`、`1`、`Enforcing`。若认证或安全状态异常，请断开不可信电脑，停止使用敏感数据。验收后关闭 USB 调试，撤销不需要的调试授权。

## 6. 需要回到原厂时

保留原厂 Recovery 仅意味着仍可能进入维护界面。恢复出厂设置只处理用户数据，无法把已替换的 system 还原成 ColorOS。不要在 GSI 上直接锁回引导加载程序。

如果还能进入 Fastboot 或 Recovery，记录当前状态，按刷机前核实的同型号原厂完整恢复流程处理。无法确认包的适配性、只能看到黑屏且电脑无响应、或原厂恢复拒绝校验时，请停止尝试，交由有对应固件的 OPPO 服务网点处理。本项目没有验证 ColorOS 回退流程，无法承诺特定 OTA 能救砖。
