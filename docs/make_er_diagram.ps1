Add-Type -AssemblyName System.Drawing

$out = 'C:\Users\raksh\OneDrive\Desktop\darling\docs\er_database_schema_diagram.png'
$width = 2000
$height = 1400
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit

$titleFont = New-Object System.Drawing.Font('Segoe UI', 34, [System.Drawing.FontStyle]::Bold)
$headFont = New-Object System.Drawing.Font('Segoe UI', 14, [System.Drawing.FontStyle]::Bold)
$fieldFont = New-Object System.Drawing.Font('Segoe UI', 9, [System.Drawing.FontStyle]::Regular)
$relFont = New-Object System.Drawing.Font('Segoe UI', 9, [System.Drawing.FontStyle]::Bold)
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

function Draw-Entity(
    [System.Drawing.Graphics]$graphics,
    [float]$x,
    [float]$y,
    [float]$w,
    [float]$h,
    [string]$name,
    [string[]]$fields,
    [System.Drawing.Color]$accent
) {
    $path = New-RoundedRect $x $y $w $h 16
    $shadow = New-RoundedRect ($x + 6) ($y + 8) $w $h 16
    $graphics.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(22, 17, 36, 61))), $shadow)
    $graphics.FillPath((New-Object System.Drawing.SolidBrush($white)), $path)
    $graphics.DrawPath((New-Object System.Drawing.Pen($border, 2)), $path)
    $graphics.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(235, 245, 255))), $x, $y, $w, 38)
    $graphics.DrawLine((New-Object System.Drawing.Pen($border, 2)), $x, ($y + 38), ($x + $w), ($y + 38))

    $format = New-Object System.Drawing.StringFormat
    $format.Alignment = [System.Drawing.StringAlignment]::Center
    $format.LineAlignment = [System.Drawing.StringAlignment]::Center
    $graphics.DrawString($name, $headFont, (New-Object System.Drawing.SolidBrush($accent)), (New-Object System.Drawing.RectangleF($x, $y, $w, 36)), $format)

    $fieldY = $y + 50
    foreach ($field in $fields) {
        $graphics.DrawString($field, $fieldFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.PointF(($x + 12), $fieldY)))
        $fieldY += 18
    }
}

function Draw-Arrow(
    [System.Drawing.Graphics]$graphics,
    [float]$x1,
    [float]$y1,
    [float]$x2,
    [float]$y2,
    [string]$label
) {
    $pen = New-Object System.Drawing.Pen($blue, 2.5)
    $cap = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(5, 5)
    $pen.CustomEndCap = $cap
    $graphics.DrawLine($pen, $x1, $y1, $x2, $y2)

    $mx = ($x1 + $x2) / 2
    $my = ($y1 + $y2) / 2
    $box = New-Object System.Drawing.RectangleF(($mx - 24), ($my - 11), 48, 20)
    $graphics.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(246, 249, 252))), $box)
    $format = New-Object System.Drawing.StringFormat
    $format.Alignment = [System.Drawing.StringAlignment]::Center
    $format.LineAlignment = [System.Drawing.StringAlignment]::Center
    $graphics.DrawString($label, $relFont, (New-Object System.Drawing.SolidBrush($muted)), $box, $format)
}

$g.Clear([System.Drawing.Color]::FromArgb(246, 249, 252))
$centerFormat = New-Object System.Drawing.StringFormat
$centerFormat.Alignment = [System.Drawing.StringAlignment]::Center
$g.DrawString('Entity-Relationship and Database Schema', $titleFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.RectangleF(0, 38, $width, 60)), $centerFormat)
$g.DrawString('Student Faculty Chat and Availability Portal', $fieldFont, (New-Object System.Drawing.SolidBrush($muted)), (New-Object System.Drawing.RectangleF(0, 98, $width, 28)), $centerFormat)

Draw-Entity $g 830 150 340 210 'User' @('PK id', 'username', 'email', 'role', 'status', 'department', 'last_seen', 'is_blocked') $blue

