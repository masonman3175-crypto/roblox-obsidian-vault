# Cuts a ChatGPT sprite sheet (flat green #00FF00 background) into square transparent PNGs.
# .\cut-sheet.ps1 -Sheet icons.png -Cols 3 -Rows 3 -Names Cone,Truck,... -OutDir Icons2 [-Size 512]
param([Parameter(Mandatory)][string]$Sheet,[int]$Cols=1,[int]$Rows=1,[Parameter(Mandatory)][string[]]$Names,[Parameter(Mandatory)][string]$OutDir,[int]$Size=512)
$ErrorActionPreference='Stop'
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Drawing2D; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Cutter {
  static double Green(byte[] p,int i){ return Math.Max(0, p[i+1]-Math.Max(p[i],p[i+2]))/255.0; } // 1 on the background, 0 on the dark outline
  public static string Cut(string file,int cols,int rows,string[] names,string dir,int size){
    Bitmap src=new Bitmap(file); int w=src.Width,h=src.Height;
    Bitmap b=src.Clone(new Rectangle(0,0,w,h),PixelFormat.Format32bppArgb); src.Dispose();
    BitmapData d=b.LockBits(new Rectangle(0,0,w,h),ImageLockMode.ReadWrite,PixelFormat.Format32bppArgb);
    byte[] p=new byte[w*h*4]; Marshal.Copy(d.Scan0,p,0,p.Length);
    int[] near=new int[w*h]; Queue<int> q=new Queue<int>();
    for(int i=0;i<w*h;i++){ if(Green(p,i*4)>0.72 && p[i*4+1]>200){ near[i]=1; q.Enqueue(i);} }
    // grow four pixels into the edge: only there can green be mixed in, so leaves and mint stay as drawn
    while(q.Count>0){ int i=q.Dequeue(); if(near[i]>=5) continue; int x=i%w,y=i/w;
      for(int k=0;k<4;k++){ int nx=x+(k==0?1:k==1?-1:0), ny=y+(k==2?1:k==3?-1:0); if(nx<0||ny<0||nx>=w||ny>=h) continue; int j=ny*w+nx; if(near[j]==0){ near[j]=near[i]+1; q.Enqueue(j);} } }
    for(int i=0;i<w*h;i++){ int o=i*4; double a=1;
      if(near[i]==1) a=0; else if(near[i]>1){ double g=Green(p,o); a=Math.Max(0,Math.Min(1,1-g*1.04)); if(a>0.97&&g<0.03) a=1;
        if(a>0){ p[o]=(byte)Math.Max(0,Math.Min(255,p[o]/a)); p[o+1]=(byte)Math.Max(0,Math.Min(255,(p[o+1]-(1-a)*255)/a)); p[o+2]=(byte)Math.Max(0,Math.Min(255,p[o+2]/a)); if(p[o+1]>Math.Max(p[o],p[o+2])) p[o+1]=Math.Max(p[o],p[o+2]); } }
      if(a<=0.02){ p[o]=0x40;p[o+1]=0x17;p[o+2]=0x1B; a=0; }
      p[o+3]=(byte)Math.Round(a*255); }
    // loose bits (crumbs, bubbles) follow the cell their middle is in
    int[] owner=new int[w*h]; for(int i=0;i<owner.Length;i++) owner[i]=-1;
    int n=cols*rows; int[] x0=new int[n],y0=new int[n],x1=new int[n],y1=new int[n]; for(int c=0;c<n;c++){x0[c]=w;y0[c]=h;x1[c]=-1;y1[c]=-1;}
    bool[] seen=new bool[w*h]; List<int> part=new List<int>();
    for(int s=0;s<w*h;s++){ if(seen[s]||p[s*4+3]<20) continue; part.Clear(); long sx=0,sy=0; seen[s]=true; q.Enqueue(s);
      while(q.Count>0){ int i=q.Dequeue(); part.Add(i); int x=i%w,y=i/w; sx+=x; sy+=y; for(int k=0;k<4;k++){ int nx=x+(k==0?1:k==1?-1:0), ny=y+(k==2?1:k==3?-1:0); if(nx<0||ny<0||nx>=w||ny>=h) continue; int j=ny*w+nx; if(!seen[j]&&p[j*4+3]>=20){ seen[j]=true; q.Enqueue(j);} } }
      if(part.Count<40){ foreach(int i in part) p[i*4+3]=0; continue; }
      int cell=(int)(sy/part.Count*rows/h)*cols+(int)(sx/part.Count*cols/w);
      foreach(int i in part){ owner[i]=cell; int x=i%w,y=i/w; if(x<x0[cell])x0[cell]=x; if(x>x1[cell])x1[cell]=x; if(y<y0[cell])y0[cell]=y; if(y>y1[cell])y1[cell]=y; } }
    b.UnlockBits(d); b.Dispose(); string log="";
    for(int c=0;c<n&&c<names.Length;c++){ if(names[c]=="-") continue; if(x1[c]<0) throw new Exception("Nothing in cell "+(c+1)+" "+names[c]);
      int cw=x1[c]-x0[c]+3,ch=y1[c]-y0[c]+3; Bitmap m=new Bitmap(cw,ch,PixelFormat.Format32bppArgb); BitmapData md=m.LockBits(new Rectangle(0,0,cw,ch),ImageLockMode.WriteOnly,PixelFormat.Format32bppArgb); byte[] o=new byte[md.Stride*ch];
      for(int y=0;y<ch;y++)for(int x=0;x<cw;x++){ int sx2=x0[c]-1+x,sy2=y0[c]-1+y,t=y*md.Stride+x*4; o[t]=0x40;o[t+1]=0x17;o[t+2]=0x1B; if(sx2<0||sy2<0||sx2>=w||sy2>=h) continue; int i=sy2*w+sx2; if(owner[i]==c||(owner[i]==-1&&p[i*4+3]>0&&p[i*4+3]<20)){ o[t]=p[i*4];o[t+1]=p[i*4+1];o[t+2]=p[i*4+2];o[t+3]=p[i*4+3]; } }
      Marshal.Copy(o,0,md.Scan0,o.Length); m.UnlockBits(md);
      double k2=(size-8.0)/Math.Max(cw,ch); int rw=(int)Math.Round(cw*k2),rh=(int)Math.Round(ch*k2);
      Bitmap f=new Bitmap(size,size,PixelFormat.Format32bppArgb); using(Graphics g=Graphics.FromImage(f)){ g.Clear(Color.FromArgb(0,0x1B,0x17,0x40)); g.InterpolationMode=InterpolationMode.HighQualityBicubic; g.PixelOffsetMode=PixelOffsetMode.HighQuality; g.CompositingQuality=CompositingQuality.HighQuality; g.DrawImage(m,new Rectangle((size-rw)/2,(size-rh)/2,rw,rh)); }
      f.Save(System.IO.Path.Combine(dir,names[c]+".png"),ImageFormat.Png); m.Dispose(); f.Dispose(); log+=names[c]+" "+cw+"x"+ch+"\n"; }
    return log; } }
'@
New-Item -ItemType Directory -Force $OutDir | Out-Null
[Cutter]::Cut((Resolve-Path $Sheet).Path,$Cols,$Rows,$Names,(Resolve-Path $OutDir).Path,$Size)
