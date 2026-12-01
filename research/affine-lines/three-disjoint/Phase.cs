using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Globalization;
using System.Numerics;

partial class Realize {
    const int M=61,N=5,RHS=6,ART=5;
    // Phase I of the inequality simplex. Variables are the five independent positive
    // adjacent y gaps.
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
}