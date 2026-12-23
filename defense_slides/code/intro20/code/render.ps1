param([string]$Filename='draft.pptx')
$ErrorActionPreference='Stop'
$work=(Resolve-Path "$PSScriptRoot/../.build").Path
$file=if($Filename -eq 'draft.pptx'){"$work/draft.pptx"}else{(Resolve-Path -LiteralPath "$PSScriptRoot/../../../output/$Filename").Path}
$ppt=New-Object -ComObject PowerPoint.Application
$doc=$ppt.Presentations.Open($file,$true,$false,$false)
try {
    foreach($slide in $doc.Slides){
        $slide.Export("$work/$($slide.SlideIndex).png",'PNG',1280,720)
        foreach($shape in $slide.Shapes){
            if($shape.HasTextFrame -and $shape.TextFrame.HasText){
                $t=$shape.TextFrame.TextRange
                if($t.BoundHeight -gt ($shape.Height+2) -or $t.BoundWidth -gt ($shape.Width+3)){
                    Write-Output "$($slide.SlideIndex) overflow $($shape.Name) $($t.BoundHeight) vs $($shape.Height)"
                }
            }
        }
    }
    Write-Output "Rendered $($doc.Slides.Count) slides"
} finally {
 $doc.Close()
 [void][Runtime.InteropServices.Marshal]::ReleaseComObject($doc)
 [void][Runtime.InteropServices.Marshal]::ReleaseComObject($ppt)
}
