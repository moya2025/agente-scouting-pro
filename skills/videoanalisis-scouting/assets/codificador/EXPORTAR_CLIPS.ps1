<#
.SYNOPSIS
  Corta y rotula los clips de eventos.csv y monta listas por fase y el videoinforme.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\EXPORTAR_CLIPS.ps1 -Csv .\eventos.csv -Video .\partido.mp4

.EXAMPLE
  .\EXPORTAR_CLIPS.ps1 -Csv .\eventos.csv -Video .\partido.mp4 -Agrupar etiqueta -Titulo "Salaverri vs CF Meseta"

.NOTES
  Requiere ffmpeg (en el PATH o en .\ffmpeg\bin\ffmpeg.exe). Exporta eventos aceptados, corregidos y manuales;
  los pendientes solo con -IncluirPendientes y los rechazados nunca. Compatible con Windows PowerShell 5.1 y PowerShell 7.
#>
param(
    [string]$Csv = "",
    [string]$Video = "",
    [string]$Salida = "",
    [ValidateSet("fase", "etiqueta", "jugador")][string]$Agrupar = "fase",
    [switch]$IncluirPendientes,
    [string]$Titulo = ""
)
$ErrorActionPreference = "Stop"
$INV = [Globalization.CultureInfo]::InvariantCulture
$NAVY = "0x111b2e"; $GOLD = "0xd8b46b"
$UTF8 = New-Object System.Text.UTF8Encoding($false)

function Escribe-Linea($msg, $color = "Gray") { Write-Host $msg -ForegroundColor $color }

# ---------- ffmpeg ----------
$ffmpeg = $null
$cmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($cmd) { $ffmpeg = $cmd.Path }
elseif (Test-Path (Join-Path $PSScriptRoot "ffmpeg\bin\ffmpeg.exe")) { $ffmpeg = Join-Path $PSScriptRoot "ffmpeg\bin\ffmpeg.exe" }
if (-not $ffmpeg) {
    Escribe-Linea "No encuentro ffmpeg." "Red"
    Escribe-Linea "Opción 1: abre PowerShell y ejecuta:  winget install Gyan.FFmpeg   (luego cierra y abre la ventana)" "Yellow"
    Escribe-Linea "Opción 2: descarga el ZIP 'release essentials' de https://www.gyan.dev/ffmpeg/builds/ y descomprímelo en una carpeta 'ffmpeg' junto a este script." "Yellow"
    exit 2
}

