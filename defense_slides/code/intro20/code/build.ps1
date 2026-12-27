param([ValidateSet('vi','en')][string]$Language='vi')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
if(!(Test-Path "$PSScriptRoot/$Language.json")){throw "Missing translation: $Language.json"}
$env:BUNDLE_ROOT=(Get-AppxPackage *PrimaryRuntime*|Select-Object -Last 1).InstallLocation+'/dependencies'
$env:SK=(Get-ChildItem "$HOME/.codex/plugins/cache/openai-primary-runtime/presentations/*/skills/presentations" -Directory|Sort-Object FullName|Select-Object -Last 1).FullName
$env:RUNTIME_NODE_MODULES="$env:BUNDLE_ROOT/node/node_modules"
$node="$env:BUNDLE_ROOT/node/bin/node.exe"
$stage=Join-Path "$root/.build" ('publish-'+[guid]::NewGuid().ToString('N'))
$env:DECK_STAGE=$stage
$name='E11_Intro_IC2IT_2027.pptx'
New-Item -ItemType Directory -Path "$stage/final","$root/../../output" -Force|Out-Null
Push-Location $root
try {
  & $node "$PSScriptRoot/deck.mjs" $Language
  if($LASTEXITCODE -or !(Test-Path "$stage/validation.json")){throw 'Build or validation failed'}
  if($Language -eq 'vi'){
    & powershell.exe -NoProfile -File "$PSScriptRoot/heldout.ps1" -Path "$stage/final/$name"
    if($LASTEXITCODE){throw 'Failed to add evaluation slides'}
  }
  $final=Join-Path "$root/../../output" $name
  [IO.File]::Move("$stage/final/$name",$final,$true)
  Copy-Item -LiteralPath "$stage/validation.json" -Destination "$root/.build/validation.json" -Force
  Write-Output $final
} finally {
  Pop-Location
  foreach($item in 'draft.pptx','draft.fixed.pptx',('final/'+ $name)) {
    $f=Join-Path $stage $item
    if(Test-Path -LiteralPath $f){Remove-Item -LiteralPath $f}
  }
}




