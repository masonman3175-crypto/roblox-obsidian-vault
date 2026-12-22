# White shapes the game tints: drift bits, and a car shape with a rim for the outline and aura cards.
param([string]$Glow,[string]$OutDir)
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Drawing; using System.Drawing.Imaging;
public static class Rim { public static void Run(string f,string ink,string rim,int R){ Bitmap s=new Bitmap(f); int w=s.Width,h=s.Height; double[] a=new double[w*h]; int m=(int)(w*0.055);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){Color c=s.GetPixel(x,y); double l=(c.R+c.G+c.B)/3.0; if(x<m||y<m||x>=w-m||y>=h-m){a[y*w+x]=0;continue;} a[y*w+x]=c.A/255.0*Math.Max(0,Math.Min(1,(48-l)/20));}
 Bitmap i=new Bitmap(w,h,PixelFormat.Format32bppArgb),o=new Bitmap(w,h,PixelFormat.Format32bppArgb);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){ double best=99; for(int dy=-R;dy<=R;dy++)for(int dx=-R;dx<=R;dx++){int nx=x+dx,ny=y+dy; if(nx<0||ny<0||nx>=w||ny>=h||a[ny*w+nx]<0.5)continue; double d=Math.Sqrt(dx*dx+dy*dy); if(d<best)best=d;} o.SetPixel(x,y,Color.FromArgb((int)(255*Math.Max(0,Math.Min(1,R-0.5-best))),255,255,255)); }
 double[] r=new double[w*h]; for(int y=0;y<h;y++)for(int x=0;x<w;x++) r[y*w+x]=o.GetPixel(x,y).A/255.0; // shape = the rim shrunk back, which closes every hole
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){ double best=99; if(r[y*w+x]>0.5) for(int dy=-R;dy<=R;dy++)for(int dx=-R;dx<=R;dx++){int nx=x+dx,ny=y+dy; if(nx<0||ny<0||nx>=w||ny>=h||r[ny*w+nx]<0.5) best=Math.Min(best,Math.Sqrt(dx*dx+dy*dy));} else best=0; i.SetPixel(x,y,Color.FromArgb((int)(255*Math.Max(0,Math.Min(1,best-(R-2)))),255,255,255)); }
 i.Save(ink,ImageFormat.Png); o.Save(rim,ImageFormat.Png); } }
"@
[Rim]::Run($Glow,"$OutDir\CarShape.png","$OutDir\CarRim.png",15)
function Shape($name,[scriptblock]$draw){ $b=New-Object Drawing.Bitmap 128,128; $g=[Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'; $g.Clear([Drawing.Color]::FromArgb(0,255,255,255)); $g.TranslateTransform(64,64); & $draw $g; $b.Save("$OutDir\$name.png"); $g.Dispose(); $b.Dispose() }
$W=[Drawing.Brushes]::White
function Pen($w){ $p=New-Object Drawing.Pen ([Drawing.Color]::White),$w; $p.StartCap='Round';$p.EndCap='Round';$p.LineJoin='Round'; $p }
function Pts($l){ ,([Drawing.PointF[]]($l|%{New-Object Drawing.PointF $_[0],$_[1]})) }
Shape BitFlake { param($g) for($i=0;$i -lt 6;$i++){ $g.DrawLine((Pen 9),0,0,0,-52); $g.DrawLine((Pen 7),0,-30,14,-44); $g.DrawLine((Pen 7),0,-30,-14,-44); $g.RotateTransform(60) } }
Shape BitHeart { param($g) $p=New-Object Drawing.Drawing2D.GraphicsPath; $p.AddBezier(0,48,-70,4,-50,-56,0,-20); $p.AddBezier(0,-20,50,-56,70,4,0,48); $g.FillPath($W,$p); $g.DrawPath((Pen 8),$p) }
Shape BitStar { param($g) $l=0..9|%{ $r=if($_%2){24}else{50}; ,@(($r*[math]::Sin($_*[math]::PI/5)),(-$r*[math]::Cos($_*[math]::PI/5))) }; $q=Pts $l; $g.FillPolygon($W,$q); $g.DrawPolygon((Pen 12),$q) }
Shape BitBolt { param($g) $q=Pts @(@(14,-50),@(-28,8),@(-4,8),@(-14,50),@(28,-10),@(4,-10)); $g.FillPolygon($W,$q); $g.DrawPolygon((Pen 8),$q) }
Shape BitPetal { param($g) $p=New-Object Drawing.Drawing2D.GraphicsPath; $p.AddBezier(0,50,-60,10,-34,-46,-8,-46); $p.AddLine(-8,-46,0,-34); $p.AddLine(0,-34,8,-46); $p.AddBezier(8,-46,34,-46,60,10,0,50); $g.FillPath($W,$p) }
Shape BitCoin { param($g) $g.DrawEllipse((Pen 12),-46,-46,92,92); $g.FillEllipse($W,-32,-32,64,64) }
Shape BitDot { param($g) $g.FillRectangle($W,-34,-34,68,68); $g.DrawRectangle((Pen 20),-34,-34,68,68) }
