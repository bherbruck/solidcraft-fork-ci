$shell = New-Object -ComObject Shell.Application
$bad = 0
function Windows-Now { @($shell.Windows() | Where-Object { $_.FullName -match 'explorer.exe$' }) }
function Close-All { foreach ($w in Windows-Now) { try { $w.Quit() } catch {} }; Start-Sleep 2 }
function Try-Path($name, $mode, $arg, $folder, $selected) {
  Close-All
  Start-Process -FilePath ./show.exe -ArgumentList $mode, ('"' + ($arg -replace '"', '\"' -replace '\\$', '\\') + '"') -NoNewWindow -Wait
  $w = @(); for ($i = 0; $i -lt 20 -and $w.Count -eq 0; $i++) { Start-Sleep 1; $w = Windows-Now }
  Start-Sleep 3; $w = Windows-Now
  $got = @($w | ForEach-Object { $_.Document.Folder.Self.Path }) -join ' | '
  $sel = @($w | ForEach-Object { $_.Document.SelectedItems() | ForEach-Object { $_.Path } }) -join ' | '
  $ok = ($w.Count -eq 1) -and ($got -eq $folder) -and ($sel -eq $selected)
  if ($mode -eq 'show' -and -not $ok) { $script:bad++ }
  Write-Host "$(if ($ok) {'PASS'} else {'FAIL'}) [$mode] ${name}: windows $($w.Count), folder '$got', selected '$sel' (wanted '$folder', '$selected')"
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $b = New-Object Drawing.Bitmap 1024, 768; [Drawing.Graphics]::FromImage($b).CopyFromScreen(0, 0, 0, 0, $b.Size); $b.Save("$pwd/shots/$($name -replace '[^a-z0-9]+', '-').png")
}
New-Item -ItemType Directory shots -Force | Out-Null
$f = 'C:\show test\a, b=c & (d) é'; New-Item -ItemType Directory $f -Force | Out-Null
$p = "$f\My part, v=2.sc"; Set-Content -LiteralPath $p '{}'
New-Item -ItemType Directory 'C:\plain' -Force | Out-Null; Set-Content 'C:\plain\part.sc' '{}'; Set-Content 'C:\root part.sc' '{}'; Set-Content 'C:\plain\%TEMP%.sc' '{}'
Try-Path 'warm up' raw '"C:\plain"' 'C:\plain' ''
Try-Path 'plain file' show 'C:\plain\part.sc' 'C:\plain' 'C:\plain\part.sc'
Try-Path 'spaces comma equals' show $p $f $p
Try-Path 'percent name' show 'C:\plain\%TEMP%.sc' 'C:\plain' 'C:\plain\%TEMP%.sc'
Try-Path 'gone in odd folder' show "$f\gone.sc" $f ''
Try-Path 'gone in plain folder' show 'C:\plain\gone.sc' 'C:\plain' ''
Try-Path 'file in drive root' show 'C:\root part.sc' 'C:\' 'C:\root part.sc'
Try-Path 'gone in drive root' show 'C:\gone.sc' 'C:\' ''
Try-Path 'gone in D root' show 'D:\gone.sc' 'D:\' ''
Try-Path 'gone on a share' show '\\localhost\C$\gone.sc' '\\localhost\C$' ''
Try-Path 'file on a share' show '\\localhost\C$\plain\part.sc' '\\localhost\C$\plain' '\\localhost\C$\plain\part.sc'
Try-Path 'relative gone' show 'no-such-part.sc' "$pwd" ''
Try-Path 'root unquoted' raw 'C:\' 'C:\' ''
Try-Path 'gone folder too' show 'C:\no such folder\gone.sc' 'C:\no such folder' ''
Close-All; Write-Host "DONE $bad failed"
