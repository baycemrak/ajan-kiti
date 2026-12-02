# ajan-kiti kurulumu (Windows PowerShell 5.1+ / PowerShell 7). macOS/Linux icin kur.sh.
# Skill klasorlerini junction ile baglar (yonetici izni gerekmez), Claude alt ajanlarini kopyalar,
# ortak ilkeleri her Claude hesabinin CLAUDE.md'sine ve Codex'in AGENTS.md'sine isaretli blok olarak yazar.
# Calistirma: powershell -ExecutionPolicy Bypass -File ajan-kiti\kur.ps1 [-Paket cekirdek,tasarim] [-Kaldir]
# Not: Bu dosya bilerek ASCII tutulur; BOM'suz .ps1 Windows PowerShell 5.1'de Turkce karakteri bozar.
param(
  [string[]]$Paket = @('cekirdek', 'tasarim', 'seo'),
  [string[]]$Claude = @(),
  [switch]$Codex,
  [switch]$CodexYok,
  [switch]$Kaldir,
  [switch]$Kontrol
)
$ErrorActionPreference = 'Stop'

$Kit = Split-Path -Parent $MyInvocation.MyCommand.Path
$Basla = '<!-- ajan-kiti:basla -->'
$Bitir = '<!-- ajan-kiti:bitir -->'
$Utf8 = New-Object System.Text.UTF8Encoding($false)
$Manifest = '.ajan-kiti-manifest'
$WindowsMu = ($PSVersionTable.PSVersion.Major -lt 6) -or $IsWindows

function Get-SkillDizinleri {
  $Paket | ForEach-Object { $_ -split ',' } | ForEach-Object {
    $p = Join-Path (Join-Path $Kit 'skills') $_.Trim()
    if (-not (Test-Path $p)) { throw "Paket yok: $_" }
    Get-ChildItem -Directory $p | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
  }
}