# ---------- utilidades ----------
function Num([string]$s, [double]$def = [double]::NaN) {
    if ($null -eq $s) { return $def }
    $s = $s.Trim().Replace(",", ".")
    if ($s -eq "") { return $def }
    if ($s.Contains(":")) {
        $p = $s.Split(":") | ForEach-Object { [double]::Parse($_, $INV) }
        if ($p.Count -eq 3) { return $p[0] * 3600 + $p[1] * 60 + $p[2] } else { return $p[0] * 60 + $p[1] }
    }
    return [double]::Parse($s, $INV)
}
function F3([double]$x) { return $x.ToString("0.###", $INV) }
function Slug([string]$s, [int]$n = 40) {
    $d = $s.Normalize([Text.NormalizationForm]::FormD)
    $sb = New-Object System.Text.StringBuilder
    foreach ($c in $d.ToCharArray()) {
        if ([Globalization.CharUnicodeInfo]::GetUnicodeCategory($c) -ne [Globalization.UnicodeCategory]::NonSpacingMark) { [void]$sb.Append($c) }
    }
    $r = ($sb.ToString() -replace "[^A-Za-z0-9]+", "_").Trim("_")
    if ($r -eq "") { $r = "x" }
    if ($r.Length -gt $n) { $r = $r.Substring(0, $n) }
    return $r
}
function Texto($tmp, $nombre, $texto) { [IO.File]::WriteAllText((Join-Path $tmp $nombre), $texto, $UTF8); return $nombre }
function Ejecuta-Ffmpeg([string[]]$argumentos, $cwd) {
    Push-Location $cwd
    try {
        $todos = @("-hide_banner", "-loglevel", "error", "-y") + $argumentos
        & $ffmpeg @todos
        if ($LASTEXITCODE -ne 0) { throw "ffmpeg terminó con error ($LASTEXITCODE)" }
    } finally { Pop-Location }
}
function Filtro-Clip($a, $b) {
    return "scale=1280:720:force_original_aspect_ratio=decrease," +
    "pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=$NAVY,fps=25,format=yuv420p," +
    "drawbox=x=0:y=ih-90:w=iw:h=90:color=$NAVY@0.85:t=fill," +
    "drawbox=x=0:y=ih-90:w=8:h=90:color=${GOLD}:t=fill," +
    "drawtext=fontfile=font.ttf:textfile=${a}:expansion=none:x=30:y=h-74:fontsize=30:fontcolor=$GOLD," +
    "drawtext=fontfile=font.ttf:textfile=${b}:expansion=none:x=30:y=h-34:fontsize=20:fontcolor=white"
}
function Filtro-Cartela($a, $b) {
    return "drawbox=x=(iw-160)/2:y=ih/2-70:w=160:h=4:color=${GOLD}:t=fill," +
    "drawtext=fontfile=font.ttf:textfile=${a}:expansion=none:x=(w-tw)/2:y=h/2-40:fontsize=54:fontcolor=$GOLD," +
    "drawtext=fontfile=font.ttf:textfile=${b}:expansion=none:x=(w-tw)/2:y=h/2+40:fontsize=26:fontcolor=white"
}
function Cartela($tmp, $salida, $titulo, $sub, [double]$seg = 2.5) {
    $a = Texto $tmp "c_a.txt" $titulo; $b = Texto $tmp "c_b.txt" $sub
    Ejecuta-Ffmpeg @("-f", "lavfi", "-i", "color=c=${NAVY}:s=1280x720:d=$(F3 $seg):r=25", "-vf", (Filtro-Cartela $a $b),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-an", $salida) $tmp
}
function Concat($tmp, $piezas, $salida) {
    $lineas = $piezas | ForEach-Object { "file '" + ((Resolve-Path $_).Path -replace "\\", "/") + "'" }
    [IO.File]::WriteAllText((Join-Path $tmp "lista.txt"), (($lineas -join "`n") + "`n"), $UTF8)
    Ejecuta-Ffmpeg @("-f", "concat", "-safe", "0", "-i", "lista.txt", "-c", "copy", $salida) $tmp
}
function Plural([int]$n, $uno, $varios) { if ($n -eq 1) { "$n $uno" } else { "$n $varios" } }

# ---------- entrada (si no se pasan, se eligen con el explorador) ----------
function Elige-Archivo($titulo, $filtro) {
    Add-Type -AssemblyName System.Windows.Forms
    $d = New-Object System.Windows.Forms.OpenFileDialog
    $d.Title = $titulo; $d.Filter = $filtro; $d.InitialDirectory = $PSScriptRoot
    if ($d.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) { return $d.FileName }
    return ""
}
if ($Csv -eq "") { $Csv = Elige-Archivo "Elige el eventos.csv exportado del codificador" "CSV (*.csv)|*.csv" }
if ($Video -eq "") { $Video = Elige-Archivo "Elige el vídeo del partido" "Vídeo (*.mp4;*.mov;*.mkv;*.m4v)|*.mp4;*.mov;*.mkv;*.m4v|Todos (*.*)|*.*" }
if ($Csv -eq "" -or $Video -eq "") { Escribe-Linea "Cancelado: hace falta el CSV y el vídeo." "Yellow"; exit 1 }
if (-not (Test-Path $Csv)) { Escribe-Linea "No existe el CSV: $Csv" "Red"; exit 1 }
if (-not (Test-Path $Video)) { Escribe-Linea "No existe el vídeo: $Video" "Red"; exit 1 }
$Csv = (Resolve-Path $Csv).Path; $Video = (Resolve-Path $Video).Path
$primera = (Get-Content -Path $Csv -TotalCount 1 -Encoding UTF8)
$sep = ";"; if (($primera.Split(",").Count) -gt ($primera.Split(";").Count)) { $sep = "," }
$filas = @(Import-Csv -Path $Csv -Delimiter $sep -Encoding UTF8)
$ok = @("aceptado", "corregido", "manual", "")
if ($IncluirPendientes) { $ok += "pendiente" }
$evs = @($filas | Where-Object { $ok -contains ("" + $_.estado).Trim().ToLower() } | Sort-Object { Num $_.tc_inicio 0 })
if ($evs.Count -eq 0) { Escribe-Linea "No hay eventos validados en el CSV (los pendientes y rechazados no se exportan)." "Yellow"; exit 1 }

if ($Salida -eq "") { $Salida = Join-Path (Split-Path $Csv -Parent) (([IO.Path]::GetFileNameWithoutExtension($Video)) + "_clips") }
foreach ($d in @("clips", "listas", "_tmp")) { New-Item -ItemType Directory -Force -Path (Join-Path $Salida $d) | Out-Null }
$Salida = (Resolve-Path $Salida).Path
$tmp = Join-Path $Salida "_tmp"
$fuente = @("$env:WINDIR\Fonts\segoeuib.ttf", "$env:WINDIR\Fonts\arialbd.ttf") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $fuente) { Escribe-Linea "No encuentro Segoe UI Bold ni Arial Bold en Windows\Fonts." "Red"; exit 1 }
Copy-Item $fuente (Join-Path $tmp "font.ttf") -Force

