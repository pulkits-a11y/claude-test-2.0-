# Wispr Flow x Doorlist - B-roll downloader (Windows PowerShell)
# Downloads every video in the edit plan's B-roll list (section 14) at up to 1080p MP4,
# names each file by its number (B01.mp4 ...), skips files that already exist,
# and lists anything that failed at the end. Safe to re-run.

$ErrorActionPreference = 'Continue'
$out = Join-Path $PSScriptRoot 'broll'
New-Item -ItemType Directory -Force -Path $out | Out-Null

# ---- Videos (yt-dlp) ----
$videos = [ordered]@{
  'B01' = 'https://www.youtube.com/watch?v=rST4XroIHoE'   # Penn State frat party - crowd at the door
  'B02' = 'https://www.youtube.com/watch?v=mrDrgiEexnk'   # WUVA Back on Rugby - porches
  'B03' = 'https://www.youtube.com/watch?v=kuXik07O200'   # Best UVA Party vlog - crowd (used twice)
  'B04' = 'https://www.youtube.com/watch?v=9KqGpxtsawc'   # Wispr Flow - Break up with your keyboard
  'B07' = 'https://www.youtube.com/watch?v=4UhoqiLH-tg'   # Aerial Charlottesville/UVA - Rotunda at 0:01
  'B08' = 'https://www.youtube.com/watch?v=x5tP4FYA2q8'   # Drone UVA Rotunda (Minpin)
  'B09' = 'https://youtube.com/watch?v=vraVE1JVLdI'       # UVA 4K walking tour - Lawn colonnade
  'B10' = 'https://www.youtube.com/watch?v=geL1mH1MVD8'   # Bloomsburg Block Party - wristbands
  'B11' = 'https://www.youtube.com/shorts/kWHaYbXKLno'    # QR scan at the door
  'B12' = 'https://www.youtube.com/watch?v=9goL9jr2dHw'   # TixFox QR scan (backup)
  'B13' = 'https://www.youtube.com/watch?v=ChwDOP7nsC8'   # Ohio State drone
  'B14' = 'https://www.youtube.com/watch?v=ns9B_EDms5A'   # Alabama drone
  'B15' = 'https://www.youtube.com/watch?v=5t6Vow7-kGo'   # Harvard aerial
  'B16' = 'https://www.pexels.com/video/students-walking-in-hallway-6209372/'   # Pexels hallway
  'B17' = 'https://www.youtube.com/watch?v=x6XJIbRksgI'   # Intro to Wispr Flow
  'B18' = 'https://www.youtube.com/watch?v=0sCaK_7cDO0'   # Wispr Flow takes on India (backup)
  'B19' = 'https://www.youtube.com/watch?v=3coBYE4QQM8'   # Wispr Flow + Cursor
  'B20' = 'https://www.youtube.com/watch?v=tHFhL9XR5b4'   # Wispr Flow on iPhone
  'B21' = 'https://www.youtube.com/watch?v=cw_NRHMOPtw'   # ElevenLabs Scribe v3
  'B22' = 'https://www.youtube.com/watch?v=a9rfeYBHdac'   # Deepgram Nova-3
  'B23' = 'https://www.youtube.com/watch?v=5QHm0l38MlA'   # Canto-2
  'B24' = 'https://www.youtube.com/watch?v=azWX0EesDzQ'   # OpenAI gpt-4o-transcribe
  'B26' = 'https://www.youtube.com/watch?v=LjU89rZa8HQ'   # NVIDIA HGX B200 server
  'B27' = 'https://www.youtube.com/shorts/u3MhXnNou2Y'    # ElevenLabs $180M
  'B28' = 'https://www.youtube.com/shorts/EpAK1XEvzVE'    # Cartesia $100M
  'B29' = 'https://www.youtube.com/watch?v=GEfWdGL9iBI'   # Gradium $70M
  'B32' = 'https://www.youtube.com/watch?v=vTZH99D92xQ'   # Tanay at Cerebral Valley
  'B33' = 'https://www.youtube.com/watch?v=PIa9BsFkhD4'   # Behind the scenes $2B launch
  'B34' = 'https://www.youtube.com/watch?v=aLnwyBGSdvY'   # Week in the life $2B CEO
  'B35' = 'https://www.youtube.com/watch?v=C58VfNfG2t0'   # Tanay - Lightspeed interview
  'B37' = 'https://www.youtube.com/watch?v=yUO4jZxRdD4'   # Bloomberg - OpenAI buys io
  'B44' = 'https://www.youtube.com/watch?v=GBzzuwZsMAM'   # Brex - David Roselle
  'B46' = 'https://www.pexels.com/video/a-man-in-blue-suit-holding-a-burning-money-15147108/'  # Pexels burning money
  'B47' = 'https://www.pexels.com/video/close-up-view-of-a-sand-timer-1196530/'                # Pexels sand timer
  'B48' = 'https://www.youtube.com/shorts/PsQfIhRsdLg'    # The Verge - Humane shutting down
  'B49' = 'https://www.youtube.com/watch?v=a4fG4HqGJvo'   # UVA Final Exercises 2026 (used twice)
  'B50' = 'https://www.youtube.com/watch?v=lIuuIDphhSE'   # Lighting of the Lawn 2025
  'B53' = 'https://www.youtube.com/watch?v=e5OL-6XBuMs'   # Lighting of the Lawn drone show
}