Draw-Entity $g 80 500 285 198 'Appointment' @('PK id', 'FK student -> User', 'FK faculty -> User', 'date_time', 'reason', 'status', 'meeting_mode') $green
Draw-Entity $g 430 500 285 215 'Message' @('PK id', 'FK sender -> User', 'FK receiver -> User', 'content', 'message_type', 'delivery_status', 'timestamp') $green
Draw-Entity $g 780 500 285 180 'FacultyAvailability' @('PK id', 'OneToOne faculty -> User', 'manual_status', 'auto_status', 'auto_reply_enabled') $green
Draw-Entity $g 1130 500 285 180 'TimetableEntry' @('PK id', 'FK faculty -> User', 'weekday', 'start_time', 'end_time', 'subject') $green
Draw-Entity $g 1480 500 285 180 'LeaveRequest' @('PK id', 'FK faculty -> User', 'start_date', 'end_date', 'reason', 'status') $green

Draw-Entity $g 80 850 285 180 'Notification' @('PK id', 'FK recipient -> User', 'title', 'body', 'notification_type', 'is_read') $green
Draw-Entity $g 430 850 285 180 'Announcement' @('PK id', 'FK created_by -> User', 'title', 'body', 'audience', 'is_active') $green
Draw-Entity $g 780 850 285 180 'IssueReport' @('PK id', 'FK reporter -> User', 'category', 'title', 'description', 'status') $green
Draw-Entity $g 1130 850 285 160 'MessageAttachment' @('PK id', 'FK message -> Message', 'file', 'file_name', 'file_type') $blue
Draw-Entity $g 1480 850 285 160 'MessageReaction' @('PK id', 'FK message -> Message', 'FK user -> User', 'emoji') $blue

Draw-Entity $g 830 1140 340 160 'ActivityLog' @('PK id', 'FK user -> User', 'action', 'metadata', 'created_at') $blue

# User relationships to project modules.
Draw-Arrow $g 830 255 365 555 '1:N'
Draw-Arrow $g 830 280 715 560 '1:N'
Draw-Arrow $g 990 360 925 500 '1:1'
Draw-Arrow $g 1170 255 1272 500 '1:N'
Draw-Arrow $g 1170 275 1622 500 '1:N'
Draw-Arrow $g 830 325 365 900 '1:N'
Draw-Arrow $g 870 360 572 850 '1:N'
Draw-Arrow $g 1000 360 922 850 '1:N'
Draw-Arrow $g 1170 320 1622 850 '1:N'
Draw-Arrow $g 1000 360 1000 1140 '1:N'

# Message child relationships.
Draw-Arrow $g 572 715 1272 850 '1:N'
Draw-Arrow $g 715 705 1480 890 '1:N'

$legendPath = New-RoundedRect 80 1145 470 150 18
$g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(250, 252, 255))), $legendPath)
$g.DrawPath((New-Object System.Drawing.Pen($border, 2)), $legendPath)
$g.DrawString('Legend', $headFont, (New-Object System.Drawing.SolidBrush($blue)), (New-Object System.Drawing.PointF(105, 1168)))
$g.DrawString('PK = Primary Key', $fieldFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.PointF(105, 1200)))
$g.DrawString('FK = Foreign Key', $fieldFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.PointF(105, 1222)))
$g.DrawString('1:N = One record related to many records', $fieldFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.PointF(105, 1244)))
$g.DrawString('1:1 = One-to-one relationship', $fieldFont, (New-Object System.Drawing.SolidBrush($ink)), (New-Object System.Drawing.PointF(105, 1266)))

$footerFont = New-Object System.Drawing.Font('Segoe UI', 11, [System.Drawing.FontStyle]::Regular)
$g.DrawString('Main Django auth support tables are omitted for clarity.', $footerFont, (New-Object System.Drawing.SolidBrush($muted)), (New-Object System.Drawing.PointF(80, 1330)))

$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output $out
