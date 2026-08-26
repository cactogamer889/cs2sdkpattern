# export-site.ps1 — gera o site standalone do SDK numa pasta.
# O index.html fica autocontido (dados embutidos em EMBEDDED), abre até via file://
# Uso:  pwsh scripts/export-site.ps1 [include-dir] [out-dir]

param(
    [string]$IncludeDir = "include",
    [string]$OutDir = "site_export"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

if (-not (Test-Path (Join-Path $IncludeDir "manifest.json"))) {
    $alt = Join-Path $root $IncludeDir
    if (Test-Path (Join-Path $alt "manifest.json")) { $IncludeDir = $alt }
    else { $alt = Join-Path $root "target/release/include"; if (Test-Path (Join-Path $alt "manifest.json")) { $IncludeDir = $alt } }
}
Write-Host "data:    $IncludeDir"
Write-Host "output:  $OutDir"

$template = Get-Content (Join-Path $root "src/site/template.html") -Raw

function ReadJson($rel) {
    $p = Join-Path $IncludeDir $rel
    if (Test-Path $p) { return (Get-Content $p -Raw) }
    return "null"
}

# comparison.json vive fora do include
$cmpPath = Join-Path $root "comparison/comparison.json"
$cmp = if (Test-Path $cmpPath) { Get-Content $cmpPath -Raw } else { '{"categories":{},"errors":[]}' }

$logPath = Join-Path $IncludeDir "cs2-sdk.log"
$logText = if (Test-Path $logPath) { Get-Content $logPath -Raw } else { "" }

$data = "{
""patterns"": $(ReadJson "patterns/patterns.json"),
""offsets"": $(ReadJson "offsets/offsets.json"),
""protobufs"": $(ReadJson "protobufs/protobufs.json"),
""buttons"": $(ReadJson "buttons.json"),
""manifest"": $(ReadJson "manifest.json"),
""convars"": $(ReadJson "convars/convars.json"),
""gameevents"": $(ReadJson "gameevents/gameevents.json"),
""vtables"": $(ReadJson "interfaces/vtables.json"),
""schemas"": $(ReadJson "schemas/schemas.json"),
""entities"": $(ReadJson "entities/entities.json"),
""weapons"": $(ReadJson "weapons/weapons.json"),
""engine"": $(ReadJson "engine/engine_structs.json"),
""comparison"": $cmp,
""log"": $(ConvertTo-Json ($logText -replace "`e\[[0-9;]*m", ""))
}"

$html = $template.Replace("const EMBEDDED = __DATA__;", "const EMBEDDED = $data;")
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
Set-Content (Join-Path $OutDir "index.html") $html -Encoding UTF8
Write-Host ("index.html: {0:N0} bytes" -f (Get-Item (Join-Path $OutDir "index.html")).Length)
Write-Host "done"