# ---- Images (direct links) ----
$images = [ordered]@{
  'B05' = @{ url = 'https://cdn.prod.website-files.com/682f84b3838c89f8ff7667db/68d427f5e3a837706e390bde_logo-symbol-light.png'; ext = 'png' }
  'B06' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/47/a2/69/47a269ea-6d40-4c9d-de7d-da0cf83865cf/AppIcon-0-0-1x_U007emarketing-0-11-0-85-220.png/1200x630wa.png'; ext = 'png' }
  'B25' = @{ url = 'https://cdn.prod.website-files.com/682fa12727f78b943ed45584/6a7b84d235d49c9c4c471e9d_before-after-error.png'; ext = 'png' }
  'B36' = @{ url = 'https://cdn.prod.website-files.com/682f84b3838c89f8ff7667db/68d421228a0d64552305c492_Tanay%20headshot%20v2.webp'; ext = 'jpg' }
  'B38' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/8b/36/42/8b36426b-4f32-6e04-1e10-8e391eaf65dc/SS1.jpg/600x1300bb.webp'; ext = 'jpg' }
  'B39' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/71/66/2a/71662ae6-f91b-92e3-2687-2edc7acf2b05/SS2.jpg/600x1300bb.webp'; ext = 'jpg' }
  'B40' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource211/v4/d1/c7/6c/d1c76c1c-4a73-4c2c-f731-2876d80ad355/SS3.jpg/600x1300bb.webp'; ext = 'jpg' }
  'B41' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource211/v4/4b/f5/de/4bf5ded8-79d5-dd23-2b8e-2c5e52636765/SS4.jpg/600x1300bb.webp'; ext = 'jpg' }
  'B42' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource221/v4/d6/c5/d1/d6c5d1d7-b510-125c-814d-63b4458d2294/SS5.jpg/600x1300bb.webp'; ext = 'jpg' }
  'B43' = @{ url = 'https://is1-ssl.mzstatic.com/image/thumb/PurpleSource211/v4/39/44/53/3944535c-deff-3617-542a-159461237f8b/SS6.jpg/600x1300bb.webp'; ext = 'jpg' }
}

$format = 'bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*[height<=1080]+ba/b[height<=1080]/b'
$failed = New-Object System.Collections.Generic.List[string]
$done = @{}   # url -> file already downloaded this run (a shared source is downloaded once, then copied)

foreach ($id in $videos.Keys) {
  $url  = $videos[$id]
  $dest = Join-Path $out "$id.mp4"
  if (Test-Path $dest) { Write-Host "skip  $id (already there)"; $done[$url] = $dest; continue }
  if ($done.ContainsKey($url)) { Copy-Item $done[$url] $dest; Write-Host "copy  $id"; continue }
  Write-Host "get   $id  $url"
  yt-dlp --no-playlist -f $format --merge-output-format mp4 -o (Join-Path $out "$id.%(ext)s") $url
  if (($LASTEXITCODE -eq 0) -and (Test-Path $dest)) { $done[$url] = $dest }
  else { $failed.Add("$id  $url") }
}

foreach ($id in $images.Keys) {
  $img  = $images[$id]
  $dest = Join-Path $out ("$id." + $img.ext)
  if (Test-Path $dest) { Write-Host "skip  $id (already there)"; continue }
  Write-Host "get   $id  (image)"
  $tmp = Join-Path $out "$id.download"
  try {
    Invoke-WebRequest -Uri $img.url -OutFile $tmp -UseBasicParsing
    if ($img.url -match '\.webp$') {
      ffmpeg -y -loglevel error -i $tmp -q:v 2 $dest      # convert webp to jpg
      Remove-Item $tmp
    } else {
      Move-Item $tmp $dest
    }
    if (-not (Test-Path $dest)) { $failed.Add("$id  $($img.url)") }
  } catch {
    if (Test-Path $tmp) { Remove-Item $tmp }
    $failed.Add("$id  $($img.url)")
  }
}

Write-Host ""
Write-Host "Saved to: $out"
if ($failed.Count -gt 0) {
  Write-Host "FAILED ($($failed.Count)):" -ForegroundColor Yellow
  $failed | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
} else {
  Write-Host "All downloads finished." -ForegroundColor Green
}
Write-Host ""
Write-Host "Get these by hand (not covered by this script):"
Write-Host "  B30  Screenshot of the TechCrunch headline: Wispr raises `$280M at `$2B"
Write-Host "  B31  Pixabay 'money burning' (backup) - pick a clip on pixabay.com/videos/search/money%20burning/"
Write-Host "  B45  A Doorlist TikTok clip (tiktok.com/@doorlist) - a campus party or door scan"
Write-Host "  B51  Your screenshot of Tanay's LinkedIn post"
Write-Host "  B52  WVTF article photo of David Roselle (backup)"
