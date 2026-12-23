param($Dir)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Copy-Item "$Dir/.build/draft.pptx" "$Dir/.build/combined.pptx" -Force
$out=[IO.Compression.ZipFile]::Open("$Dir/.build/combined.pptx",'Update')
try{
 foreach($i in 1..13){
  $suffix=if($i -eq 1){''}else{"$i"}
  $name="ppt/slides/charts/embeddings/package$suffix.xlsx"
  $out.GetEntry($name).Delete()
  $src=[IO.File]::OpenRead((Join-Path $Dir ('assets/legacy-chart-data/chart-data-snapshot-{0:D3}.xlsx' -f $i)))
  $dst=$out.CreateEntry($name).Open()
  try{$src.CopyTo($dst)}finally{$src.Close()
  $dst.Close()}
 }
}finally{$out.Dispose()
}
