using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Globalization;
using System.Numerics;

partial class Realize {
    const int M=48,N=7,RHS=8,ART=7;
    // Phase I of the inequality simplex. Variables are the six positive
    // adjacent y gaps and the positive magnitude of the third direction.
    class Phase {
        public readonly double[][] d=new double[M+1][];
        int[] basic=new int[M],nonbasic=new int[N+1];
        public Phase(){for(int r=0;r<=M;r++)d[r]=new double[N+2];}
        void Pivot(int r,int s){
            double[] row=d[r];double inv=1/row[s];
            for(int i=0;i<=M;i++){
                if(i==r)continue;
                double[] dst=d[i];double ratio=dst[s]*inv;
                if(ratio==0)continue;
                for(int j=0;j<=RHS;j++)if(j!=s)dst[j]-=row[j]*ratio;
                dst[s]=-ratio;
            }
            for(int j=0;j<=RHS;j++)if(j!=s)row[j]*=inv;
            row[s]=inv;int t=basic[r];basic[r]=nonbasic[s];nonbasic[s]=t;
        }
        public bool Solve(double[] ans){
            for(int i=0;i<M;i++){d[i][ART]=-1;d[i][RHS]=-1;basic[i]=N+i;}
            Array.Clear(d[M],0,N+2);d[M][ART]=1;
            for(int i=0;i<N;i++)nonbasic[i]=i;nonbasic[ART]=-1;
            Pivot(0,ART);
            const double eps=1e-9;
            for(int iter=0;iter<250;iter++){
                if(d[M][RHS]>-eps){
                    Array.Clear(ans,0,N);
                    for(int i=0;i<M;i++)if(basic[i]>=0&&basic[i]<N)ans[basic[i]]=d[i][RHS];
                    return true;
                }
                int s=-1;
                for(int j=0;j<=N;j++){
                    double a=d[M][j];
                    if(a<-eps&&(s<0||a<d[M][s]-eps||(Math.Abs(a-d[M][s])<=eps&&nonbasic[j]<nonbasic[s])))s=j;
                }
                if(s<0)return false;
                int r=-1;double best=0;
                for(int i=0;i<M;i++){
                    if(d[i][s]<=eps)continue;
                    double ratio=d[i][RHS]/d[i][s];
                    if(r<0||ratio<best-eps||(Math.Abs(ratio-best)<=eps&&basic[i]<basic[r])){r=i;best=ratio;}
                }
                if(r<0)return false;
                Pivot(r,s);
            }
            return false;
        }
    }
    class Chart {
        public int p,q,r,U,V;
        public int[] pts=new int[7],flip=new int[7],xr=new int[7],yr=new int[7],dr=new int[7],diag=new int[7],yorder=new int[7],ts=new int[35];
        public void Set(int[,,] raw,int P,int Q,int R){
            p=P;q=Q;r=R;
            for(int i=0,k=0;i<10;i++)if(i!=p&&i!=q&&i!=r){pts[k]=i;flip[k++]=raw[p,q,i];}
            U=-raw[q,r,pts[0]]*flip[0];V=raw[p,r,pts[0]]*flip[0];
            for(int i=0;i<7;i++){
                int x=0,y=0,z=0;
                for(int j=0;j<7;j++){
                    int f=flip[i]*flip[j];
                    if(f*raw[q,pts[j],pts[i]]>0)x++;
                    if(f*raw[p,pts[j],pts[i]]>0)y++;
                    if(f*raw[r,pts[j],pts[i]]>0)z++;
                }
                xr[i]=x;yr[i]=y;dr[i]=z;diag[z]=i;yorder[y]=i;
            }
            int u=0;
            for(int i=0;i<5;i++)for(int j=i+1;j<6;j++)for(int k=j+1;k<7;k++)
                ts[u++]=raw[pts[i],pts[j],pts[k]]*flip[i]*flip[j]*flip[k];
        }
    }
    class Engine {
        int[,,] sign=new int[10,10,10];Chart[] ch=new Chart[6];Phase lp=new Phase();
        int[] horizon=new int[3],g=new int[7],x=new int[7];double[] ans=new double[7],y=new double[7];
        public long[,] pts=new long[10,3];
        uint rng;public long trials=0,invalid=0;public int used;public int skipFirst=0;
        public Engine(){for(int i=0;i<6;i++)ch[i]=new Chart();}
        uint Next(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
        int Gap(int attempt){
            double a=(Next()+1.0)/4294967297.0,b=(Next()+1.0)/4294967297.0;
            double z=Math.Sqrt(-2*Math.Log(a))*Math.Cos(2*Math.PI*b);
            if(attempt<16000)return Math.Max(1,(int)Math.Round(3*Math.Exp(1.3*z)));
            int mode=attempt%5;
            if(mode==0)return 5+(int)(Next()%2048);
            if(mode==1)return Math.Max(1,(int)Math.Min(1000000,Math.Round(256*Math.Exp(2.2*z))));
            if(mode==2)return Math.Max(1,(int)Math.Round(8192*Math.Exp(0.65*z)));
            if(mode==3)return (1+(int)(Next()%128))<<(int)(Next()%14);
            return Math.Max(1,(int)Math.Min(1000000,Math.Round(128*Math.Exp(3.1*z))));
        }
        void Load(string s){
            int n=0;var flats=new System.Collections.Generic.List<int[]>();int[] degree=new int[10];
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
                char c=s[n++];int v=c=='+'?1:c=='-'?-1:0;
                if(v==0){if(c!='0')throw new InvalidDataException("sign");flats.Add(new[]{i,j,k});degree[i]++;degree[j]++;degree[k]++;}
                sign[i,j,k]=sign[j,k,i]=sign[k,i,j]=v;
                sign[j,i,k]=sign[i,k,j]=sign[k,j,i]=-v;
            }
            int idx=0;
            foreach(var t in flats){
                int r=Array.Find(t,v=>degree[v]==1);int[] other=Array.FindAll(t,v=>degree[v]==2);
                if(other.Length!=2)throw new InvalidDataException("not a triangle");
                ch[idx++].Set(sign,other[0],other[1],r);
                ch[idx++].Set(sign,other[1],other[0],r);
            }
            if(idx!=6)throw new InvalidDataException("three sides required");
        }
        void Build(Chart t){
            for(int i=0;i<7;i++)x[i]=g[t.xr[i]];
            int row=0;
            // Each tableau row represents -A*z <= -1.
            for(int h=0;h<6;h++){
                double[] b=lp.d[row++];Array.Clear(b,0,7);b[h]=-1;
            }
            for(int h=0;h<6;h++){
                int l=t.diag[h],k=t.diag[h+1];double[] b=lp.d[row++];
                for(int a=0;a<6;a++)b[a]=t.U*((t.yr[k]<=a?1:0)-(t.yr[l]<=a?1:0));
                b[6]=(x[l]-x[k])*t.V;
            }
            int index=0;
            for(int i=0;i<5;i++)for(int j=i+1;j<6;j++)for(int k=j+1;k<7;k++){
                double[] b=lp.d[row++];int s=t.ts[index++];
                int a=(x[k]-x[j])*s,c=(x[i]-x[k])*s,e=(x[j]-x[i])*s;
                for(int h=0;h<6;h++)b[h]=-((t.yr[i]<=h?a:0)+(t.yr[j]<=h?c:0)+(t.yr[k]<=h?e:0));
                b[6]=0;
            }
            double[] last=lp.d[row];Array.Clear(last,0,7);last[6]=-1;
        }
        bool Lift(Chart t){
            double scale=8*(1+g[6]);
            for(int i=0;i<7;i++){double sum=0;for(int h=t.yr[i];h<6;h++)sum+=ans[h];y[i]=sum;}
            for(int i=0;i<7;i++)if(Double.IsNaN(ans[i])||Math.Abs(ans[i])*scale>1e14)return false;
            Array.Clear(pts,0,30);pts[t.p,0]=1;pts[t.q,1]=1;pts[t.r,0]=t.U;pts[t.r,1]=(long)Math.Round(ans[6]*scale)*t.V;
            for(int i=0;i<7;i++){int a=t.pts[i],f=t.flip[i];pts[a,0]=f*x[i];pts[a,1]=f*(long)Math.Round(y[i]*scale);pts[a,2]=f;}
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
                long a=pts[i,0],b=pts[i,1],c=pts[i,2],d=pts[j,0],e=pts[j,1],f=pts[j,2],u=pts[k,0],v=pts[k,1],w=pts[k,2];
                int val;
                try{checked{val=Math.Sign(a*(e*w-f*v)-b*(d*w-f*u)+c*(d*v-e*u));}}
                catch(OverflowException){val=((BigInteger)a*((BigInteger)e*w-(BigInteger)f*v)-(BigInteger)b*((BigInteger)d*w-(BigInteger)f*u)+(BigInteger)c*((BigInteger)d*v-(BigInteger)e*u)).Sign;}
                if(val!=sign[i,j,k])return false;
            }
            return true;
        }
        public bool Find(string word,int attempts,uint seed){
            rng=(seed==0?1:seed);Load(word);
            for(int a=0;a<attempts;a++){
                g[0]=0;for(int j=1;j<7;j++)g[j]=g[j-1]+(a==0?1:Gap(a));
                if(a<skipFirst)continue;
                for(int h=0;h<6;h++){
                    Chart t=ch[h];trials++;Build(t);
                    if(!lp.Solve(ans))continue;
                    if(Lift(t)){used=a+1;return true;}
                    invalid++;
                }
            }
            return false;
        }
    }
    static string Word(string row){
        int at=row.IndexOf("\"word\"",StringComparison.Ordinal);if(at<0)throw new InvalidDataException("missing word");
        at=row.IndexOf(':',at);at=row.IndexOf('"',at)+1;return row.Substring(at,120);
    }
    static void Main(string[] args){
        CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;
        
        if(args[0]=="binary"){Binary(args);return;}
        int attempts=int.Parse(args[3]),loop=args.Length>4?int.Parse(args[4]):1;
        var engine=new Engine();var timer=Stopwatch.StartNew();int rows=0,success=0;
        using(var dst=new StreamWriter(args[1],false))using(var failed=new StreamWriter(args[2],false)){
            for(int pass=0;pass<loop;pass++)foreach(string row in File.ReadLines(args[0])){
                rows++;string word=Word(row);
                uint seed=2166136261;unchecked{foreach(char c in word)seed=(seed^(uint)c)*16777619;}
                if(!engine.Find(word,attempts,seed)){if(pass==0)failed.WriteLine(row);continue;}
                success++;if(pass!=0)continue;
                dst.Write(row.Substring(0,row.LastIndexOf('}')));dst.Write(",\"points\":[");
                for(int i=0;i<10;i++){if(i>0)dst.Write(',');dst.Write("[{0},{1},{2}]",engine.pts[i,0],engine.pts[i,1],engine.pts[i,2]);}
                dst.WriteLine("]}");
            }
        }
        Console.WriteLine("{0}/{1} solved; {2} LPs; {3} rejected lifts; {4:F4}s wall {5:F4}s CPU {6:F1} rows/s",success,rows,engine.trials,engine.invalid,timer.Elapsed.TotalSeconds,Process.GetCurrentProcess().TotalProcessorTime.TotalSeconds,rows/timer.Elapsed.TotalSeconds);
    }
}
