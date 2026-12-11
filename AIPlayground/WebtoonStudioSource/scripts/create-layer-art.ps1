Add-Type -AssemblyName System.Drawing
$out = Join-Path $PSScriptRoot '..\src\web\assets\layer-empty.png'
$bitmap = [System.Drawing.Bitmap]::new(480, 280)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$graphics.Clear([System.Drawing.Color]::Transparent)
function RoundedPath([single]$x,[single]$y,[single]$w,[single]$h,[single]$r) {
  $p=[System.Drawing.Drawing2D.GraphicsPath]::new()
  $d=$r*2
  $p.AddArc($x,$y,$d,$d,180,90);$p.AddArc($x+$w-$d,$y,$d,$d,270,90)
  $p.AddArc($x+$w-$d,$y+$h-$d,$d,$d,0,90);$p.AddArc($x,$y+$h-$d,$d,$d,90,90)
  $p.CloseFigure();return $p
}
$shadow=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(40,21,61,65))
$paper=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(245,252,248))
$teal=[System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(31,120,124),5)
$light=[System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(126,184,174),4)
$gold=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(240,181,80))
$ink=[System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(176,103,44),5)
foreach($box in @(@(76,53,250,160),@(105,70,250,160),@(137,88,250,160))){
  $p=RoundedPath $box[0] $box[1] $box[2] $box[3] 18
  $graphics.FillPath($shadow,$p);$graphics.TranslateTransform(-4,-5)
  $graphics.FillPath($paper,$p);$graphics.DrawPath($teal,$p);$graphics.ResetTransform();$p.Dispose()
}
$graphics.DrawLine($light,165,126,258,126);$graphics.DrawLine($light,165,143,231,143)
$bubble=RoundedPath 272 112 80 53 22;$graphics.FillPath($paper,$bubble);$graphics.DrawPath($teal,$bubble);$bubble.Dispose()
$graphics.DrawLine($teal,296,165,285,181);$graphics.DrawLine($teal,285,181,321,166)
$graphics.FillEllipse($gold,319,25,58,58);$graphics.DrawEllipse($ink,319,25,58,58)
$graphics.DrawLine($ink,347,42,350,65);$graphics.DrawLine($ink,337,54,359,54)
$bitmap.Save($out,[System.Drawing.Imaging.ImageFormat]::Png)
$ink.Dispose();$gold.Dispose();$light.Dispose();$teal.Dispose();$paper.Dispose();$shadow.Dispose();$graphics.Dispose();$bitmap.Dispose()