function Test-Skilller {
  $hata = $false; $adlar = @{}
  foreach ($d in Get-SkillDizinleri) {
    $satirlar = [IO.File]::ReadAllLines((Join-Path $d.FullName 'SKILL.md'))
    $ad = $d.Name
    if ($satirlar[0] -ne '---') { Write-Host "HATA ${ad}: frontmatter yok"; $hata = $true; continue }
    $name = ($satirlar | Where-Object { $_ -match '^name:' } | Select-Object -First 1) -replace '^name:\s*', ''
    if ($name.Trim() -ne $ad) { Write-Host "HATA ${ad}: name klasor adiyla ayni degil"; $hata = $true }
    if ($ad -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*$') { Write-Host "HATA ${ad}: gecersiz ad"; $hata = $true }
    if (-not ($satirlar | Where-Object { $_ -match '^description:' })) { Write-Host "HATA ${ad}: description yok"; $hata = $true }
    if ($adlar.ContainsKey($ad)) { Write-Host "HATA ${ad}: ayni adli iki skill"; $hata = $true }
    $adlar[$ad] = $true
  }
  if (-not $hata) { Write-Host "Kontrol: $($adlar.Count) skill gecerli." }
  return (-not $hata)
}

function Get-LinkHedefi($yol) {
  $o = Get-Item -LiteralPath $yol -Force -ErrorAction SilentlyContinue
  if ($o -and $o.LinkType) { return [string]($o.Target | Select-Object -First 1) }
  return $null
}

function Test-Bizim($yol) {
  $h = Get-LinkHedefi $yol
  return ($h -and $h.StartsWith($Kit, [StringComparison]::OrdinalIgnoreCase))
}

# Hedef yoksa ya da kitin eski baglantisiysa baglar; kullanicinin kendi klasorune dokunmaz.
function Set-Baglanti($kaynak, $hedef) {
  if (Test-Path -LiteralPath $hedef) {
    if (Test-Bizim $hedef) { [IO.Directory]::Delete($hedef) }
    else { Write-Host "  atlandi (kullaniciya ait): $hedef"; return }
  }
  $tur = if ($WindowsMu) { 'Junction' } else { 'SymbolicLink' }
  New-Item -ItemType $tur -Path $hedef -Target $kaynak | Out-Null
}

# Kitten cikarilmis skill'lerin biraktigi kirik baglantilari siler.
function Remove-KirikBaglantilar($dizin) {
  if (-not (Test-Path $dizin)) { return }
  Get-ChildItem -Force $dizin | Where-Object { (Test-Bizim $_.FullName) -and -not (Test-Path (Get-LinkHedefi $_.FullName)) } |
    ForEach-Object { [IO.Directory]::Delete($_.FullName); Write-Host "  kirik baglanti silindi: $($_.FullName)" }
}

function Remove-Baglantilar($dizin) {
  if (-not (Test-Path $dizin)) { return }
  Get-ChildItem -Force $dizin | Where-Object { Test-Bizim $_.FullName } | ForEach-Object { [IO.Directory]::Delete($_.FullName) }
}

# Alt ajan dosyalari kopyalanir; hangilerinin kite ait oldugu manifestte tutulur.
function Set-Ajanlar($dizin, [bool]$sil) {
  New-Item -ItemType Directory -Force $dizin | Out-Null
  $mf = Join-Path $dizin $Manifest
  $eski = @(); if (Test-Path $mf) { $eski = [IO.File]::ReadAllLines($mf) }
  foreach ($a in $eski) { $y = Join-Path $dizin $a; if (Test-Path $y) { Remove-Item -Force $y } }
  if ($sil) { if (Test-Path $mf) { Remove-Item -Force $mf }; return }
  $yeni = @()
  foreach ($a in Get-ChildItem (Join-Path (Join-Path $Kit 'agents') 'claude') -Filter *.md) {
    $y = Join-Path $dizin $a.Name
    if (Test-Path $y) { Write-Host "  atlandi (kullaniciya ait): $y"; continue }
    Copy-Item $a.FullName $y; $yeni += $a.Name
  }
  [IO.File]::WriteAllLines($mf, [string[]]$yeni, $Utf8)
}

# Dosyadaki eski blogu siler; icerik verilirse yeni blogu sona ekler. Blogun disina dokunmaz.
function Set-Blok($dosya, $icerik) {
  $satirlar = @()
  if (Test-Path $dosya) { $satirlar = [IO.File]::ReadAllLines($dosya) }
  $kalan = New-Object System.Collections.Generic.List[string]; $icinde = $false
  foreach ($s in $satirlar) {
    if ($s -eq $Basla) { $icinde = $true; continue }
    if ($s -eq $Bitir) { $icinde = $false; continue }
    if (-not $icinde) { $kalan.Add($s) }
  }
  while ($kalan.Count -gt 0 -and $kalan[$kalan.Count - 1] -eq '') { $kalan.RemoveAt($kalan.Count - 1) }
  if ($icerik) {
    if ($kalan.Count -gt 0) { $kalan.Add('') }
    $kalan.Add($Basla)
    $kalan.Add("<!-- Bu blok ajan-kiti/kur tarafindan yonetilir; elle degisiklik sonraki kurulumda silinir. Kaynak: $Kit\global\AGENTS.md -->")
    $kalan.Add($icerik.TrimEnd())
    $kalan.Add($Bitir)
  }
  if ($kalan.Count -eq 0) { if (Test-Path $dosya) { Remove-Item -Force $dosya }; return }
  New-Item -ItemType Directory -Force (Split-Path -Parent $dosya) | Out-Null
  [IO.File]::WriteAllText($dosya, (($kalan -join "`n") + "`n"), $Utf8)
}

function Get-ClaudeDizinleri {
  if ($Claude.Count -gt 0) { return $Claude }
  # Yerel Claude Code tum masaustu hesaplarinda ayni ~/.claude'u kullanir; ~/.claude-* profillerdir.
  if ($env:CLAUDE_CONFIG_DIR) { return @($env:CLAUDE_CONFIG_DIR) }
  return @(Join-Path $HOME '.claude')
}

if ($Kontrol) { if (Test-Skilller) { exit 0 } else { exit 1 } }
if (-not $Kaldir -and -not (Test-Skilller)) { exit 1 }

$ilkeler = [IO.File]::ReadAllText((Join-Path (Join-Path $Kit 'global') 'DISIPLIN.md')) + "`n" + [IO.File]::ReadAllText((Join-Path (Join-Path $Kit 'global') 'AGENTS.md'))
$skilller = @(Get-SkillDizinleri)

foreach ($c in Get-ClaudeDizinleri) {
  $sk = Join-Path $c 'skills'
  if ($Kaldir) {
    Remove-Baglantilar $sk
    Set-Ajanlar (Join-Path $c 'agents') $true
    Set-Blok (Join-Path $c 'CLAUDE.md') $null
    Write-Host "Claude: kaldirildi -> $c"
  } else {
    New-Item -ItemType Directory -Force $sk | Out-Null
    Remove-KirikBaglantilar $sk
    foreach ($d in $skilller) { Set-Baglanti $d.FullName (Join-Path $sk $d.Name) }
    Set-Ajanlar (Join-Path $c 'agents') $false
    Set-Blok (Join-Path $c 'CLAUDE.md') $ilkeler
    Write-Host "Claude: kuruldu -> $c"
  }
}

$codexVar = $Codex -or (-not $CodexYok -and ((Test-Path (Join-Path $HOME '.codex')) -or (Get-Command codex -ErrorAction SilentlyContinue)))
if ($codexVar) {
  $ask = Join-Path (Join-Path $HOME '.codex') 'skills'
  $ag = Join-Path (Join-Path $HOME '.codex') 'AGENTS.md'
  if ($Kaldir) {
    Remove-Baglantilar $ask; Set-Blok $ag $null
    Write-Host 'Codex: kaldirildi'
  } else {
    New-Item -ItemType Directory -Force $ask | Out-Null
    Remove-KirikBaglantilar $ask
    foreach ($d in $skilller) { Set-Baglanti $d.FullName (Join-Path $ask $d.Name) }
    Set-Blok $ag $ilkeler
    Write-Host 'Codex: kuruldu -> ~\.codex\skills, ~\.codex\AGENTS.md'
  }
} else {
  Write-Host 'Codex bulunamadi; atlandi (zorlamak icin -Codex).'
}

if (-not $Kaldir) { Write-Host "Bitti. Acik oturumlari yeniden baslat. Guncelleme: git pull; ardindan bu betigi tekrar calistir." }
