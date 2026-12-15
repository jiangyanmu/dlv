# dlv

在 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 外面包一層，修了幾個下載問題：

- Bilibili：避開會回 HTTP 567 的 CDN，改用備用網址
- 本機 DNS 解析不到某些網站（例如小紅書）時，改用 Cloudflare DNS-over-HTTPS
- 小紅書 `xhslink.com` 短網址：只讀第一次轉址，不會被導到 rednote.com 的登入頁

## 安裝

需要 [uv](https://docs.astral.sh/uv/)、[ffmpeg](https://ffmpeg.org/)、[Node.js](https://nodejs.org/)。

```
uv tool install git+https://github.com/jiangyanmu/dlv
```

更新：`uv tool upgrade dlv`

## 用法

影片會存到目前所在的資料夾。

```
dlv <網址> [<網址> ...]
dlv --mp3 <網址>                              # 另外存一份 MP3
dlv <網址> --cookies-from-browser chrome      # 用瀏覽器的登入狀態（B 站高畫質）
dlv <網址> -P D:\Videos                        # 指定下載資料夾
```

yt-dlp 的參數都能用，打在後面的會蓋掉預設值。常用的參數可以寫進 `%APPDATA%\yt-dlp\config`，一行一個。
