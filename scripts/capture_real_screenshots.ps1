# Capture real screenshots of lab programs running in Windows Terminal.
# Only the terminal window area is saved to the PNG (no desktop/chat/background).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\capture_real_screenshots.ps1 -K 10
param([int]$K = 10)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $root 'figures\screenshots'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Win32Capture {
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int X, int Y, int nWidth, int nHeight, bool bRepaint);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    public struct RECT { public int Left, Top, Right, Bottom; }
}
"@

$items = @(
    @{ Name='lab2_bisection';        Cmd="python labs/lab2_root_finding/bisection.py --k $K";         Width=1450; Height=270 },
    @{ Name='lab2_simple_iteration'; Cmd="python labs/lab2_root_finding/simple_iteration.py --k $K";  Width=1450; Height=270 },
    @{ Name='lab2_chord';            Cmd="python labs/lab2_root_finding/chord.py --k $K";             Width=1450; Height=270 },
    @{ Name='lab2_newton';           Cmd="python labs/lab2_root_finding/newton.py --k $K";            Width=1450; Height=270 },
    @{ Name='lab3_jacobi';           Cmd="python labs/lab3_slae/simple_iteration.py --k $K";          Width=1450; Height=290 },
    @{ Name='lab3_seidel';           Cmd="python labs/lab3_slae/seidel.py --k $K";                    Width=1450; Height=290 },
    @{ Name='lab3_run_all';          Cmd="python labs/lab3_slae/run_all.py --k $K";                   Width=1450; Height=320 },
    @{ Name='lab4_lagrange';         Cmd="python labs/lab4_interpolation/lagrange.py --k $K";         Width=1450; Height=430 },
    @{ Name='lab4_newton';           Cmd="python labs/lab4_interpolation/newton.py --k $K";           Width=1450; Height=430 },
    @{ Name='lab4_run_all';          Cmd="python labs/lab4_interpolation/run_all.py --k $K";          Width=1450; Height=430 },
    @{ Name='lab5_integration';      Cmd="python labs/lab5_integration/integration.py --k $K";        Width=1450; Height=900 }
)

$ws = New-Object -ComObject WScript.Shell

foreach ($item in $items) {
    Get-Process WindowsTerminal -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep -Milliseconds 500

    Start-Process -FilePath 'wt.exe' -ArgumentList @('new-tab', '--title', $item.Name, '-d', $root, 'powershell.exe', '-NoLogo')
    # Wait until Windows Terminal is fully initialized and its final window handle exists.
    Start-Sleep -Seconds 3

    $p = Get-Process WindowsTerminal -ErrorAction SilentlyContinue |
         Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if (-not $p) { throw "Windows Terminal window did not appear for $($item.Name)" }

    [Win32Capture]::MoveWindow($p.MainWindowHandle, 60, 15, $item.Width, $item.Height, $true) | Out-Null
    [Win32Capture]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 1000

    $ws.AppActivate($p.Id) | Out-Null
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait($item.Cmd + '{ENTER}')
    Start-Sleep -Milliseconds 2200

    $r = New-Object Win32Capture+RECT
    [Win32Capture]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
    $w = $r.Right - $r.Left
    $h = $r.Bottom - $r.Top
    # Crop margins: remove DWM shadow/transparent border on the left/top/bottom,
    # and only 8 px on the right so wrapped terminal text is not clipped.
    # Result: only the terminal window (tab bar + prompt + output).
    $cw = $w - 24
    $ch = $h - 32
    $bmp = New-Object System.Drawing.Bitmap $cw, $ch
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen(($r.Left + 16), ($r.Top + 16), 0, 0, (New-Object System.Drawing.Size $cw, $ch))
    $outPath = Join-Path $outDir ($item.Name + '.png')
    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $bmp.Dispose()
    Write-Host ("Saved {0} ({1}x{2})" -f $outPath, $cw, $ch)

    Get-Process WindowsTerminal -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep -Milliseconds 400
}

Write-Host "All screenshots captured."
