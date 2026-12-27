$p=New-Object -ComObject PowerPoint.Application
$d=$p.Presentations.Open((Resolve-Path defense_slides/output/E11_Intro_IC2IT_2027_EN.pptx).Path,-1,0,0)
try{
$d.Slides.Count
foreach($s in $d.Slides){
 $i=$s.SlideIndex
 foreach($b in $s.Shapes){
 if($b.HasTextFrame -eq -1 -and $b.TextFrame.HasText -eq -1){
 $t=$b.TextFrame.TextRange
 if($t.BoundHeight -gt ($b.Height+2) -or $t.BoundWidth -gt ($b.Width+3)){"$i $($b.Name) $([int]$t.BoundHeight)/$([int]$b.Height) $($t.Text.Substring(0,[Math]::Min(60,$t.Text.Length)))"}
 }
 if($b.Type -eq 19 -and $b.Top+$b.Height -gt 490){"$i TABLE $($b.Top+$b.Height)"}
 }
 if($i -in 1,4,20,27,57,60,66,72,76,87,91){$s.Export("$pwd/.venv/work/en$i.png","PNG",760,428)}
}
}finally{$d.Close()}
