# ajan-kiti kurulumu (Windows PowerShell 5.1+ / PowerShell 7). macOS/Linux icin kur.sh.
# Skill klasorlerini junction ile baglar (yonetici izni gerekmez), Claude alt ajanlarini kopyalar,
# ortak ilkeleri her Claude hesabinin CLAUDE.md'sine ve Codex'in AGENTS.md'sine isaretli blok olarak yazar.
# Calistirma: powershell -ExecutionPolicy Bypass -File ajan-kiti\kur.ps1 [-Paket cekirdek,tasarim] [-Kaldir]
# Not: Bu dosya bilerek ASCII tutulur; BOM'suz .ps1 Windows PowerShell 5.1'de Turkce karakteri bozar.
param(
  [string[]]$Paket = @('cekirdek', 'tasarim', 'seo', 'youtube', 'video'),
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

# Dizin girdisinin kendisi. Ust dizin listelenir: hedefi silinmis (kirik) baglanti da boylece gorulur;
# Test-Path / Get-Item kirik baglantida "yok" diyebilir.
function Get-Oge($yol) {
  $ust = Split-Path -Parent $yol
  $ad = Split-Path -Leaf $yol
  if (-not (Test-Path -LiteralPath $ust)) { return $null }
  return Get-ChildItem -Force -LiteralPath $ust | Where-Object { $_.Name -eq $ad } | Select-Object -First 1
}

function Get-LinkHedefi($yol) {
  $o = Get-Oge $yol
  if ($o -and $o.LinkType) { return [string]($o.Target | Select-Object -First 1) }
  return $null
}

function Test-Kirik($yol) {
  $h = Get-LinkHedefi $yol
  return ($h -and -not (Test-Path -LiteralPath $h))
}

# Baglanti bizim mi: bu kitin icine gidiyor (onek ayracla biter: ajan-kiti-fork bizim degildir), ya da kirik ve
# hedef yolu kitin duzeninde (tam yol ...\skills\<kitteki paket>\<baglantinin adi>): kit tasindiysa eski
# baglantilar boyle kalir. Baska bir kit kopyasina giden canli baglanti ve kullanicinin kendi kirik baglantisi
# (takili olmayan disk, silinmis klasor) bizim degildir.
function Test-Bizim($yol) {
  $h = Get-LinkHedefi $yol
  if (-not $h) { return $false }
  $onek = $Kit.TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
  if ($h.StartsWith($onek, [StringComparison]::OrdinalIgnoreCase)) { return $true }
  if (Test-Path -LiteralPath $h) { return $false }
  if (-not [IO.Path]::IsPathRooted($h)) { return $false }
  $parca = @($h -split '[\\/]' | Where-Object { $_ -ne '' })
  if ($parca.Count -lt 3) { return $false }
  if ($parca[-1] -ne (Split-Path -Leaf $yol) -or $parca[-3] -ne 'skills') { return $false }
  $paketler = @(Get-ChildItem -Directory (Join-Path $Kit 'skills') | ForEach-Object { $_.Name })
  return ($paketler -contains $parca[-2])
}

$script:Baglanan = 0
$script:Atlanan = 0
$script:Hata = $false

# Hedef yoksa ya da bizim baglantimizsa baglar; kullanicinin kendi klasorune dokunmaz.
function Set-Baglanti($kaynak, $hedef) {
  if (Get-Oge $hedef) {
    if (Test-Bizim $hedef) { [IO.Directory]::Delete($hedef) }
    elseif (Test-Kirik $hedef) { Write-Host "  atlandi (kullaniciya ait kirik baglanti): $hedef"; $script:Atlanan++; return }
    else { Write-Host "  atlandi (kullaniciya ait): $hedef"; $script:Atlanan++; return }
  }
  $tur = if ($WindowsMu) { 'Junction' } else { 'SymbolicLink' }
  New-Item -ItemType $tur -Path $hedef -Target $kaynak | Out-Null
  $script:Baglanan++
}

# Bizim kirik baglantilarimizi siler: kitten cikarilmis skill'lerin ve tasinmis kitin biraktiklari.
function Remove-KirikBaglantilar($dizin) {
  if (-not (Test-Path $dizin)) { return }
  foreach ($o in @(Get-ChildItem -Force $dizin | Where-Object { Test-Kirik $_.FullName })) {
    if (Test-Bizim $o.FullName) { [IO.Directory]::Delete($o.FullName); Write-Host "  kirik baglanti silindi: $($o.FullName)" }
    else { Write-Host "  atlandi (kullaniciya ait kirik baglanti): $($o.FullName)" }
  }
}

function Remove-Baglantilar($dizin) {
  if (-not (Test-Path $dizin)) { return }
  foreach ($o in @(Get-ChildItem -Force $dizin)) {
    if (Test-Bizim $o.FullName) { [IO.Directory]::Delete($o.FullName) }
    elseif (Test-Kirik $o.FullName) { Write-Host "  atlandi (kullaniciya ait kirik baglanti): $($o.FullName)" }
  }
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
# Dosyanin satir sonu (CRLF ya da LF) korunur. Baslangic isareti var, bitis yoksa, blok kapanmadan ikinci
# baslangic geliyorsa ya da dosya okunamiyorsa dosyaya dokunmaz, $false doner.
function Set-Blok($dosya, $icerik) {
  $ayir = "`r`n|`n|`r"
  $satirlar = @(); $ss = "`n"
  if (Test-Path -LiteralPath $dosya) {
    try { $metin = [IO.File]::ReadAllText($dosya) }
    catch { Write-Host "HATA: $dosya okunamadi (izinlerini denetle): $($_.Exception.Message) Dosyaya dokunulmadi."; return $false }
    if ($metin.Contains("`r`n")) { $ss = "`r`n" }
    $satirlar = $metin -split $ayir
  }
  $kalan = New-Object System.Collections.Generic.List[string]; $icinde = $false
  foreach ($s in $satirlar) {
    if ($s -eq $Basla) {
      if ($icinde) {
        Write-Host "HATA: $dosya icinde iki `"$Basla`" satiri ic ice: ilk blok kapanmadan ikincisi basliyor; aradaki satirlarin kime ait oldugu bilinmiyor."
        Write-Host "  Dosyaya dokunulmadi. Kendi satirlarini blogun disina tasi, fazladan baslangic satirini sil, sonra yeniden calistir."
        return $false
      }
      $icinde = $true; continue
    }
    if ($s -eq $Bitir) { $icinde = $false; continue }
    if (-not $icinde) { $kalan.Add($s) }
  }
  if ($icinde) {
    Write-Host "HATA: $dosya icinde `"$Basla`" var ama `"$Bitir`" satiri yok; blogun bittigi yer bilinmiyor."
    Write-Host "  Dosyaya dokunulmadi. Blogun son satirindan sonra `"$Bitir`" satirini ekle (ya da eski blogu elle sil), sonra yeniden calistir."
    return $false
  }
  while ($kalan.Count -gt 0 -and $kalan[$kalan.Count - 1] -eq '') { $kalan.RemoveAt($kalan.Count - 1) }
  if ($icerik) {
    if ($kalan.Count -gt 0) { $kalan.Add('') }
    $kalan.Add($Basla)
    $kalan.Add("<!-- Bu blok ajan-kiti/kur tarafindan yonetilir; elle degisiklik sonraki kurulumda silinir. Kaynak: $Kit\global\AGENTS.md -->")
    foreach ($s in ($icerik.TrimEnd() -split $ayir)) { $kalan.Add($s) }
    $kalan.Add($Bitir)
  }
  if ($kalan.Count -eq 0) { if (Test-Path -LiteralPath $dosya) { Remove-Item -Force -LiteralPath $dosya }; return $true }
  New-Item -ItemType Directory -Force (Split-Path -Parent $dosya) | Out-Null
  [IO.File]::WriteAllText($dosya, (($kalan -join $ss) + $ss), $Utf8)
  return $true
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
$skilller = @(); if (-not $Kaldir) { $skilller = @(Get-SkillDizinleri) }  # kaldirmaya paket listesi gerekmez

foreach ($c in Get-ClaudeDizinleri) {
  $sk = Join-Path $c 'skills'
  if ($Kaldir) {
    Remove-Baglantilar $sk
    Set-Ajanlar (Join-Path $c 'agents') $true
    if (-not (Set-Blok (Join-Path $c 'CLAUDE.md') $null)) { $script:Hata = $true }
    Write-Host "Claude: kaldirildi -> $c"
  } else {
    New-Item -ItemType Directory -Force $sk | Out-Null
    Remove-KirikBaglantilar $sk
    foreach ($d in $skilller) { Set-Baglanti $d.FullName (Join-Path $sk $d.Name) }
    Set-Ajanlar (Join-Path $c 'agents') $false
    if (-not (Set-Blok (Join-Path $c 'CLAUDE.md') $ilkeler)) { $script:Hata = $true }
    Write-Host "Claude: kuruldu -> $c"
  }
}

$codexVar = $Codex -or (-not $CodexYok -and ((Test-Path (Join-Path $HOME '.codex')) -or (Get-Command codex -ErrorAction SilentlyContinue)))
if ($codexVar) {
  $ask = Join-Path (Join-Path $HOME '.codex') 'skills'
  $ag = Join-Path (Join-Path $HOME '.codex') 'AGENTS.md'
  if ($Kaldir) {
    Remove-Baglantilar $ask
    if (-not (Set-Blok $ag $null)) { $script:Hata = $true }
    Write-Host 'Codex: kaldirildi'
  } else {
    New-Item -ItemType Directory -Force $ask | Out-Null
    Remove-KirikBaglantilar $ask
    foreach ($d in $skilller) { Set-Baglanti $d.FullName (Join-Path $ask $d.Name) }
    if (-not (Set-Blok $ag $ilkeler)) { $script:Hata = $true }
    Write-Host 'Codex: kuruldu -> ~\.codex\skills, ~\.codex\AGENTS.md'
  }
} else {
  Write-Host 'Codex bulunamadi; atlandi (zorlamak icin -Codex).'
}

if ($script:Atlanan -gt 0) {
  Write-Host "UYARI: $($script:Atlanan) skill baglantisi atlandi (yerinde kullaniciya ait klasor ya da baska yere giden baglanti var; yukaridaki 'atlandi' satirlari)."
  if ($script:Baglanan -eq 0) { Write-Host 'HATA: hicbir skill baglanamadi.'; $script:Hata = $true }
}
if ($script:Hata) {
  Write-Host 'Tamamlanmadi: yukaridaki HATA satirlarini gider, sonra yeniden calistir.'
  exit 1
}
if (-not $Kaldir) { Write-Host "Bitti. Acik oturumlari yeniden baslat. Guncelleme: git pull; ardindan bu betigi tekrar calistir." }
