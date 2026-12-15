param($tag,$flag='',$mesh='2.2',$drop='none',$step=40,$end=200)
$dir=Join-Path $PSScriptRoot $tag
New-Item -ItemType Directory $dir -ErrorAction Stop | Out-Null
$s=(Get-Content ../C4.in -Raw).Replace('C4',$tag).Replace('mult=2.2',"mult=$mesh")
$s=$s.Substring(0,$s.IndexOf('solve name=cathode vstep=40'))
if($drop -eq 'ref'){$s=$s.Replace('name=cathode vcathode=2 vstep=4 vfinal=10','name=anode vanode=-2 vstep=-4 vfinal=-10');$s=$s.Substring(0,$s.IndexOf('solve vcathode=20'))}
if($drop -eq 'ir'){$s=$s.Replace('ir.tol=1e-15','ir.tol=1e-24')}
if($drop -eq 'dd'){$s=$s.Replace('climit=1e-4','clim.dd=1e5')}
if($drop -eq 'impact'){$s=$s -replace 'impact aniso.*',''}
if($drop -eq 'inc'){$s=$s.Replace(' incomplete','')}
if($drop -eq 'tol'){$s=$s.Replace('climit=1e-4','clim.dd=1e5').Replace('ir.tol=1e-15','ir.tol=1e-24')}
$s+="solve name=cathode vstep=$step vfinal=$end`nsave outf=${tag}_last.str`nquit`n"
if($drop -eq 'ref'){$s=$s.Replace("solve name=cathode vstep=$step vfinal=$end","solve vanode=-20")}
$s | Set-Content "$dir/$tag.in" -Encoding ascii
Start-Process C:\sedatools\exe\atlas.exe -WorkingDirectory $dir -ArgumentList "-P 1 $flag $tag.in" -RedirectStandardOutput "$dir/$tag.out" -RedirectStandardError "$dir/$tag.err" -WindowStyle Hidden -PassThru | Select-Object Id

