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
$n = 0
function Fresh($file) { $script:n++; $d = "C:\t\f$script:n"; New-Item -ItemType Directory $d -Force | Out-Null; Set-Content -LiteralPath "$d\$file" '{}'; "$d\$file" }
Try-Path 'warm up' raw '"C:\Windows"' 'C:\Windows' ''
foreach ($round in 1..3) {
  foreach ($file in 'part.sc', 'my part.sc', 'a,b.sc', 'a=b.sc') {
    $p = Fresh $file; $d = Split-Path $p
    Try-Path "$round $file first visit" show $p $d $p
    Try-Path "$round $file second visit" show $p $d $p
  }
}
foreach ($round in 1..2) {
  $p = Fresh 'my part.sc'; $d = Split-Path $p; Try-Path "$round all in quotes, first" raw "`"/select,$p`"" $d $p; Try-Path "$round all in quotes, second" raw "`"/select,$p`"" $d $p
  $p = Fresh 'my part.sc'; $d = Split-Path $p; Try-Path "$round no quotes, first" raw "/select,$p" $d $p; Try-Path "$round no quotes, second" raw "/select,$p" $d $p
  $p = Fresh 'my part.sc'; $d = Split-Path $p; Try-Path "$round space after comma, first" raw "/select, `"$p`"" $d $p; Try-Path "$round space after comma, second" raw "/select, `"$p`"" $d $p
}
Set-Content 'C:\root part.sc' '{}'; Set-Content 'C:\rootpart.sc' '{}'
foreach ($round in 1..2) { Try-Path "$round root, space" show 'C:\root part.sc' 'C:\' 'C:\root part.sc'; Try-Path "$round root, no space" show 'C:\rootpart.sc' 'C:\' 'C:\rootpart.sc' }
Close-All; Write-Host "DONE $bad failed"
