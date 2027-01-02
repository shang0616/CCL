#Requires -Version 7.4
# External research only. Supply a curated, non-sensitive packet, never a repository.
[CmdletBinding(DefaultParameterSetName='Inspect')]
param(
    [Parameter(ParameterSetName='Inspect')][switch]$ConfirmPro,
    [Parameter(ParameterSetName='Review',Mandatory)][string]$Model,
    [Parameter(ParameterSetName='Review',Mandatory)][string]$Brief,
    [Parameter(ParameterSetName='Review',Mandatory)][ValidatePattern('^[a-z0-9][a-z0-9-]{0,47}$')][string]$Task
)
$ErrorActionPreference='Stop'
if($env:CCL_PEER_ACTIVE){throw 'Nested collaboration is disabled.'}
$agy=Join-Path $env:LOCALAPPDATA 'agy\bin\agy.exe'
$signature=Get-AuthenticodeSignature -LiteralPath $agy
if($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch '^CN=Google LLC,'){throw 'Check Google CLI signature.'}
foreach($k in 'GEMINI_API_KEY','GOOGLE_API_KEY','AGY_ADC_AUTH','GOOGLE_APPLICATION_CREDENTIALS','GOOGLE_CLOUD_QUOTA_PROJECT','GOOGLE_GENAI_USE_VERTEXAI','AGY_MODEL_PROVIDER'){
    if([Environment]::GetEnvironmentVariable($k)){throw "Check billing override: $k"}
}
$cfg=Get-Content -LiteralPath "$HOME\.gemini\antigravity-cli\settings.json" -Raw|ConvertFrom-Json -AsHashtable
if($cfg.modelProvider -or $cfg.useG1Credits -isnot [bool] -or $cfg.useG1Credits){throw 'Require Google plan auth and explicit useG1Credits=false in CLI settings.'}
$settings=@{useG1Credits=$false;modelProvider='';toolPermission='strict';allowNonWorkspaceAccess=$false
    permissions=@{deny=@('command(*)','read_file(*)','write_file(*)','read_url(*)','execute_url(*)','download_url(*)','mcp(*)')}}|ConvertTo-Json -Depth 4 -Compress
function Read-GeminiQuota {
    $u=& $agy usage --json | ConvertFrom-Json
    $b=@($u.command.data.groups.buckets|Where-Object id -Match '^gemini-(weekly|5h)$')
    if($LASTEXITCODE -or $u.status -ne 'SUCCESS' -or $b.Count -ne 2 -or !($b.id -contains 'gemini-weekly') -or !($b.id -contains 'gemini-5h')){throw 'Unknown quota. Check agy usage.'}
    $b|Select-Object id,remaining_fraction,reset_time
}
if($Brief){
    $file=Get-Item -LiteralPath $Brief
    if($file.PSIsContainer -or $file.Length -gt 24000 -or $file.Length -lt 1){throw 'Provide one short UTF-8 text brief.'}
    $prompt="Independent review. Use only the packet below. No tools, files, URLs, delegation or side effects. Answer in text only.`n"+[IO.File]::ReadAllText($file.FullName)
}
$box=New-Item -Type Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ('ccl-peer-'+[guid]::NewGuid().ToString('N')))
Push-Location -LiteralPath $box.FullName
try{
    $env:CCL_PEER_ACTIVE='1'
    $identity=& $agy login --status 2>&1 |Out-String
    if($LASTEXITCODE -or $identity -notmatch 'Signed in as (.+) \(Google OAuth\)'){throw 'Sign in with your Google AI Pro subscription and confirm Billing Plan in /config.'}
    $pinFile=Join-Path $PSScriptRoot '../target/peer/pro.identity'
    $account=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($Matches[1].Trim().ToLowerInvariant())))
    if($ConfirmPro){
        # Operator has just checked Billing Plan in interactive /config. Never a billing change.
        [void][IO.Directory]::CreateDirectory((Split-Path $pinFile))
        Set-Content -LiteralPath $pinFile -Value $account
    }
    if($Brief -and (!(Test-Path $pinFile) -or (Get-Content -LiteralPath $pinFile) -cne $account)){throw 'Account unconfirmed. Check /config, then use -ConfirmPro.'}
    $models=@(& $agy models |Where-Object {$_ -cmatch '^gemini-\S+\s+Gemini '})
    if($LASTEXITCODE -or !$models){throw 'No direct Gemini models.'}
    $before=Read-GeminiQuota
    if(!$Brief){$models; $before; return}
    if($Model -cnotin @($models|ForEach-Object {($_ -split '\s+')[0]}) -or $Model -cnotmatch '-(none|low|medium|high|xhigh|max)$'){throw 'Choose a current Gemini slug with explicit effort.'}
    $effort=$Matches[1]
    if($before|Where-Object {$_.remaining_fraction -le 0 -or $_.remaining_fraction -gt 1}){throw 'Shared Gemini budget unavailable. Wait for reset.'}
    $args0=@('--no-server','--settings',$settings,'--model',$Model,'--effort',$effort)
    $pin=& $agy @args0 -p '/model' --output-format json --print-timeout 30s|ConvertFrom-Json
    if($LASTEXITCODE -or $pin.command.data.id -cne $Model -or $pin.command.data.effort -cne $effort){throw 'CLI did not confirm selection.'}
    $dest=Join-Path $PSScriptRoot "../target/peer/$Task"
    $null=New-Item -Type Directory -Path $dest
    $entry=[ordered]@{started=[DateTime]::UtcNow.ToString('o');cli=(& $agy --version);auth='Google OAuth';operatorPlan='Google AI Pro';credits=$false;selection=$pin.command.data;before=$before;packet=(Get-FileHash -LiteralPath $file.FullName).Hash}
    $path=Join-Path $dest 'review.json'
    $entry|ConvertTo-Json -Depth 6|Set-Content -LiteralPath $path
    Write-Host "Selected $Model ($effort). Baseline quota only."
    $events=@(& $agy @args0 --disable-slash-commands --output-format stream-json --print-timeout 240s -p $prompt |ForEach-Object {$_|ConvertFrom-Json})
    $entry.exit=$LASTEXITCODE
    $entry.model=@($events|Where-Object event -eq init|ForEach-Object {$_.init.model})
    $entry.toolSteps=@($events.step_update|Where-Object {$_.tool_name -or $_.step_type -eq 'tool' -or $_.subagent_info}).Count
    $results=@($events|Where-Object event -eq result|ForEach-Object {$_.result})
    $entry.result=$results|Select-Object status,num_turns,usage,duration_seconds,response,error
    $entry|ConvertTo-Json -Depth 6|Set-Content -LiteralPath $path
    $entry.after=Read-GeminiQuota
    $entry|ConvertTo-Json -Depth 6|Set-Content -LiteralPath $path
    if($entry.exit -or $entry.model.Count -ne 1 -or $entry.model[0] -cne $Model -or $entry.toolSteps -or
       $results.Count -ne 1 -or $entry.result.num_turns -ne 1 -or $entry.result.status -ne 'SUCCESS' -or !$entry.result.response -or $entry.result.usage.total_tokens -le 0){throw "Unverified turn. Inspect $path before any retry."}
    "Verified CLI response: $path"
}finally{
    Remove-Item Env:CCL_PEER_ACTIVE -ErrorAction SilentlyContinue
    Pop-Location
    if(!(Get-ChildItem -LiteralPath $box.FullName -Force)){[IO.Directory]::Delete($box.FullName)}
}
