param(
    [ValidateSet('Editor','Content','Package','Validate')][string]$Task='Editor',
    [string]$EngineRoot='C:\Program Files\Epic Games\UE_5.7'
)
$ErrorActionPreference='Stop'
$packRoot=Split-Path -Parent $PSScriptRoot
$projectFile=Join-Path $packRoot 'Fenrunner.uproject'
if($Task -eq 'Editor') {
    & "$EngineRoot\Engine\Build\BatchFiles\Build.bat" FenrunnerEditor Win64 Development "-Project=$projectFile" -WaitMutex -NoHotReload
} elseif($Task -eq 'Content') {
    & "$EngineRoot\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $projectFile -run=pythonscript "-script=$PSScriptRoot\import_content.py" -unattended -nullrhi -nosplash
} elseif($Task -eq 'Package') {
    & "$EngineRoot\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$projectFile" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -package -archive "-archivedirectory=$packRoot\Releases\0.4.0" -unattended -utf8output
} else {
    $executable=Join-Path $packRoot 'Releases\0.4.0\Windows\Fenrunner\Binaries\Win64\Fenrunner.exe'
    $validationProcess=Start-Process -FilePath $executable -ArgumentList @('-nullrhi','-nosound','-unattended','-FenrunnerValidate',"-abslog=`"$packRoot\Saved\validation.log`"") -WindowStyle Hidden -PassThru
    if(!$validationProcess.WaitForExit(60000)) { $validationProcess.Kill(); throw 'Validation timed out' }
    $validationProcess.Refresh()
    $checkLines=Get-Content "$packRoot\Saved\validation.log" | Select-String 'FENRUNNER_CHECK|FENRUNNER_RESULT' | ForEach-Object { $_.Line -replace '^.*LogTemp: (?:Display|Error): ','' }
    $checkLines | Write-Output
    $checkLines | Set-Content "$packRoot\Exports\unreal-checks.txt" -Encoding utf8
    if($validationProcess.ExitCode -ne 0) { throw "Validation failed with exit $($validationProcess.ExitCode)" }
    $result=Get-Content "$packRoot\Releases\0.4.0\Windows\Fenrunner\Saved\fenrunner-validation.json" -Raw | ConvertFrom-Json
    if($result.failures -ne 0) { throw 'Validation assertions failed' }
    $result | ConvertTo-Json | Set-Content "$packRoot\Exports\unreal-validation.json" -Encoding utf8
    exit 0
}
if($LASTEXITCODE -ne 0) { throw "Unreal $Task failed with exit $LASTEXITCODE" }
