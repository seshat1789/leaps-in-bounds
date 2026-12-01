// Enumerate signed cells of pair-line arrangements in the real projective plane.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Numerics;

struct Vector
{
    public long X,Y,Z;
    BigInteger bx,by,bz;
    bool wide;
    long ax,ay,az,max;
    bool rounded;

    static int Bits(BigInteger value)
    {
        byte[] bytes=BigInteger.Abs(value).ToByteArray();
        int i=bytes.Length-1,high=bytes[i],bits=8*i;
        while(high>0) {high>>=1;bits++;}
        return bits;
    }

    static int Bits(long value)
    {
        ulong v=(ulong)Math.Abs(value);
        int bits=0;
        if(v>0xffffffffUL) {v>>=32;bits=32;}
        if(v>0xffffUL) {v>>=16;bits+=16;}
        if(v>255) {v>>=8;bits+=8;}
        while(v!=0) {v>>=1;bits++;}
        return bits;
    }

    public static Vector Make(BigInteger x, BigInteger y, BigInteger z)
    {
        int bits=Math.Max(Bits(x),Math.Max(Bits(y),Bits(z)));
        if(bits<=62) return Small((long)x,(long)y,(long)z);
        int shift=bits-29;
        var v=new Vector {wide=true,bx=x,by=y,bz=z,rounded=true,
            ax=(long)(x>>shift),ay=(long)(y>>shift),az=(long)(z>>shift)};
        v.max=Math.Max(Math.Abs(v.ax),Math.Max(Math.Abs(v.ay),Math.Abs(v.az)));
        return v;
    }

    static Vector Small(long x,long y,long z)
    {
        long maximum=Math.Max(Math.Abs(x),Math.Max(Math.Abs(y),Math.Abs(z)));
        int shift=Math.Max(0,Bits(maximum)-29);
        var v=new Vector {X=x,Y=y,Z=z,ax=x>>shift,ay=y>>shift,az=z>>shift,rounded=shift>0};
        v.max=Math.Max(Math.Abs(v.ax),Math.Max(Math.Abs(v.ay),Math.Abs(v.az)));
        return v;
    }

    static BigInteger ExactX(Vector a) { return a.wide ? a.bx : new BigInteger(a.X); }
    static BigInteger ExactY(Vector a) { return a.wide ? a.by : new BigInteger(a.Y); }
    static BigInteger ExactZ(Vector a) { return a.wide ? a.bz : new BigInteger(a.Z); }
    public static Vector Cross(Vector a,Vector b)
    {
        if(!a.rounded && !b.rounded)
            return Small(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X);
        BigInteger x=ExactX(a),y=ExactY(a),z=ExactZ(a);
        BigInteger u=ExactX(b),v=ExactY(b),w=ExactZ(b);
        return Make(y*w-z*v,z*u-x*w,x*v-y*u);
    }

    public static int DotSign(Vector a,Vector b)
    {
        // After independent power-of-two scaling, exact coordinates differ
        // from the integer approximations by less than one per rounded term.
        // With at most 29 magnitude bits all three products fit in Int64.
        long dot=a.ax*b.ax + a.ay*b.ay + a.az*b.az;
        if(!a.rounded && !b.rounded) return Math.Sign(dot);
        long error=3*((a.rounded ? b.max : 0)+(b.rounded ? a.max : 0)+1);
        if(dot>error) return 1;
        if(dot < -error) return -1;
        return (ExactX(a)*ExactX(b)+ExactY(a)*ExactY(b)+ExactZ(a)*ExactZ(b)).Sign;
    }
}

struct Cell : IEquatable<Cell>
{
    public ulong Positive,Zero;
    public bool Equals(Cell other) {return Positive==other.Positive && Zero==other.Zero;}
    public override bool Equals(object obj) {return obj is Cell && Equals((Cell)obj);}
    public override int GetHashCode()
    {
        unchecked {
            ulong key=(Positive*0x9e3779b97f4a7c15UL) ^ (Zero*0xbf58476d1ce4e5b9UL);
            return (int)(key^(key>>32));
        }
    }
}

class CellUnion
{
    const ulong Full=(1UL<<36)-1;
    struct Join {public Vector Normal; public int I,J; public ulong Forward,Reverse;}
    readonly Dictionary<Cell,byte> cells=new Dictionary<Cell,byte>();
    readonly int[,] histogram=new int[3,16];
    readonly Join[] joins=new Join[36];
    readonly int[,] atOld=new int[36,9];
    readonly ulong[] oldPlus=new ulong[9],oldZero=new ulong[9],handled=new ulong[36];
    readonly int[] incident=new int[36];
    readonly int[] linesBySupport=new int[512];
    int number,nonfaces,model;

    void Add(ulong plus,ulong zero,int dimension)
    {
        var cell=new Cell {Positive=Math.Min(plus,Full^plus^zero),Zero=zero};
        byte prior;
        if(cells.TryGetValue(cell,out prior)) {
            if((prior>>4)!=dimension) throw new InvalidDataException("A suffix changed dimension");
            if((prior&model)!=0) return;
            histogram[dimension,prior&15]--;
        } else if(zero!=0) nonfaces++;
        int mask=(prior&15)|model;
        cells[cell]=(byte)((dimension<<4)|mask);
        histogram[dimension,mask]++;
    }

