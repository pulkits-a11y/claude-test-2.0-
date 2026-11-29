# download_broll.ps1 - Palantir reel: downloads the B-roll videos from the edit plan.
# Saves each video as its B-number (B12.mp4) in the folder you run it from, at up to 1080p MP4.
# Safe to re-run: files that already exist are skipped. A source shared by several numbers is
# downloaded once and copied. Failures are listed at the end.

$ErrorActionPreference = 'Continue'

$items = @(
    @{ N = 'B12'; Url = 'https://www.youtube.com/watch?v=Q5uVckUvGcQ'; Note = 'Pentagon CTO demonstrates Maven - use 0:24.4-0:25.4 only' }
)

if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) {
    Write-Host 'yt-dlp is not installed. Run: winget install yt-dlp.yt-dlp  and  winget install Gyan.FFmpeg, then open a new PowerShell window.' -ForegroundColor Red
    exit 1
}

$done = @{}      # url -> first file downloaded from it
$failed = @()

foreach ($it in $items) {
    $out = "$($it.N).mp4"
    if (Test-Path $out) { Write-Host "$out already exists, skipping." -ForegroundColor DarkGray; $done[$it.Url] = $out; continue }
    if ($done.ContainsKey($it.Url)) {
        Copy-Item $done[$it.Url] $out
        Write-Host "$out copied from $($done[$it.Url]) (same source)." -ForegroundColor Green
        continue
    }
    Write-Host "Downloading $out  ($($it.Note))" -ForegroundColor Cyan
    yt-dlp --no-playlist `
        -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b[height<=1080]" `
        --merge-output-format mp4 -o $out $it.Url
    if ($LASTEXITCODE -eq 0 -and (Test-Path $out)) { $done[$it.Url] = $out }
    else { $failed += "$out  <-  $($it.Url)" }
}

Write-Host ''
if ($failed.Count -gt 0) {
    Write-Host 'These failed (try again, or download them by hand):' -ForegroundColor Red
    $failed | ForEach-Object { Write-Host "  $_" }
} else {
    Write-Host 'All B-roll videos are here.' -ForegroundColor Green
}
Write-Host 'Not covered by this script (get by hand): B01.png (Bloomberg screenshot), B08.png and B11.png (already in palantir-reel/B-files), A01.png-A27.png (your AI images).'
