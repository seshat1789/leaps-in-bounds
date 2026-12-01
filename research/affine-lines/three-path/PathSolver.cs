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
        Chart[] charts=new Chart[8];
        int[] g=new int[7],x=new int[8],old=new int[6];
        double[] ans=new double[6];Phase lp=new Phase();
        public long[,] pts=new long[10,3];
        uint rng;public long trials=0,invalid=0;
        public Engine(){for(int i=0;i<charts.Length;i++)charts[i]=new Chart();}
        uint Next(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
        int Gap(){double a=(Next()+1.0)/4294967297.0,b=(Next()+1.0)/4294967297.0;return Math.Max(1,(int)Math.Round(3*Math.Exp(1.3*Math.Sqrt(-2*Math.Log(a))*Math.Cos(2*Math.PI*b))));}
        public bool Find(string word,int rounds,uint seed){
            rng=seed==0?1:seed;
            int t=0,z=0;
            int[] flats=new int[3],degrees=new int[10];
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                int s=word[t]=='+'?1:word[t]=='-'?-1:0;
                if(s==0){flats[z++]=(1<<i)|(1<<j)|(1<<k);degrees[i]++;degrees[j]++;degrees[k]++;}
                raw[i,j,k]=raw[j,k,i]=raw[k,i,j]=s;raw[j,i,k]=raw[i,k,j]=raw[k,j,i]=-s;
            }
            if(z!=3)throw new InvalidDataException("Expected three zero triples");
            int count=0;
            for(int p=0;p<10;p++)if(degrees[p]==2)for(int q=0;q<10;q++)if(degrees[q]==1){
                int mask=(1<<p)|(1<<q);
                if(Array.Exists(flats,line=>(line&mask)==0 || (line&mask)==mask))continue;
                charts[count++].Set(raw,p,q);charts[count++].Set(raw,q,p);
            }
            if(count!=8)throw new InvalidDataException("Expected eight mixed-axis charts");
            for(int r=0;r<rounds;r++){
                for(int j=1;j<7;j++)g[j]=g[j-1]+(r==0?1:Gap());
                foreach(Chart ch in charts){
                    for(int i=0;i<8;i++)x[i]=g[ch.xr[i]];
                    for(int h=0;h<6;h++){double[] row=lp.d[h];Array.Clear(row,0,6);row[h]=-1;}
                    int idx=0;
                    for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++){
                        double[] row=lp.d[6+idx];int sign=ch.s[idx++];
                        for(int h=0;h<6;h++)row[h]=-sign*((ch.yr[i]>h?x[k]-x[j]:0)+(ch.yr[j]>h?x[i]-x[k]:0)+(ch.yr[k]>h?x[j]-x[i]:0));
                    }
                    trials++;
                    if(lp.Solve(ans)&&Witness(ch))return true;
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
            Array.Clear(pts,0,30);pts[ch.p,0]=pts[ch.q,1]=1;
            for(int i=0;i<8;i++){int j=ch.pts[i],f=ch.flip[i];pts[j,0]=f*x[i];pts[j,1]=f*sums[ch.yr[i]];pts[j,2]=f;}
            for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
                long a=pts[i,0],b=pts[i,1],c=pts[i,2],d=pts[j,0],e=pts[j,1],f=pts[j,2],u=pts[k,0],v=pts[k,1],w=pts[k,2];
                int s;
                try{checked{s=Math.Sign(a*(e*w-f*v)-b*(d*w-f*u)+c*(d*v-e*u));}}
                catch(OverflowException){s=((BigInteger)a*((BigInteger)e*w-(BigInteger)f*v)-(BigInteger)b*((BigInteger)d*w-(BigInteger)f*u)+(BigInteger)c*((BigInteger)d*v-(BigInteger)e*u)).Sign;}
                if(s!=raw[i,j,k])return false;
            }
            return true;
        }
    }
}
