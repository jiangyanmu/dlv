# Download from YouTube / Bilibili / Xiaohongshu (or any site yt-dlp supports) into .\videos
#   .\download-video.ps1 <url> [<url> ...] [-ConvertToMp3]
param(
    [Parameter(Mandatory, ValueFromRemainingArguments)]
    [string[]]$Url,
    [switch]$ConvertToMp3
)

$ErrorActionPreference = 'Stop'

$videoDirectory = Join-Path $PSScriptRoot 'videos'
New-Item -ItemType Directory -Path $videoDirectory -Force | Out-Null
$pathList = New-TemporaryFile

python (Join-Path $PSScriptRoot 'download.py') `
    --retries 2 `
    --no-playlist `
    --windows-filenames `
    --merge-output-format mp4 `
    --js-runtimes node `
    -P $videoDirectory `
    -o '%(title).100B [%(id)s].%(ext)s' `
    --print-to-file 'after_move:filepath' $pathList `
    @Url

if ($LASTEXITCODE -ne 0) {
    throw 'Video download failed. See the yt-dlp error above.'
}

Write-Host "Download completed: $videoDirectory"

if ($ConvertToMp3) {
    foreach ($videoPath in Get-Content -LiteralPath $pathList -Encoding utf8) {
        $mp3Path = [System.IO.Path]::ChangeExtension($videoPath, '.mp3')
        if (Test-Path -LiteralPath $mp3Path) {
            Write-Host "MP3 already exists: $mp3Path"
            continue
        }
        & ffmpeg -hide_banner -loglevel error -n -i $videoPath `
            -map 0:a:0 -vn -c:a libmp3lame -q:a 2 -id3v2_version 3 $mp3Path
        if ($LASTEXITCODE -ne 0) { throw "MP3 conversion failed: $videoPath" }
        Write-Host "MP3 completed: $mp3Path"
    }
}
Remove-Item -LiteralPath $pathList
