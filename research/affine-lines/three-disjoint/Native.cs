using System;
using System.IO;
using System.Text;
using System.Numerics;
using System.Diagnostics;

partial class Realize {
    class Chart {
        public int p,q,lo,mid,hi; public int[] yRep=new int[7];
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
                {
                    s[idx++]=raw[pts[i],pts[j],pts[k]]*flip[i]*flip[j]*flip[k];
                    if(s[idx-1]==0){int[] abc={i,j,k};Array.Sort(abc,(v,z)=>xr[v].CompareTo(xr[z]));lo=abc[0];mid=abc[1];hi=abc[2];}
                }
            for(int i=0;i<8;i++)yRep[yr[i]]=i;
        }
    }
    class Engine {
        int[,,] raw=new int[10,10,10];
        Chart[] charts=new Chart[54];
        int[] g=new int[7],x=new int[8],old=new int[9];
        int[,] yco=new int[8,5]; double[] ans=new double[5];Phase lp=new Phase();
        public long[,] pos=new long[10,3];
        uint rng;public long trials=0;
        public Engine(){for(int i=0;i<charts.Length;i++)charts[i]=new Chart();}
        uint Next(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
        int Gap(){double a=(Next()+1.0)/4294967297.0,b=(Next()+1.0)/4294967297.0;return Math.Max(1,(int)Math.Round(3*Math.Exp(1.3*Math.Sqrt(-2*Math.Log(a))*Math.Cos(2*Math.PI*b))));}
        public bool Find(byte[] key,int rounds){
            rng=2166136261;unchecked{for(int j=0;j<18;j++)rng=(rng^key[j])*16777619;}
            int t=0,z=0;
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                int s=t==key[0]||t==key[1]||t==key[2]?0:(key[3+(t>>3)]&(128>>(t&7)))!=0?1:-1;
                if(s==0){old[z++]=i;old[z++]=j;old[z++]=k;}
                raw[i,j,k]=raw[j,k,i]=raw[k,i,j]=s;raw[j,i,k]=raw[i,k,j]=raw[k,j,i]=-s;
            }
            int chart=0;
            for(int line=0;line<3;line++)for(int other=0;other<3;other++)if(line!=other)
                for(int a=0;a<3;a++)for(int b=0;b<3;b++)charts[chart++].Set(raw,old[3*line+a],old[3*other+b]);
            for(int r=0;r<rounds;r++){
                for(int j=1;j<7;j++)g[j]=g[j-1]+(r==0?1:Gap());
                foreach(Chart ch in charts){
                    for(int i=0;i<8;i++)x[i]=g[ch.xr[i]];
                    int del=ch.yr[ch.mid],D=x[ch.hi]-x[ch.lo];
                    for(int i=0;i<8;i++)if(i!=ch.mid){
                        int rank=ch.yr[i]-(ch.yr[i]>del?1:0);
                        for(int h=0;h<5;h++)yco[i,h]=rank>h?D:0;
                    }
                    for(int h=0;h<5;h++)yco[ch.mid,h]=(yco[ch.lo,h]!=0?x[ch.hi]-x[ch.mid]:0)+(yco[ch.hi,h]!=0?x[ch.mid]-x[ch.lo]:0);
                    for(int y=0;y<6;y++)for(int h=0;h<5;h++)
                        lp.d[y][h]=-(yco[ch.yRep[y+1],h]-yco[ch.yRep[y],h]);
                    int idx=0,rowid=6;
                    for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++){
                        int sign=ch.s[idx++];if(sign==0)continue;
                        double[] row=lp.d[rowid++];
                        for(int h=0;h<5;h++)row[h]=-sign*((double)yco[i,h]*(x[k]-x[j])+(double)yco[j,h]*(x[i]-x[k])+(double)yco[k,h]*(x[j]-x[i]));
                    }
                    trials++;
                    if(lp.Solve(ans)&&Witness(ch))return true;
                }
            }
            return false;
        }
        bool Witness(Chart ch){
            double scale=8.0*(1+g[6])*(1+g[6]);
            long[] gaps=new long[5];
            for(int i=0;i<5;i++){
                if(double.IsNaN(ans[i])||Math.Abs(ans[i])*scale>1e14)return false;
                gaps[i]=(long)Math.Round(ans[i]*scale);
            }
            Array.Clear(pos,0,30);pos[ch.p,0]=pos[ch.q,1]=1;
            try{checked{
                for(int i=0;i<8;i++){int j=ch.pts[i],f=ch.flip[i];long y=0;
                    for(int h=0;h<5;h++)y+=gaps[h]*yco[i,h];
                    pos[j,0]=f*x[i];pos[j,1]=f*y;pos[j,2]=f;
                }
            }}catch(OverflowException){return false;}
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
        int rounds=Int32.Parse(args[2]);var engine=new Engine();var timer=Stopwatch.StartNew();
        int done=0,solved=0,m=0;Directory.CreateDirectory(args[1]);
        using(var reader=new BinaryReader(File.OpenRead(args[0])))
        using(var output=new BinaryWriter(new BufferedStream(File.Create(Path.Combine(args[1],"coords.bin")),65536)))
        using(var hard=new BinaryWriter(File.Create(Path.Combine(args[1],"hard.bin")))){
            while(reader.BaseStream.Position<reader.BaseStream.Length){
                byte[] key=reader.ReadBytes(19);if(key.Length!=19)throw new EndOfStreamException();
                if(engine.Find(key,rounds)){solved++;m+=key[18];output.Write((byte)1);foreach(long v in engine.pos)WriteVar(output,v);}
                else{output.Write((byte)0);hard.Write(key);}
                done++;
            }
        }
        Console.WriteLine("tested={0} exact={1} marks={2} lps={3} time={4:F3}",done,solved,m,engine.trials,timer.Elapsed.TotalSeconds);
    }
}
