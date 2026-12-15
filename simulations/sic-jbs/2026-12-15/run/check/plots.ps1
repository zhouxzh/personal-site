foreach($pair in 'base:2675','dop:3176','pot:3959','field:8809'){
$tag,$count=$pair.Split(':')
$file=if($tag -eq 'base'){'pot/before.str'}else{"$tag/grid.str"}
(Get-Content ../C4_0000_mesh.set -Raw).Replace('scale 2.2, 6','scale 3.9, 4').Replace('zoom from 0, 0','zoom from 0.185, 0').Replace('ATLAS 5.30.0.R    C4_0.str    /    diagnostic run',"ATLAS   /   $tag   /   $count nodes").Replace('Mesh   |   0 V','Termination mesh') | Set-Content "$tag.set" -Encoding ascii
Start-Process C:\sedatools\exe\tonyplot.exe -ArgumentList "$file -set $tag.set -png mesh_$tag.png" -WindowStyle Hidden
}
