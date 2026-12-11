Add-Type -AssemblyName System.Drawing
$directory = Join-Path $PSScriptRoot '..\src\web\assets'
function Save-Icon([string]$name,[scriptblock]$draw) {
  $bitmap=[System.Drawing.Bitmap]::new(96,96)
  $g=[System.Drawing.Graphics]::FromImage($bitmap)
  $g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.Clear([System.Drawing.Color]::Transparent)
  $ink=[System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(31,87,98),5)
  $teal=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(68,169,169))
  $paper=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(246,252,250))
  $coral=[System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(234,136,115))
  & $draw $g $ink $teal $paper $coral
  $bitmap.Save((Join-Path $directory "layer-$name.png"),[System.Drawing.Imaging.ImageFormat]::Png)
  $coral.Dispose();$paper.Dispose();$teal.Dispose();$ink.Dispose();$g.Dispose();$bitmap.Dispose()
}
Save-Icon 'panel' { param($g,$ink,$teal,$paper,$coral)
  $g.FillRectangle($paper,11,15,74,66);$g.DrawRectangle($ink,11,15,74,66)
  $g.FillEllipse($coral,60,25,13,13)
  $points=[System.Drawing.Point[]]@([System.Drawing.Point]::new(17,67),[System.Drawing.Point]::new(36,44),[System.Drawing.Point]::new(49,57),[System.Drawing.Point]::new(64,41),[System.Drawing.Point]::new(80,65))
  $g.DrawLines($ink,$points)
}
Save-Icon 'bubble' { param($g,$ink,$teal,$paper,$coral)
  $g.FillEllipse($paper,9,12,77,58);$g.DrawEllipse($ink,9,12,77,58)
  $g.FillPolygon($paper,[System.Drawing.Point[]]@([System.Drawing.Point]::new(56,62),[System.Drawing.Point]::new(67,84),[System.Drawing.Point]::new(73,61)))
  $g.DrawLine($ink,56,64,67,84);$g.DrawLine($ink,67,84,75,62)
  $g.FillEllipse($teal,25,39,7,7);$g.FillEllipse($coral,44,39,7,7);$g.FillEllipse($teal,63,39,7,7)
}
Save-Icon 'text' { param($g,$ink,$teal,$paper,$coral)
  $g.FillRectangle($paper,18,10,60,75);$g.DrawRectangle($ink,18,10,60,75)
  $g.FillRectangle($coral,26,20,23,7)
  $g.DrawLine($ink,27,39,68,39);$g.DrawLine($ink,27,51,68,51);$g.DrawLine($ink,27,63,56,63)
}
Save-Icon 'drawing' { param($g,$ink,$teal,$paper,$coral)
  $g.DrawArc($ink,17,50,54,29,5,165)
  $g.FillEllipse($coral,18,60,11,11)
  $g.TranslateTransform(54,14);$g.RotateTransform(37)
  $g.FillRectangle($teal,0,0,13,53);$g.DrawRectangle($ink,0,0,13,53)
  $g.FillPolygon($paper,[System.Drawing.Point[]]@([System.Drawing.Point]::new(0,53),[System.Drawing.Point]::new(6,71),[System.Drawing.Point]::new(13,53)))
  $g.DrawPolygon($ink,[System.Drawing.Point[]]@([System.Drawing.Point]::new(0,53),[System.Drawing.Point]::new(6,71),[System.Drawing.Point]::new(13,53)))
  $g.ResetTransform()
}
