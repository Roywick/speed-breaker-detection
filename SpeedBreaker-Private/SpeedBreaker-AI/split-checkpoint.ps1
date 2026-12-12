param([string]$Path='.\yolo11s_v4_cbam_neck_state_dict.pt')
$ErrorActionPreference='Stop'
$file=Get-Item -LiteralPath $Path
$stream=$file.OpenRead()
$buffer=New-Object byte[] (25MB)
$i=1
try {
    while (($n=$stream.Read($buffer,0,$buffer.Length)) -gt 0) {
        $part='{0}.part{1:D3}' -f $file.FullName,$i
        $out=[IO.File]::Open($part,[IO.FileMode]::CreateNew)
        try { $out.Write($buffer,0,$n) } finally { $out.Dispose() }
        Write-Output $part
        $i++
    }
} finally { $stream.Dispose() }
Get-FileHash $file.FullName -Algorithm SHA256
