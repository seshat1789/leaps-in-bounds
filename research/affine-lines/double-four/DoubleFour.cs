using System;
using System.IO;
using System.Text;
using System.Numerics;
using System.Diagnostics;

partial class SharedSolver {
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
        Chart[] charts=new Chart[32];
        int[] g=new int[7],x=new int[8];
        double[] ans=new double[6];Phase lp=new Phase();
        public long[,] pos=new long[10,3];
        uint rng;public long trials=0;
        public Engine(){for(int i=0;i<charts.Length;i++)charts[i]=new Chart();}
        uint Next(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
        int Gap(int r){double a=(Next()+1.0)/4294967297.0,b=(Next()+1.0)/4294967297.0;double z=Math.Sqrt(-2*Math.Log(a))*Math.Cos(2*Math.PI*b);double v=r<96 || r%3==0?3*Math.Exp(1.3*z):r%3==1?100*Math.Exp(1.7*z):Math.Exp(10*a);return Math.Max(1,(int)Math.Round(Math.Min(100000,v)));}
        public long invalid=0;
        public long[,] pts {get{return pos;}}
        public bool Find(string word,int rounds,uint seed){
            rng=seed==0?1:seed;
            int t=0;
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                int s=word[t]=='+'?1:word[t]=='-'?-1:0;
                raw[i,j,k]=raw[j,k,i]=raw[k,i,j]=s;raw[j,i,k]=raw[i,k,j]=raw[k,j,i]=-s;
            }
            int[] flats=new int[2];int count=0;
            for(int d=3;d<10;d++)for(int c=2;c<d;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++){
                if(raw[a,b,c]==0&&raw[a,b,d]==0&&raw[a,c,d]==0&&raw[b,c,d]==0)
                    flats[count++]=(1<<a)|(1<<b)|(1<<c)|(1<<d);
            }
            if(count!=2)throw new InvalidDataException("Expected two four-point flats");
            int used=0;
            for(int a=0;a<10;a++)for(int b=0;b<10;b++){
                if((((flats[0]&~flats[1])>>a)&1)==0||(((flats[1]&~flats[0])>>b)&1)==0)continue;
                charts[used++].Set(raw,a,b);charts[used++].Set(raw,b,a);
            }
            for(int r=0;r<rounds;r++){
                for(int j=1;j<7;j++)g[j]=g[j-1]+(r==0?1:Gap(r));
                for(int chart=0;chart<used;chart++){
                    Chart ch=charts[chart];
                    for(int i=0;i<8;i++)x[i]=g[ch.xr[i]];
                    for(int h=0;h<6;h++){double[] row=lp.d[h];Array.Clear(row,0,6);row[h]=-1;}
                    int idx=0;
                    for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++){
                        double[] row=lp.d[6+idx];int sign=ch.s[idx++];
                        if(sign==0){Array.Clear(row,0,6);row[0]=-1;continue;}
                        for(int h=0;h<6;h++)row[h]=-sign*((ch.yr[i]>h?x[k]-x[j]:0)+(ch.yr[j]>h?x[i]-x[k]:0)+(ch.yr[k]>h?x[j]-x[i]:0));
                    }
                    trials++;
                    if(lp.Solve(ans)){if(Witness(ch))return true;invalid++;}
                }
            }
            return false;
        }
        bool Witness(Chart ch){
            double scale=8*(1+g[6]);
            long[] sums=new long[7];
            for(int i=0;i<6;i++){
                if(double.IsNaN(ans[i])||Math.Abs(ans[i])*scale>1e14)return false;
                sums[i+1]=sums[i]+(long)Math.Round(ans[i]*scale);
            }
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
}
