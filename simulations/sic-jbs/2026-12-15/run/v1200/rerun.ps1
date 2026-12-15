param([ValidateSet('dc','check','local','orig','norings','s','r','fine','dense','ion','ion2','av','high','ct','trace2','strict')][string]$Case='check')
$ErrorActionPreference='Stop'
$dest=Join-Path $PSScriptRoot ('repeat-'+$Case+'-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $dest | Out-Null
Copy-Item -LiteralPath "$PSScriptRoot/$Case/jbs.in" -Destination $dest
if(Test-Path "$PSScriptRoot/$Case/start.str"){Copy-Item -LiteralPath "$PSScriptRoot/$Case/start.str" -Destination $dest}
Start-Process C:\sedatools\exe\atlas.exe -ArgumentList '-P 1 jbs.in' -WorkingDirectory $dest -RedirectStandardOutput "$dest/atlas.out" -RedirectStandardError "$dest/atlas.err" -WindowStyle Hidden -Wait
Write-Output $dest
Get-Content "$dest/atlas.out" -Tail 12
