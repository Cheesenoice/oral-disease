param(
    [string] $Docx = (Join-Path $PSScriptRoot '../output/DentalSelfie_PTIT_Report_EN.docx')
)

$ErrorActionPreference = 'Stop'
$docxPath = (Resolve-Path -LiteralPath $Docx).Path
$pdfPath = [IO.Path]::ChangeExtension($docxPath, '.pdf')
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($docxPath, $false, $false)
    # Full updates build content first. The second pass resolves reflowed page numbers.
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($list in $doc.TablesOfFigures) { $list.Update() }
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    foreach ($list in $doc.TablesOfFigures) { $list.UpdatePageNumbers() }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdfPath, 17)
    Write-Output "Pages=$($doc.ComputeStatistics(2))"
} finally {
    if ($doc) { $doc.Close(0) }
    $word.Quit()
}
