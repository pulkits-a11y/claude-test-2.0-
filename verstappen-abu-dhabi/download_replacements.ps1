# Verstappen reel: replacements for the clips that failed (geo-blocked beIN uploads etc.)
# Run from the same folder as download_broll.ps1:
#   Set-ExecutionPolicy -Scope Process Bypass; .\download_replacements.ps1
# Each slot tries its links in order and keeps the first that works. Skips slots you already have.
# B11 / B25 (2026 race) are no longer needed: B14 (TSN extended highlights) covers them.

$ErrorActionPreference = "Continue"
$out = Join-Path $PSScriptRoot "broll"
New-Item -ItemType Directory -Force -Path $out | Out-Null

$slots = [ordered]@{
  # Antonelli becomes champion, Mexico City 2026 (L05)
  "B19" = @("https://www.youtube.com/watch?v=1vcExkEHvP8",
            "https://www.youtube.com/watch?v=UjslcRGhlK0",
            "https://www.youtube.com/watch?v=RSikoZ6p7X0")
  # Antonelli celebrations / podium with Max and Hamilton (L05, L06)
  "B20" = @("https://www.youtube.com/watch?v=TGD-7OEe70Y",
            "https://www.youtube.com/watch?v=ABLzs2wp3M0",
            "https://www.youtube.com/watch?v=oNWNW8CGdXc")
  # Max wins Abu Dhabi 2020 (L07)
  "B38" = @("https://www.youtube.com/watch?v=7ZA45wO-dsI",
            "https://www.youtube.com/watch?v=6FmXOi67e-Q",
            "https://www.youtube.com/watch?v=aOsoZ9Sf5Tc")
  # Max wins Abu Dhabi 2021 (L07). R01 already has 2021 footage, so this one is optional.
  "B39" = @("https://www.youtube.com/watch?v=3t7RkbMWtGA",
            "https://www.youtube.com/watch?v=mk93xwElKsk")
  # Max wins Abu Dhabi 2025 (L07)
  "B42" = @("https://www.youtube.com/watch?v=yWB5hMDAi7s",
            "https://www.youtube.com/watch?v=MyFpZJxmzM4",
            "https://www.youtube.com/watch?v=92gaqQ4_dAE",
            "https://www.youtube.com/watch?v=S-LMSpzlnc0")
}

$failed = @()
foreach ($id in $slots.Keys) {
  $file = Join-Path $out "$id.mp4"
  if (Test-Path $file) { Write-Host "skip $id (exists)"; continue }
  foreach ($url in $slots[$id]) {
    Write-Host "trying $id  $url"
    yt-dlp -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b" --merge-output-format mp4 -o $file $url
    if (Test-Path $file) { Write-Host "got $id from $url" -ForegroundColor Green; break }
  }
  if (-not (Test-Path $file)) { $failed += $id }
}

Write-Host ""
if ($failed.Count) { Write-Host "STILL MISSING: $($failed -join ', ')" -ForegroundColor Red }
else { Write-Host "All replacements downloaded." -ForegroundColor Green }
Write-Host "Upload the new files to the broll folder in Drive."
