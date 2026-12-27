param([Parameter(Mandatory)][string]$Path)
$ErrorActionPreference='Stop'
$items=Get-Content "$PSScriptRoot/heldout.vi.json" -Raw -Encoding utf8 | ConvertFrom-Json
$p=New-Object -ComObject PowerPoint.Application
$d=$p.Presentations.Open((Resolve-Path $Path).Path,0,0,0)
try {
 If($d.Slides.Count -eq 92 -and $d.Slides.Item(66).Shapes.Item("Title").TextFrame.TextRange.Text -eq $items[0].title){$d.Slides.Item(67).Delete();$d.Slides.Item(66).Delete()}
 if($d.Slides.Count -ne 90 -or $d.Slides.Item(86).Shapes.Item('Title').TextFrame.TextRange.Text -notlike 'Kết quả phụ*'){throw 'Expected 90-slide Vietnamese base'}
 for($j=1;$j -ge 0;$j--){
  $a=$items[$j]
  $s=$d.Slides.Item((87-$j)).Duplicate().Item(1)
  $s.MoveTo(66)
  $s.Shapes.Item('Section').TextFrame.TextRange.Text='KIỂM THỬ NĂM MÔ HÌNH     /     Huỳnh Hữu Trí'
  foreach($key in 'Title','Lead','Conclusion'){
   $b=$s.Shapes.Item($key)
   $b.TextFrame.TextRange.Text=$(if($key -eq 'Conclusion'){$a.end}else{$a.$key})
   if($key -ne 'Title'){$b.TextFrame.TextRange.Font.Size=17}
  }
  $shape=$s.Shapes.Item(5); $t=$shape.Table; if($j -eq 1){$t.Columns.Item(5).Delete();$t.Columns.Item(4).Delete()}; for($c=1;$c -le $a.widths.Count;$c++){$t.Columns.Item($c).Width=$a.widths[$c-1]}
  for($r=1;$r -le 7;$r++){
   for($c=1;$c -le $a.widths.Count;$c++){
    $v=$t.Cell($r,$c).Shape.TextFrame.TextRange
    $v.Text=$a.rows[$r-1][$c-1]
    $v.Font.Size=16
    if($j -eq 1){$v.ParagraphFormat.Alignment=1;$v.Font.Size=15}elseif($c -ge 3){$v.ParagraphFormat.Alignment=3}
   }
   
  }
  $s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text=$a.notes
 }
 foreach($i in 66..92){
  foreach($b in $d.Slides.Item($i).Shapes){if($b.Name -eq 'Page'){$b.TextFrame.TextRange.Text=[string]$i}}
 }
 foreach($i in 66,67){$d.Slides.Item($i).Export("$PSScriptRoot/../.build/heldout$i.png","PNG",960,540)}
 $d.Save()
}finally{$d.Saved=-1;$d.Close()}





