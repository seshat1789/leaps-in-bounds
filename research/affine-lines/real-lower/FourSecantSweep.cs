using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Diagnostics;
using B=System.Numerics.BigInteger;

class SecantSweep {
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
    static void Main(string[] args){
        Basis();int mod=args.Length>3?int.Parse(args[3]):1;
        HashSet<Key> ks=new HashSet<Key>();var membership=new Dictionary<Key,byte>();
        Stopwatch watch=Stopwatch.StartNew();int rows=0;
        using(var extras=new StreamReader(args[1]))
        using(var output=new StreamWriter(args[2]))foreach(string line in File.ReadLines(args[0])){
            int id=int.Parse(line.Substring(0,line.IndexOf(' ')));
            string extra=extras.ReadLine();
            if(extra==null||int.Parse(extra.Substring(0,extra.IndexOf(' ')))!=id)throw new Exception("extra ID mismatch");
            if(id%mod!=0)continue;
            string[] row=line.Split(' '),erow=extra.Split(' ');
            B[][,] tables=new B[][,]{Table(row,1),Table(row,28),Table(erow,1),Table(erow,28)};
            B[,] first=tables[0];
            var lines=new List<Line>();var lookup=new Dictionary<int,int>();var exclude=new HashSet<ulong>();
            ulong[] old=new ulong[9];
            for(int l=0;l<36;l++){
                int flat=0,sign=0;for(int j=0;j<9;j++){int s=first[l,j].Sign;
                    for(int t=1;t<4;t++)if(s!=tables[t][l,j].Sign)throw new Exception("Sign mismatch");
                    if(s==0){flat|=1<<j;old[j]|=1UL<<l;}else if(sign==0)sign=s;
                }
                int which;Line g;
                if(!lookup.TryGetValue(flat,out which)){which=lines.Count;g=new Line{A=l,U=A[l],V=Bidx[l]};lookup.Add(flat,which);lines.Add(g);}
                else g=lines[which];
                int firstSign=0;for(int j=0;j<9&&firstSign==0;j++)firstSign=first[g.A,j].Sign;
                if(firstSign==sign)g.Pos|=1UL<<l;else g.Neg|=1UL<<l;
            }
            foreach(ulong v in old)exclude.Add(v);
            var edgeZeros=new HashSet<ulong>();foreach(Line g in lines)edgeZeros.Add(g.Pos|g.Neg);
            membership.Clear();
            for(int t=0;t<4;t++){
                ks.Clear();Fill(tables[t],lines,exclude,ks);
                foreach(Key k in ks){byte m;membership.TryGetValue(k,out m);membership[k]=(byte)(m|(1<<t));}
            }
            int[] hist=new int[45];
            foreach(var pair in membership){
                ulong z=pair.Key.Z;int dimension=z==0?0:edgeZeros.Contains(z)?1:2;
                hist[15*dimension+pair.Value-1]++;
            }
            output.WriteLine("{0} {1}",id,String.Join(" ",hist));rows++;
            if(rows%1024==0)output.Flush();
        }Console.WriteLine("Processed {0} parents in {1:F2}s",rows,watch.Elapsed.TotalSeconds);
    }
}
