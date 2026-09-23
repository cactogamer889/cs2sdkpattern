param(
    [string]$Pattern = "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? F2 0F 10 02",
    [int]$MaxMatches = 10
)

$dllPath = "C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
$data = [System.IO.File]::ReadAllBytes($dllPath)

# Parse pattern - "?? or ?" = wildcard, "XX" = exact byte
$tokens = $Pattern -split '\s+'
$bytes = @()
$wildcards = @()
foreach ($token in $tokens) {
    if ($token -eq '?' -or $token -eq '??') {
        $bytes += -1
        $wildcards += $true
    } else {
        $bytes += [Convert]::ToByte($token, 16)
        $wildcards += $false
    }
}

$matches = @()
$searchLen = $bytes.Count
for ($i = 0; $i -le $data.Length - $searchLen; $i++) {
    $match = $true
    for ($j = 0; $j -lt $searchLen; $j++) {
        if (-not $wildcards[$j] -and $data[$i + $j] -ne $bytes[$j]) {
            $match = $false
            break
        }
    }
    if ($match) {
        $matches += "0x{0:X}" -f $i
        if ($matches.Count -ge $MaxMatches) { break }
    }
}

Write-Host "Pattern: $Pattern"
Write-Host "Total matches: $($matches.Count)"
Write-Host "Matches:"
foreach ($m in $matches) {
    Write-Host "  $m"
}
