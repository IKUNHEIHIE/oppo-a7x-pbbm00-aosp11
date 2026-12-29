# OPPO A7x PBBM00 刷入 PHH AOSP 11

[返回首页](../README.md) · [故障排查](DIAGNOSIS.md) · [资源校验](RESOURCES.md)

本教程从**已解锁、原厂 boot / recovery / vendor / odm 完整、可进入 Fastboot** 的国行 PBBM00 开始。示例使用 Windows PowerShell 和官方 Platform-Tools。GApps 版实机刷入的是发布包内同一份系统镜像。Vanilla 版的实机记录来自同源诊断版，Vanilla 公开包完成了离线验证。请先读到底，再操作。

## 1. 判断能不能开始

- 只在本人有权处理的手机上操作。机型、固件记录、容量或解锁状态不符，立即停止。教程不包括解锁、降级、跳过账户验证或恢复丢失的设备密钥。
- 在原系统“关于手机”保存型号和版本。实测记录为 `PBBM00`、`PBBM00_11_C.22_241125`。已刷其他系统时查原机记录。Fastboot 的产品名不能替代底包版本核验。无法确认就不要继续。
- 将相册、下载、聊天、验证器恢复码和应用资料移出手机，实际打开几份备份验证可读。确认知道原机账号和密码。若旧系统无法启动且数据仍重要，先做数据恢复评估。
- **先准备回退路线。** 核实有该机型、地区和版本可用的原厂完整恢复方案，或已确认 OPPO 服务网点可处理。先确认能进入原厂 Recovery 及再次返回 Fastboot。仓库不提供原厂救砖包。若没有可靠退路，到此停止。
- 电量建议在 60% 以上，用可靠的数据线直连电脑，关闭休眠，暂时断开其他手机。电脑留出至少 5 GiB 可用空间，使用 NTFS 等支持大文件的本地目录。

## 2. 下载成品并校验

**只选一行，下载同一行的两个文件。** 两版都基于 PHH v300.l，系统补丁均为 2021-01-05。GApps 增加了 Google 服务，Vanilla 保留无 Google 服务的环境。两版均为电脑端预制包，不能交给 Recovery 或直接刷入 ZIP。

| 版本 | 完整镜像包 | 校验清单 |
| --- | --- | --- |
| 含 Google 服务 | [A7x-PBBM00-Android11-GApps-v1.1.0.zip](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/A7x-PBBM00-Android11-GApps-v1.1.0.zip) | [GApps SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.1.0/SHA256SUMS.txt) |
| 无 Google 服务 | [A7x-PBBM00-Android11-v1.0.2.zip](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/A7x-PBBM00-Android11-v1.0.2.zip) | [Vanilla SHA256SUMS.txt](https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.2/SHA256SUMS.txt) |

**从 Vanilla 切换到 GApps 或切回 Vanilla**，请按新选版本从头执行本教程。没有测试保留数据的升级方式。旧系统上的账号和资料先备份，不要将另一份 ZIP 覆盖解压到已有目录。已经使用相同版本且运行正常的设备无需重复安装。