# ---------- clips ----------
$indice = New-Object System.Collections.ArrayList
$grupos = [ordered]@{}
$total = $evs.Count; $i = 0
foreach ($f in $evs) {
    $i++
    $ti = Num $f.tc_inicio 0; $tf = Num $f.tc_fin 0
    if ($tf -le $ti) { $tf = $ti + 8 }
    $etq = ("" + $f.etiqueta).Trim(); $sig = ("" + $f.signo).Trim()
    if ($sig -eq "-") { $sig = [string][char]0x2212 }
    $quien = (@(("" + $f.dorsal).Trim(), ("" + $f.jugador).Trim()) | Where-Object { $_ -ne "" }) -join " "
    $partes = @($quien)
    if (("" + $f.minuto_juego).Trim() -ne "") { $partes += "min " + $f.minuto_juego.Trim() }
    $partes += ("" + $f.equipo).Trim(); $partes += ("" + $f.contexto).Trim()
    $lineaB = (@($partes | Where-Object { $_ -ne "" }) -join " · ")
    if ($lineaB -eq "") { $lineaB = "" + $f.partido }
    $ta = Texto $tmp ("a_{0:D3}.txt" -f $i) (("$etq  $sig").Trim())
    $tb = Texto $tmp ("b_{0:D3}.txt" -f $i) $lineaB
    $min = ("" + $f.minuto_juego).Trim(); if ($min -eq "") { $min = F3 $ti }
    $nombre = "{0:D3}_{1}_{2}.mp4" -f $i, (Slug $min 8), (Slug $etq)
    $destino = Join-Path (Join-Path $Salida "clips") $nombre
    Escribe-Linea ("[{0}/{1}] {2} {3}  {4}–{5} s" -f $i, $total, $etq, $sig, (F3 $ti), (F3 $tf))
    Ejecuta-Ffmpeg @("-ss", (F3 $ti), "-i", $Video, "-t", (F3 ($tf - $ti)), "-vf", (Filtro-Clip $ta $tb),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "25", "-an", $destino) $tmp
    switch ($Agrupar) { "fase" { $clave = ("" + $f.fase).Trim() } "etiqueta" { $clave = $etq } "jugador" { $clave = $quien } }
    if ($clave -eq "") { $clave = "Sin clasificar" }
    if (-not $grupos.Contains($clave)) { $grupos[$clave] = New-Object System.Collections.ArrayList }
    [void]$grupos[$clave].Add($destino)
    [void]$indice.Add([pscustomobject]@{
            clip = "clips/$nombre"; minuto = $f.minuto_juego; fase = $f.fase; etiqueta = $etq; signo = $sig
            jugador = $quien; estado = $f.estado; descripcion = $f.descripcion; grupo = $clave
        })
}

# ---------- listas y videoinforme ----------
$partido = ("" + $filas[0].partido).Trim()
$sub = (@($partido, ("" + $filas[0].fecha).Trim()) | Where-Object { $_ -ne "" }) -join " · "
if ($sub -eq "") { $sub = [IO.Path]::GetFileNameWithoutExtension($Video) }
if ($Titulo -eq "") { $Titulo = "VIDEOINFORME" }
$portada = Join-Path $tmp "00_portada.mp4"
Cartela $tmp $portada $Titulo $sub 3
$piezas = @($portada)
$n = 0
foreach ($g in $grupos.Keys) {
    $n++
    $clips = @($grupos[$g])
    $pos = @($indice | Where-Object { $_.grupo -eq $g -and $_.signo -eq "+" }).Count
    $neg = @($indice | Where-Object { $_.grupo -eq $g -and $_.signo -eq [string][char]0x2212 }).Count
    $c = Join-Path $tmp ("cartela_{0:D2}.mp4" -f $n)
    Cartela $tmp $c $g.ToUpper() ((Plural $clips.Count "acción" "acciones") + " · " + (Plural $pos "positiva" "positivas") + " · " + (Plural $neg "negativa" "negativas"))
    $lista = Join-Path (Join-Path $Salida "listas") ("{0:D2}_{1}.mp4" -f $n, (Slug $g))
    Concat $tmp (@($c) + $clips) $lista
    $piezas += $lista
    Escribe-Linea ("Lista: {0} ({1})" -f (Split-Path $lista -Leaf), (Plural $clips.Count "clip" "clips")) "Cyan"
}
$final = Join-Path $Salida "videoinforme.mp4"
Concat $tmp $piezas $final

$indice | Select-Object clip, minuto, fase, etiqueta, signo, jugador, estado, descripcion |
    Export-Csv -Path (Join-Path $Salida "indice_clips.csv") -Delimiter ";" -NoTypeInformation -Encoding UTF8
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
Escribe-Linea ""
Escribe-Linea ("Listo: {0}, {1} y videoinforme en {2}" -f (Plural $indice.Count "clip" "clips"), (Plural $grupos.Count "lista" "listas"), $Salida) "Green"
