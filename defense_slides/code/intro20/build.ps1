param([ValidateSet('vi','en')][string]$Language='vi')
& "$PSScriptRoot/code/build.ps1" -Language $Language
