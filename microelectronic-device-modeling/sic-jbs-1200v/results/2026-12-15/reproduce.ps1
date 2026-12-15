$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if(Test-Path run/C0.log){throw 'Existing data found. Run this script in a fresh copy of the scripts directory.'}
New-Item -ItemType Directory -Force run | Out-Null
python generate.py
Push-Location run
try {
    foreach($tag in 'C0','C4'){
        $p=Start-Process C:\sedatools\exe\atlas.exe -ArgumentList "-P 1 $tag.in" -RedirectStandardOutput "$tag.out" -RedirectStandardError "$tag.err" -WindowStyle Hidden -PassThru -Wait
        if(!(Select-String -Path "$tag.out" -Pattern 'ATLAS version .* finished at') -or !(Test-Path "${tag}_1400.str")){throw "Check $tag.out"}
    }
} finally {Pop-Location}
python render.py C
python plot.py C
