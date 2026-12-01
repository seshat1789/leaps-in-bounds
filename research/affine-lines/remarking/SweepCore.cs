using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Diagnostics;
using B=System.Numerics.BigInteger;

partial class SecantSweep {
    const ulong Full=(1UL<<36)-1;
    struct Key:IEquatable<Key> {
        public ulong P,Z;
        public Key(ulong p,ulong z){Z=z;P=Math.Min(p,Full^p^z);}
        public bool Equals(Key b){return P==b.P&&Z==b.Z;}
        public override bool Equals(object b){return b is Key && Equals((Key)b);}
        public override int GetHashCode(){unchecked{return (int)(P^(P>>32))*486187739^(int)(Z^(Z>>32));}}
    }
    class Line {public int A,U,V;public ulong Pos,Neg;}
    struct Cut:IComparable<Cut> {
        public B Num,Den;public ulong Hit;
        public int CompareTo(Cut other){return (Num*other.Den).CompareTo(other.Num*Den);}
    }
    static int[] A=new int[36],Bidx=new int[36];
    static void Basis(){
        int k=0;for(int j=1;j<9;j++)for(int i=0;i<j;i++){A[k]=i;Bidx[k++]=j;}
    }
    static B[,] Table(string[] row,int off) {
        B[,] p=new B[9,3], table=new B[36,9];
        for(int i=0;i<9;i++)for(int k=0;k<3;k++)p[i,k]=B.Parse(row[off++]);
        for(int l=0;l<36;l++){int a=A[l],b=Bidx[l];
            B x=p[a,1]*p[b,2]-p[a,2]*p[b,1],y=p[a,2]*p[b,0]-p[a,0]*p[b,2],z=p[a,0]*p[b,1]-p[a,1]*p[b,0];
            for(int i=0;i<9;i++)table[l,i]=x*p[i,0]+y*p[i,1]+z*p[i,2];
        }
        return table;
    }
    static void Fill(B[,] table,List<Line> lines,HashSet<ulong> excluded,HashSet<Key> keys) {
        Cut[] cuts=new Cut[36];
        foreach(Line sweep in lines){
            ulong pos=0, pinned=sweep.Pos|sweep.Neg;int n=0;
            foreach(Line line in lines){
                B a=table[line.A,sweep.U],b=table[line.A,sweep.V];
                int sign=b.IsZero?a.Sign:-b.Sign;
                if(sign!=0)pos|=sign>0?line.Pos:line.Neg;
                if(b.IsZero)continue;
                cuts[n++]=new Cut{Num=b.Sign>0?-a:a,Den=B.Abs(b),Hit=line.Pos|line.Neg};
            }
            Array.Sort(cuts,0,n);
            for(int i=0;;) {
                keys.Add(new Key(pos,pinned));
                keys.Add(new Key(pos|sweep.Pos,0));keys.Add(new Key(pos|sweep.Neg,0));
                if(i==n)break;
                int start=i;ulong hit=cuts[i++].Hit;
                while(i<n && cuts[start].CompareTo(cuts[i])==0)hit|=cuts[i++].Hit;
                if(!excluded.Contains(hit|pinned))keys.Add(new Key(pos&~hit,hit|pinned));
                pos^=hit;
            }
        }
    }
}