    void Neighbors(ulong plus,ulong zero,int incidenceCount,int old)
    {
        if(old<0) Add(plus,zero,2);
        for(int h=0;h<incidenceCount;h++) {
            int j=incident[h]; var line=joins[j];
            for(int t=h+1;t<incidenceCount;t++) {
                int k=incident[t]; handled[Math.Min(j,k)] |= 1UL<<Math.Max(j,k);
            }
            // Move toward or away from another old point on this same join.
            int anchor=(old==line.I ? line.J : line.I);
            ulong forward=oldPlus[anchor], reverse=Full^forward^oldZero[anchor];
            ulong vanish=line.Forward|line.Reverse;
            ulong edge=plus | (zero&forward);
            Add(edge,vanish,1); Add(edge|line.Forward,0,0); Add(edge|line.Reverse,0,0);
            edge=plus | (zero&reverse);
            Add(edge,vanish,1); Add(edge|line.Forward,0,0); Add(edge|line.Reverse,0,0);
        }
    }

    void Geometry(Vector[] p)
    {
        Array.Clear(linesBySupport,0,512);
        Array.Clear(oldPlus,0,9); Array.Clear(oldZero,0,9); Array.Clear(handled,0,36);
        int pair=0;
        number=0;
        for(int b=1;b<9;b++) for(int a=0;a<b;a++,pair++) {
            Vector normal=Vector.Cross(p[a],p[b]);
            int support=0,refLabel=-1,refSign=0;
            int[] signs=new int[9];
            for(int i=0;i<9;i++) {
                int s=Vector.DotSign(normal,p[i]); signs[i]=s;
                if(s==0) {support|=1<<i;oldZero[i]|=1UL<<pair;}
                else {
                    if(s>0) oldPlus[i]|=1UL<<pair;
                    refLabel=i;refSign=s;
                }
            }
            int j=linesBySupport[support]-1;
            if(j<0) {
                j=number++; linesBySupport[support]=j+1;
                joins[j]=new Join{Normal=normal,I=a,J=b};
                for(int i=0;i<9;i++) atOld[j,i]=signs[i];
            }
            if(refLabel<0) throw new InvalidDataException("Rank-two input");
            if(atOld[j,refLabel]==refSign) joins[j].Forward |= 1UL<<pair;
            else joins[j].Reverse |= 1UL<<pair;
        }
        for(int i=0;i<9;i++) {
            int count=0;
            for(int j=0;j<number;j++) if(atOld[j,i]==0) incident[count++]=j;
            Neighbors(oldPlus[i],oldZero[i],count,i);
        }
        for(int j=0;j<number;j++) for(int k=j+1;k<number;k++) {
            if((handled[j]&(1UL<<k))!=0) continue;
            Vector vertex=Vector.Cross(joins[j].Normal,joins[k].Normal);
            ulong plus=0,zero=0;
            int count=0;
            for(int t=0;t<number;t++) {
                var line=joins[t];
                int s=(t==j || t==k ? 0 : Vector.DotSign(vertex,line.Normal));
                if(s==0) {zero |= line.Forward|line.Reverse;incident[count++]=t;}
                else plus |= (s>0 ? line.Forward : line.Reverse);
            }
            Neighbors(plus,zero,count,-1);
        }
    }

    int[] Count(string[] fields,string[] extras)
    {
        if(fields.Length!=55) throw new InvalidDataException("Wrong coordinate count");
        if(extras!=null && (extras.Length!=55 || fields[0]!=extras[0]))
            throw new InvalidDataException("Mismatched extra realizations");
        cells.Clear();nonfaces=0;Array.Clear(histogram,0,histogram.Length);
        var result=new int[4];
        var points=new Vector[9];
        for(int part=0;part<(extras==null ? 2 : 4);part++) {
            model=1<<part;
            int at=1+27*(part%2);
            var data=(part<2 ? fields : extras);
            for(int i=0;i<9;i++)
                points[i]=Vector.Make(BigInteger.Parse(data[at++]),BigInteger.Parse(data[at++]),BigInteger.Parse(data[at++]));
            Geometry(points);
            if(part<2){result[2*part]=cells.Count;result[2*part+1]=nonfaces;}
        }
        if(extras!=null) {
            var distribution=new int[45];
            for(int d=0;d<3;d++) for(int m=1;m<=15;m++) distribution[15*d+m-1]=histogram[d,m];
            return distribution;
        }
        return result;
    }

    public static void Main(string[] args)
    {
        var counter=new CellUnion();
        var timer=Stopwatch.StartNew();
        int step=(args.Length>=3 ? int.Parse(args[2]) : 1);
        int remainder=(args.Length>=4 ? int.Parse(args[3]) : 0);
        int count=0;
        using(var extra=(args.Length>=5 ? new StreamReader(args[4]) : null))
        using(var dst=new StreamWriter(args[1],false)) {
          foreach(string row in File.ReadLines(args[0])) {
            int index=int.Parse(row.Substring(0,row.IndexOf(' ')));
            string additional=(extra==null ? null : extra.ReadLine());
            if(extra!=null && additional==null) throw new EndOfStreamException();
            if(index%step!=remainder) continue;
            int[] values=counter.Count(row.Split(' '),additional==null ? null : additional.Split(' '));
            dst.WriteLine(index+" "+String.Join(" ",values));
            if(++count%512==0) dst.Flush();
          }
          if(extra!=null && extra.ReadLine()!=null) throw new InvalidDataException("Unexpected trailing extra rows");
        }
        Console.WriteLine("Completed {0} parents in {1:F1} wall and {2:F2} CPU seconds",count,timer.Elapsed.TotalSeconds,Process.GetCurrentProcess().TotalProcessorTime.TotalSeconds);
    }
}
