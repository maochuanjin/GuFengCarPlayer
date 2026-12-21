# 古风车机音乐播放器 · 发布与自动更新源

这个仓库就是 App 里的自动更新源，不需要自建服务器。App 每次启动（每天最多一次）会同时问下面几条渠道，谁报的版本号最高就用谁。

## 渠道

| 渠道 | 地址 | 说明 |
| --- | --- | --- |
| 远程清单（主） | `https://gh-proxy.com/https://raw.githubusercontent.com/maochuanjin/GuFengCarPlayer/main/update.json` | 代理 GitHub raw，国内实测秒回、内容实时 |
| 远程清单（备） | `https://fastly.jsdelivr.net/gh/maochuanjin/GuFengCarPlayer@main/update.json` 与 `cdn.jsdelivr.net` | 国内可达，但 `@main` 有缓存，可能滞后几小时 |
| 远程清单（兵底） | `https://raw.githubusercontent.com/maochuanjin/GuFengCarPlayer/main/update.json` | 海外网络可用，国内常不通 |
| GitHub Releases | `maochuanjin/GuFengCarPlayer` | 读 `releases/latest` 里第一个 `.apk`；`api.github.com` 有匿名限流，所以只做兵底 |
| 本地 U 盘 | `/sdcard/GuFengCarPlayer/update/`、`/sdcard/Download/` | 离线升级用 |

## 发一个新版本（最省事的方式）

1. 改 `app/build.gradle.kts` 里的 `versionCode` / `versionName`，编译出 APK（命名 `GuFengCarPlayer-<版本号>.apk`）。
2. 把 APK 传到一个直链（或传到本仓库的 Release 附件），拿到下载地址。
3. 改本仓库根目录的 `update.json`：

```json
{
  "versionCode": 29,
  "versionName": "1.8.3",
  "url": "https://你的直链/GuFengCarPlayer-1.8.3.apk",
  "size": 11612722,
  "changelog": "本次改了什么"
}
```

提交后，装好的 App 下次启动（或手动点「音源状态 → 检查更新」）就会弹「发现新版本」。

> 用 jsDelivr 备用镜像时要等它缓存刷新（或访问 `https://purge.jsdelivr.net/gh/maochuanjin/GuFengCarPlayer@main/update.json` 手动刷新）。

## 查日志

`adb logcat -s GufengUpdate` 能看到每条渠道的成败与最终选中的版本，例如：

```
D GufengUpdate: manifest ok v1.8.2 <- https://gh-proxy.com/...
D GufengUpdate: github fail <- maochuanjin/GuFengCarPlayer
D GufengUpdate: current=1.8.2 usable=none tried=远程清单 ✓,GitHub ✗
```

## 安装包命名

统一 `GuFengCarPlayer-<版本号>.apk`，App 会从文件名或 Release 的 tag 里解版本号。
