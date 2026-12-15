param($tag,$rule)
$dir=Join-Path $PSScriptRoot $tag
New-Item -ItemType Directory $dir -ErrorAction Stop | Out-Null
$s=(Get-Content ../C4.in -Raw).Replace('n.type conc=8e15','n.type conc=8e15 outfile=profile.dat')
$s=$s.Substring(0,$s.IndexOf('probe name=peak'))
$cmd="regrid $rule max.level=1 smooth.k=4 dopfile=profile.dat outfile=grid.str"
if($tag -eq 'dop'){$s+="$cmd`nsolve init`n"}else{$s+="solve init`nsave outf=before.str`n$cmd`nsolve prev`n"}
$s+="save outf=after.str`nquit`n"
$s | Set-Content "$dir/$tag.in" -Encoding ascii
Start-Process C:\sedatools\exe\atlas.exe -WorkingDirectory $dir -ArgumentList "-P 1 $tag.in" -RedirectStandardOutput "$dir/$tag.out" -RedirectStandardError "$dir/$tag.err" -WindowStyle Hidden -PassThru | Select-Object Id
