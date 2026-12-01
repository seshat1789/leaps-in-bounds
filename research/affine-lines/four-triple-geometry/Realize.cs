using System;
using System.IO;
using System.Text;
using System.Numerics;
using System.Diagnostics;

partial class Realize {
    class Chart {
        public int p,q;
        public int[] pts=new int[8],flip=new int[8],xr=new int[8],yr=new int[8],s=new int[56];
        public void Set(int[,,] raw,int P,int Q){
            p=P;q=Q;
            for(int i=0,k=0;i<10;i++)if(i!=p&&i!=q){pts[k]=i;flip[k++]=raw[p,q,i];}
            int[] xx=new int[8],yy=new int[8];
            for(int i=0;i<8;i++)for(int j=0;j<8;j++){
                int f=flip[i]*flip[j];
                if(raw[q,pts[j],pts[i]]*f>0)xx[i]++;
                if(raw[p,pts[i],pts[j]]*f>0)yy[i]++;
            }
            int xmask=0,ymask=0;
            for(int i=0;i<8;i++){xmask|=1<<xx[i];ymask|=1<<yy[i];}
            for(int i=0;i<8;i++){
                xr[i]=yr[i]=0;
                for(int j=0;j<xx[i];j++)xr[i]+=(xmask>>j)&1;
                for(int j=0;j<yy[i];j++)yr[i]+=(ymask>>j)&1;
            }
            int idx=0;
            for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++)
                s[idx++]=raw[pts[i],pts[j],pts[k]]*flip[i]*flip[j]*flip[k];
        }
    }
    class Engine {
        int[,,] raw=new int[10,10,10];
        Chart[] charts=new Chart[90];
        int[] g=new int[8],x=new int[8];
        double[] ans=new double[7];Phase lp=new Phase();
        public long[,] pos=new long[10,3];
        uint rng;public long trials=0;
        public Engine(){for(int i=0;i<charts.Length;i++)charts[i]=new Chart();}
        uint Next(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
        int Gap(){double a=(Next()+1.0)/4294967297.0,b=(Next()+1.0)/4294967297.0;return Math.Max(1,(int)Math.Round(3*Math.Exp(1.3*Math.Sqrt(-2*Math.Log(a))*Math.Cos(2*Math.PI*b))));}
        public bool Find(byte[] key,int rounds){
            rng=2166136261;unchecked{for(int j=0;j<19;j++)rng=(rng^key[j])*16777619;}
            int t=0;int[] degree=new int[10];
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                bool zero=t==key[0]||t==key[1]||t==key[2]||t==key[3]; if(zero){degree[i]++;degree[j]++;degree[k]++;}
                int s=zero?0:(key[4+(t>>3)]&(128>>(t&7)))!=0?1:-1;
                
                raw[i,j,k]=raw[j,k,i]=raw[k,i,j]=s;raw[j,i,k]=raw[i,k,j]=raw[k,j,i]=-s;
            }
            
            int used=0,best=0;
#if LEGACY
            for(int p=0;p<10;p++)for(int q=0;q<10;q++)if(p!=q && degree[p]>=degree[q]){
#else
            for(int orient=0;orient<2;orient++)for(int p=0;p<10;p++)for(int q=0;q<10;q++)if(p!=q && (orient==0 ? degree[p]<=degree[q] : degree[p]>degree[q])){
#endif
                bool ok=true;for(int j=0;j<10;j++)if(j!=p&&j!=q&&raw[p,q,j]==0)ok=false;
#if LEGACY || MAXIMUM
                int cov=degree[p]+degree[q];if(!ok||cov<best)continue;
                if(cov>best){used=0;best=cov;}charts[used++].Set(raw,p,q);
#else
                int cov=degree[p]+degree[q];if(!ok||cov<3)continue;
                if(cov>best)best=cov;charts[used++].Set(raw,p,q);
#endif
            }
            if(best<3)throw new Exception("Insufficient cover");

            for(int r=0;r<rounds;r++){
                for(int j=1;j<8;j++)g[j]=g[j-1]+(r==0?1:Gap());

                for(int h=0;h<used;h++){
                    Chart ch=charts[h];
                    for(int i=0;i<8;i++)x[i]=g[ch.xr[i]];
                    int ng=7-degree[ch.p],nr=0,idx=0;
                    Array.Clear(eq,0,7);
                    for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++){
                        int sign=ch.s[idx++];
                        if(sign==0){for(int v=0;v<ng;v++)eq[v]=Coeff(ch,i,j,k,v);continue;}
                        double[] row=lp.d[nr++];Array.Clear(row,0,7);
                        for(int v=0;v<ng;v++)row[v]=-sign*Coeff(ch,i,j,k,v);
                    }
                    for(int v=0;v<ng;v++){double[] row=lp.d[nr++];Array.Clear(row,0,7);row[v]=-1;}
                    int pivot=-1;for(int v=0;v<ng;v++)if(eq[v]!=0&&(pivot<0||Math.Abs(eq[v])>Math.Abs(eq[pivot])))pivot=v;
#if LEGACY || MAXIMUM
                    if(best==3&&pivot<0)continue;
#else
                    if(degree[ch.p]+degree[ch.q]==3&&pivot<0)continue;
#endif
                    if(pivot>=0)for(int j=0;j<nr;j++){
                        double[] row=lp.d[j];double a=row[pivot]/eq[pivot];
                        for(int h2=0;h2<ng;h2++)row[h2]-=a*eq[h2];row[pivot]=0;
                    }
                    for(int j=nr;j<63;j++)Array.Copy(lp.d[0],lp.d[j],7);
                    trials++;if(lp.Solve(ans)&&Witness(ch,pivot,ng))return true;
                }
            }
            return false;
        }
        int[] eq=new int[7];
        int Coeff(Chart ch,int i,int j,int k,int v){return (ch.yr[i]>v?x[k]-x[j]:0)+(ch.yr[j]>v?x[i]-x[k]:0)+(ch.yr[k]>v?x[j]-x[i]:0);}
        bool Witness(Chart ch,int pivot,int ng){
            double scale=16.0*(1+g[7]);long[] sums=new long[8],gaps=new long[7];long divide=pivot<0?1:Math.Abs(eq[pivot]);
            try{checked{
                for(int i=0;i<ng;i++)if(i!=pivot){
                    if(double.IsNaN(ans[i])||Math.Abs(ans[i])*scale>1e13)return false;
                    long v=(long)Math.Round(ans[i]*scale);gaps[i]=v*divide;
                    if(pivot>=0)gaps[pivot]-=Math.Sign(eq[pivot])*v*eq[i];
                }
                for(int i=0;i<ng;i++){if(gaps[i]<=0)return false;sums[i+1]=sums[i]+gaps[i];}
            }}catch(OverflowException){return false;}
            Array.Clear(pos,0,30);pos[ch.p,0]=pos[ch.q,1]=1;
            for(int i=0;i<8;i++){int j=ch.pts[i],f=ch.flip[i];pos[j,0]=f*x[i];pos[j,1]=f*sums[ch.yr[i]];pos[j,2]=f;}
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
                long a=pos[i,0],b=pos[i,1],c=pos[i,2],d=pos[j,0],e=pos[j,1],f=pos[j,2],u=pos[k,0],v=pos[k,1],w=pos[k,2];
                int s;
                try{checked{s=Math.Sign(a*(e*w-f*v)-b*(d*w-f*u)+c*(d*v-e*u));}}
                catch(OverflowException){s=((BigInteger)a*((BigInteger)e*w-(BigInteger)f*v)-(BigInteger)b*((BigInteger)d*w-(BigInteger)f*u)+(BigInteger)c*((BigInteger)d*v-(BigInteger)e*u)).Sign;}
                if(s!=raw[i,j,k])return false;
            }
            return true;
        }
    }
    static void WriteVar(BinaryWriter w,long a){ulong z=unchecked((ulong)((a<<1)^(a>>63)));while(z>=128){w.Write((byte)((z&127)|128));z>>=7;}w.Write((byte)z);}
    static void Main(string[] args){
        int width=args.Length>3?17:20;
        byte[] zeros=new byte[4];
        if(width==17){
            string shape=args[3];if(shape.Length!=10)throw new FormatException("shape ID");
            int[] mask=new int[10];for(int i=0;i<10;i++)mask[i]=Convert.ToInt32(shape[i].ToString(),16);
            int nz=0,t=0;for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++)
                if((mask[i]&mask[j]&mask[k])!=0)zeros[nz++]=(byte)t;
            if(nz!=4)throw new FormatException("four triples required");
        }
        int rounds=Int32.Parse(args[2]);var engine=new Engine();var timer=Stopwatch.StartNew();
        int done=0,solved=0,m=0;Directory.CreateDirectory(args[1]);
        using(var reader=new BinaryReader(File.OpenRead(args[0])))
        using(var output=new BinaryWriter(new BufferedStream(File.Create(Path.Combine(args[1],"coords.bin")),65536)))
        using(var hard=new BinaryWriter(File.Create(Path.Combine(args[1],"hard.bin")))){
            while(reader.BaseStream.Position<reader.BaseStream.Length){
                byte[] record=reader.ReadBytes(width);if(record.Length!=width)throw new EndOfStreamException();
                byte[] key=record;
                if(width==17){key=new byte[20];Array.Copy(zeros,key,4);Array.Copy(record,0,key,4,16);}
                if(engine.Find(key,rounds)){solved++;m+=key[19];output.Write((byte)1);foreach(long v in engine.pos)WriteVar(output,v);}
                else{output.Write((byte)0);hard.Write(record);}
                done++;
            }
        }
        Console.WriteLine("tested={0} exact={1} marks={2} lps={3} time={4:F3}",done,solved,m,engine.trials,timer.Elapsed.TotalSeconds);
    }
}
