Add-Type -AssemblyName System.Drawing

$out = 'C:\Users\raksh\OneDrive\Desktop\darling\docs\activity_diagram.png'
$width = 1800
$height = 1300
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

$titleFont = New-Object System.Drawing.Font('Segoe UI', 34, [System.Drawing.FontStyle]::Bold)
$font = New-Object System.Drawing.Font('Segoe UI', 14, [System.Drawing.FontStyle]::Bold)
$smallFont = New-Object System.Drawing.Font('Segoe UI', 11, [System.Drawing.FontStyle]::Regular)
$blue = [System.Drawing.Color]::FromArgb(15, 94, 165)
$green = [System.Drawing.Color]::FromArgb(15, 138, 106)
$ink = [System.Drawing.Color]::FromArgb(17, 36, 61)
$muted = [System.Drawing.Color]::FromArgb(88, 104, 127)
$border = [System.Drawing.Color]::FromArgb(184, 203, 224)
$white = [System.Drawing.Color]::White

function New-RoundedRect([float]$x, [float]$y, [float]$w, [float]$h, [float]$r) {
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $r * 2
    $path.AddArc($x, $y, $d, $d, 180, 90)
    $path.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $path.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $path.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    return $path
}

function Draw-Box([float]$x, [float]$y, [float]$w, [float]$h, [string]$text, [System.Drawing.Color]$accent) {
    $path = New-RoundedRect $x $y $w $h 20
    $shadow = New-RoundedRect ($x + 6) ($y + 8) $w $h 20
    $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(22, 17, 36, 61))), $shadow)
    $g.FillPath((New-Object System.Drawing.SolidBrush($white)), $path)
    $g.DrawPath((New-Object System.Drawing.Pen($accent, 2.5)), $path)

    $format = New-Object System.Drawing.StringFormat
    $format.Alignment = [System.Drawing.StringAlignment]::Center
    $format.LineAlignment = [System.Drawing.StringAlignment]::Center
    $g.DrawString($text, $font, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.RectangleF($x + 12, $y + 8, $w - 24, $h - 16)), $format)
}

function Draw-Diamond([float]$x, [float]$y, [float]$w, [float]$h, [string]$text) {
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $path.AddPolygon(@(
        (New-Object System.Drawing.PointF(($x + $w / 2), $y)),
        (New-Object System.Drawing.PointF(($x + $w), ($y + $h / 2))),
        (New-Object System.Drawing.PointF(($x + $w / 2), ($y + $h))),
        (New-Object System.Drawing.PointF($x, ($y + $h / 2)))
    ))
    $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)), $path)
    $g.DrawPath((New-Object System.Drawing.Pen($blue, 2.5)), $path)
    $format = New-Object System.Drawing.StringFormat
    $format.Alignment = [System.Drawing.StringAlignment]::Center
    $format.LineAlignment = [System.Drawing.StringAlignment]::Center
    $g.DrawString($text, $font, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.RectangleF($x + 20, $y + 16, $w - 40, $h - 32)), $format)
}

function Draw-Arrow([float]$x1, [float]$y1, [float]$x2, [float]$y2, [string]$label = '') {
    $pen = New-Object System.Drawing.Pen($blue, 3)
    $cap = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(6, 6)
    $pen.CustomEndCap = $cap
    $g.DrawLine($pen, $x1, $y1, $x2, $y2)
    if ($label) {
        $mx = ($x1 + $x2) / 2
        $my = ($y1 + $y2) / 2
        $box = New-Object System.Drawing.RectangleF(($mx - 52), ($my - 12), 104, 22)
        $g.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(246, 249, 252))), $box)
        $format = New-Object System.Drawing.StringFormat
        $format.Alignment = [System.Drawing.StringAlignment]::Center
        $format.LineAlignment = [System.Drawing.StringAlignment]::Center
        $g.DrawString($label, $smallFont, (New-Object System.Drawing.SolidBrush($muted)), $box, $format)
    }
}

$g.Clear([System.Drawing.Color]::FromArgb(246, 249, 252))
$centerFormat = New-Object System.Drawing.StringFormat
$centerFormat.Alignment = [System.Drawing.StringAlignment]::Center
$g.DrawString('Activity Diagram', $titleFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.RectangleF(0, 40, $width, 60)), $centerFormat)
$g.DrawString('Student Faculty Chat and Availability Portal', $smallFont, (New-Object System.Drawing.SolidBrush($muted)), (New-Object System.Drawing.RectangleF(0, 100, $width, 28)), $centerFormat)

# Top common flow.
$g.FillEllipse((New-Object System.Drawing.SolidBrush($ink)), 870, 145, 60, 60)
Draw-Box 760 240 280 70 'Open Portal' $blue
Draw-Box 760 350 280 70 'Login / Register' $blue
Draw-Diamond 730 465 340 130 'Select User Role'

Draw-Arrow 900 205 900 240
Draw-Arrow 900 310 900 350
Draw-Arrow 900 420 900 465

# Role dashboards.
Draw-Box 165 650 300 76 'Student Dashboard' $green
Draw-Box 750 650 300 76 'Faculty Dashboard' $green
Draw-Box 1335 650 300 76 'Admin Dashboard' $green
Draw-Arrow 730 530 315 650 'Student'
Draw-Arrow 900 595 900 650 'Faculty'
Draw-Arrow 1070 530 1485 650 'Admin'

# Activities.
$student = @('View Faculty Availability', 'Chat with Faculty', 'Request Appointment', 'View Notifications', 'Submit Issue Report')
$faculty = @('Update Availability', 'Manage Timetable', 'Accept / Reject Appointment', 'Apply Leave', 'Chat with Students')
$admin = @('Create Faculty Account', 'Manage Users', 'Approve / Reject Leave', 'Publish Announcement', 'Review Issues and Logs')

$y = 790
foreach ($item in $student) {
    Draw-Box 120 $y 390 58 $item $border
    $y += 74
}
$y = 790
foreach ($item in $faculty) {
    Draw-Box 705 $y 390 58 $item $border
    $y += 74
}
$y = 790
foreach ($item in $admin) {
    Draw-Box 1290 $y 390 58 $item $border
    $y += 74
}

Draw-Arrow 315 726 315 790
Draw-Arrow 900 726 900 790
Draw-Arrow 1485 726 1485 790

Draw-Box 760 1160 280 62 'Store Data in Database' $blue
$g.FillEllipse((New-Object System.Drawing.SolidBrush($ink)), 870, 1260, 60, 60)
Draw-Arrow 315 1144 760 1190
Draw-Arrow 900 1144 900 1160
Draw-Arrow 1485 1144 1040 1190
Draw-Arrow 900 1222 900 1260

$footerFont = New-Object System.Drawing.Font('Segoe UI', 11, [System.Drawing.FontStyle]::Regular)
$g.DrawString('The activity diagram shows role-based workflows from portal access to database storage and logout/end.', $footerFont, (New-Object System.Drawing.SolidBrush($muted)), (New-Object System.Drawing.PointF(80, 1248)))

$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output $out