1. 安装 [64 位 Python 3.11 或更新版本](https://www.python.org/downloads/)，Windows 安装时启用 PATH。无需 pip、WSL 或 Android 源码。
2. 从 [Google Platform-Tools 下载页](https://developer.android.com/tools/releases/platform-tools) 获取 Windows ZIP。解压得到含 `fastboot.exe` 和 `adb.exe` 的 `platform-tools` 文件夹。保留同目录 DLL。驱动异常时参考 [Android OEM USB 驱动说明](https://developer.android.com/studio/run/oem-usb)。
3. 在新建的下载目录里放入选中版本的 ZIP 和清单。GitHub 自动生成的 Source code 不含镜像。在该目录打开 PowerShell。以 GApps 为例，选 Vanilla 时只把第一条命令中的文件名改成 `A7x-PBBM00-Android11-v1.0.2.zip`。

```powershell
Get-FileHash .\A7x-PBBM00-Android11-GApps-v1.1.0.zip -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

逐字符对比 ZIP 对应行的 SHA-256，忽略大小写。校验不符就停止。完整解压到独立空目录，保留子文件夹结构。在解压后的目录找到 `prepare.py`，把 `platform-tools` 文件夹放在它旁边。下列是关键文件。

```text
所选版本的解压目录/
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

最后一条只检查本地镜像。两个包都应显示两行 `OK`，新版工具还会显示系统版本。请对照下表和[完整哈希表](RESOURCES.md)确认选对了版本，然后**直接进入第 3 节**。如果缺少镜像或版本不对，重新解压正确的成品包。不要修改校验值。

| 版本 | `out/pbbm00-system.img` 字节数 | 展开大小 | SHA-256 开头 |
| --- | ---: | ---: | --- |
| GApps v1.1.0 | 3,020,752,016 | 3,200 MiB | `2dc5df85a07cf500` |
| Vanilla v1.0.2 | 2,282,325,564 | 2,560 MiB | `814a89d19d40e7c2` |

两包都含 541,292 字节的 `assets/userdata-blank.img`，只适用下文的精确容量。保留 Android sparse 格式，不要自行转换。**不要给 GApps 再刷 Google 服务包，也不要运行 `prepare.py --download` 制作 GApps，此命令只用于 Vanilla。**

<details>
<summary>仅限 Vanilla，可选用轻量工具包自行制作相同镜像</summary>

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

`.delta.xz`、PHH 原包和空白数据镜像均不能作为系统镜像直接刷入。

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

脚本不写 boot、recovery、vendor、odm、vbmeta、metadata、基带和校准分区。切勿另跑通用教程里的 `-w`、擦除其他分区或重新上锁。样机上 GApps 版的 system 分成 23 段，写入约 3 分钟。Vanilla 诊断版分成 18 段。分段数量与耗时随工具、镜像及 USB 连接变化。单个 `OKAY` 不能代表全部写入成功。

**看到报错、超时、USB 断开或缺少最后的成功提示，就保持 Fastboot，先看[中断处理](DIAGNOSIS.md)。** 在同一终端检查 `$LASTEXITCODE` 为 `0` 且确实看到“两分区写入成功”后，再单独执行下一条。

```powershell
& $fb -s $sn reboot
```

## 5. 首次启动和验收

1. 松开所有按键，等待首次初始化。解锁机可能先显示 Orange State。不要因为 USB 暂时消失就强制重启。若反复出现两轮 OPPO 标志后回到 Recovery，记录画面和时间，先看[排查表](DIAGNOSIS.md)。
2. **GApps 版**会进入 Google 设置向导。按屏幕提示选择语言，未插 SIM 卡时可跳过，网络页面如有“离线设置”可先选它。到桌面后点开 Play 商店，检查能否进入登录页面。**Vanilla 版**没有 Google 设置向导或 Play 商店，进入桌面后直接检查系统设置。两版都应显示 Android 11 和补丁 2021-01-05。先不登录重要账户，可调低屏幕超时时间作为重启后的对照。
3. 从电源菜单正常重启一次。确认可以解锁、再次进入设置、刚才的改动仍在。GApps 版再次打开 Play 商店。实机到达未登录页，未验证账号登录、应用下载、Play 保护机制认证或 Play Integrity。遇到认证提示可查阅 [Google 的说明](https://support.google.com/googleplay/answer/7165974?hl=zh-Hans)，不要在此系统上回锁。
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

样机对照值依次为 `1`、`mali`、含 `Mali-G72 MP3` 的 GLES 行、`encrypted`、`file`、`1`、`Enforcing`。若认证或安全状态异常，请断开不可信电脑，停止使用敏感数据。

仅 GApps 版可额外检查以下三项。每条均应返回以 `package:` 开头的 APK 路径，分别对应服务框架、Play 服务与 Play 商店。包存在只能证明安装成功，不能用来判断是否通过认证。

```powershell
& $adb -s $id shell pm path com.google.android.gsf
& $adb -s $id shell pm path com.google.android.gms
& $adb -s $id shell pm path com.android.vending
```

验收后关闭 USB 调试，撤销不需要的调试授权。

## 6. 需要回到原厂时

保留原厂 Recovery 仅意味着仍可能进入维护界面。恢复出厂设置只处理用户数据，无法把已替换的 system 还原成 ColorOS。不要在 GSI 上直接锁回引导加载程序。

如果还能进入 Fastboot 或 Recovery，记录当前状态，按刷机前核实的同型号原厂完整恢复流程处理。无法确认包的适配性、只能看到黑屏且电脑无响应、或原厂恢复拒绝校验时，请停止尝试，交由有对应固件的 OPPO 服务网点处理。本项目没有验证 ColorOS 回退流程，无法承诺特定 OTA 能救砖。
