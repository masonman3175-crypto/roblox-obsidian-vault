# Turns a ChatGPT sheet with a flat light grey background into the green one cut-sheet.ps1 wants.
# Icons need a dark navy outline: the soft edge is rebuilt as navy over green.
param([Parameter(Mandatory)][string]$Sheet,[Parameter(Mandatory)][string]$Out)
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Greener { public static int Run(string f,string o){ Bitmap s=new Bitmap(f); int w=s.Width,h=s.Height; Bitmap b=s.Clone(new Rectangle(0,0,w,h),PixelFormat.Format32bppArgb); s.Dispose();
 BitmapData d=b.LockBits(new Rectangle(0,0,w,h),ImageLockMode.ReadWrite,PixelFormat.Format32bppArgb); byte[] p=new byte[w*h*4]; Marshal.Copy(d.Scan0,p,0,p.Length);
 int bg=(p[0]+p[1]+p[2])/3; int[] near=new int[w*h]; bool[] seen=new bool[w*h]; Queue<int> q=new Queue<int>(), ring=new Queue<int>(); List<int> part=new List<int>();
 Func<int,bool> grey=i=>{int r=p[i*4+2],g=p[i*4+1],bl=p[i*4];return Math.Abs(r-bg)<11&&Math.Abs(g-bg)<11&&Math.Abs(bl-bg)<11&&Math.Max(r,Math.Max(g,bl))-Math.Min(r,Math.Min(g,bl))<8;};
 for(int st=0;st<w*h;st++){ if(seen[st]||!grey(st)) continue; part.Clear(); seen[st]=true; q.Enqueue(st); bool edge=false; long sum=0,sq=0;
  while(q.Count>0){int i=q.Dequeue();part.Add(i);int x=i%w,y=i/w; if(x==0||y==0||x==w-1||y==h-1)edge=true; int v=p[i*4+1]; sum+=v; sq+=v*v; for(int k=0;k<4;k++){int nx=x+(k==0?1:k==1?-1:0),ny=y+(k==2?1:k==3?-1:0);if(nx<0||ny<0||nx>=w||ny>=h)continue;int j=ny*w+nx;if(!seen[j]&&grey(j)){seen[j]=true;q.Enqueue(j);}}}
  double m=(double)sum/part.Count, sd=Math.Sqrt(Math.Max(0,(double)sq/part.Count-m*m));
  if(edge||(part.Count>250&&sd<2.6&&Math.Abs(m-bg)<3)) foreach(int i in part){near[i]=1;ring.Enqueue(i);} }
 while(ring.Count>0){int i=ring.Dequeue(); if(near[i]>=5)continue; int x=i%w,y=i/w; for(int k=0;k<4;k++){int nx=x+(k==0?1:k==1?-1:0),ny=y+(k==2?1:k==3?-1:0);if(nx<0||ny<0||nx>=w||ny>=h)continue;int j=ny*w+nx;if(near[j]==0){near[j]=near[i]+1;ring.Enqueue(j);}}}
 int n=0; for(int i=0;i<w*h;i++){int t=i*4; if(near[i]==1){p[t]=0;p[t+1]=255;p[t+2]=0;n++;} else if(near[i]>1){double l=(p[t]+p[t+1]+p[t+2])/3.0,a=(bg-l)/(bg-38.0); if(a<0.97){a=Math.Max(0,Math.Min(1,a)); p[t]=(byte)(0x40*a);p[t+1]=(byte)(0x17*a+255*(1-a));p[t+2]=(byte)(0x1B*a);}}}
 for(int i=0;i<w*h;i++) if(near[i]==0){int t=i*4,m=Math.Max(p[t],p[t+2]),lift=p[t+1]-150-m; if(lift>0){p[t]=(byte)(p[t]+lift);p[t+2]=(byte)(p[t+2]+lift);}} // greens inside an icon stay
 Marshal.Copy(p,0,d.Scan0,p.Length); b.UnlockBits(d); b.Save(o,ImageFormat.Png); b.Dispose(); return n; } }
'@
[Greener]::Run((Resolve-Path $Sheet).Path,$Out)
