foreach($tag in 'dop','pot','field'){
$dir=Join-Path $PSScriptRoot $tag
$s=Get-Content "$dir/$tag.in" -Raw
$m=$s.Substring($s.IndexOf('material material='),$s.IndexOf('method newton')-$s.IndexOf('material material='))
"mesh infile=grid.str`n${m}method newton trap maxtrap=5 climit=1e-4 itlimit=35 ir.tol=1e-15`nsolve init`nsolve prev`nsolve vcathode=1`nsave outf=verify.str`nquit" | Set-Content "$dir/verify.in" -Encoding ascii
Start-Process C:\sedatools\exe\atlas.exe -WorkingDirectory $dir -ArgumentList '-P 1 verify.in' -RedirectStandardOutput "$dir/verify.out" -RedirectStandardError "$dir/verify.err" -WindowStyle Hidden -PassThru | Select-Object Id
}
