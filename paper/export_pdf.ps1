$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot 'output'
$docx = Join-Path $root 'DentalSelfie_Spacing_IEEE_Draft.docx'
$pdf = Join-Path $root 'DentalSelfie_Spacing_IEEE_Draft.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
    $doc = $word.Documents.Open($docx, $false, $true)
    $doc.ExportAsFixedFormat($pdf, 17)
} finally {
    if ($doc) { $doc.Close(0) }
    $word.Quit()
}
