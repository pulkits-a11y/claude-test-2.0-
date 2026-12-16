# Verstappen reel: B-roll download script (Windows PowerShell)
# Setup once: winget install yt-dlp.yt-dlp ; winget install Gyan.FFmpeg ; then open a NEW PowerShell window.
# Run: cd to this file's folder, then: powershell -ExecutionPolicy Bypass -File .\download_broll.ps1

$ErrorActionPreference = "Continue"
$out = Join-Path $PSScriptRoot "broll"
New-Item -ItemType Directory -Force -Path $out | Out-Null

# Number -> URL. Clips sharing a source are downloaded once and copied.
$clips = [ordered]@{
  "B01" = "https://www.instagram.com/p/DeepaZUsuhK/"
  "R01" = "https://www.instagram.com/p/Dgks-ZTIi4_/"
  "B02" = "https://www.youtube.com/watch?v=Lxj4wUrLemM"
  "B03" = "https://www.youtube.com/watch?v=YC2tO9ZZNBQ"
  "B08" = "https://www.youtube.com/watch?v=2keXwjlO-3g"
  "B10" = "https://www.youtube.com/watch?v=PjH5yDXKw-s"
  "B11" = "https://www.youtube.com/watch?v=00hTFC0eP4U"
  "B12" = "https://www.youtube.com/watch?v=Cpwn6Eq5usA"
  "B13" = "https://www.youtube.com/shorts/-ffXv4Fnx3o"
  "B14" = "https://www.youtube.com/watch?v=MyFpZJxmzM4"
  "B15" = "https://www.youtube.com/watch?v=olKl7EtBnRA"
  "B17" = "https://www.youtube.com/shorts/fG9bDJ9I2rw"
  "B19" = "https://www.youtube.com/watch?v=1vcExkEHvP8"
  "B20" = "https://www.youtube.com/watch?v=TGD-7OEe70Y"
  "B21" = "https://www.youtube.com/shorts/m3PRDt-2GBw"
  "B26" = "https://www.youtube.com/shorts/kW1UoZEwbms"
  "B27" = "https://www.youtube.com/watch?v=lXQKV1bkdPU"
  "B28" = "https://www.youtube.com/shorts/r60u6MARUT4"
  "B30" = "https://www.youtube.com/watch?v=2KSoyhyku5E"
  "B31" = "https://www.youtube.com/watch?v=Q0KIuEJyaGA"
  "B33" = "https://www.youtube.com/watch?v=WjV0yU8rMSs"
  "B38" = "https://www.youtube.com/watch?v=7ZA45wO-dsI"
  "B39" = "https://www.youtube.com/watch?v=3t7RkbMWtGA"
  "B40" = "https://www.youtube.com/watch?v=yP5VmGZVpz8"
  "B41" = "https://www.youtube.com/watch?v=9Z6rtYo1qBU"
  "B42" = "https://www.youtube.com/watch?v=yWB5hMDAi7s"
  "B43" = "https://www.youtube.com/watch?v=p7IiS7uoYPo"
  "B44" = "https://www.youtube.com/watch?v=WUfUm6kKsJw"
  "B45" = "https://www.youtube.com/watch?v=KMcSGDJoS7o"
  "B46" = "https://www.youtube.com/watch?v=VdDH0SzlVd4"
  "B47" = "https://www.youtube.com/watch?v=C-NBpQAWEVc"
}
$copies = @{ "B25" = "B11" }   # same beIN highlights video

$failed = @()
foreach ($id in $clips.Keys) {
  $file = Join-Path $out "$id.mp4"
  if (Test-Path $file) { Write-Host "skip $id (exists)"; continue }
  Write-Host "downloading $id ..."
  yt-dlp -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b" --merge-output-format mp4 -o $file $clips[$id]
  if (-not (Test-Path $file)) { $failed += "$id  $($clips[$id])" }
}
foreach ($id in $copies.Keys) {
  $src = Join-Path $out "$($copies[$id]).mp4"; $dst = Join-Path $out "$id.mp4"
  if ((Test-Path $src) -and -not (Test-Path $dst)) { Copy-Item $src $dst; Write-Host "copied $($copies[$id]) to $id" }
}

Write-Host ""
if ($failed.Count) { Write-Host "FAILED:" -ForegroundColor Red; $failed | ForEach-Object { Write-Host "  $_" } }
else { Write-Host "All clips downloaded." -ForegroundColor Green }
Write-Host "Get by hand: B06, B07 (Pexels), I01-I03 (team photos), A01-A05 (your AI images), fonts, logo.png."
