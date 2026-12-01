using System;
using System.IO;
using System.Diagnostics;
using System.Collections.Generic;
using B=System.Numerics.BigInteger;
partial class SecantSweep {
    struct Bucket:IEquatable<Bucket> {
        public ulong H;public byte C;
        public bool Equals(Bucket v){return H==v.H && C==v.C;}
        public override bool Equals(object v){return v is Bucket && Equals((Bucket)v);}
        public override int GetHashCode(){return H.GetHashCode() ^ ((int)C*12345771);}
    }
    class Accum { public long W,Marked; }
    static int[] deg=new int[10], tmp=new int[10];
    static int[] low=new int[65536];
    static Bucket Shape(ulong z) {
        Array.Copy(deg,tmp,10);
        ulong bits=z;
        while(bits!=0) {
            int k;
            if((bits&65535)!=0)k=low[(int)(bits&65535)];
            else if((bits&0xffff0000UL)!=0)k=16+low[(int)((bits>>16)&65535)];
            else k=32+low[(int)(bits>>32)];
            tmp[A[k]]++;tmp[Bidx[k]]++;tmp[9]++;
            bits&=bits-1;
        }
        byte color=(byte)tmp[9];
        Array.Sort(tmp);
        ulong key=0;foreach(int d in tmp)key=(key<<6)|(uint)d;
        return new Bucket{H=key,C=color};
    }
    static Dictionary<ulong,long> masks=new Dictionary<ulong,long>();
    static void Flush(string path,Dictionary<Bucket,Accum> accum,int rows,long raw) {
        using(var file=new StreamWriter(path+".partial",false)) {
            file.WriteLine("# "+rows+" "+raw);
            foreach(var pair in accum)file.WriteLine("{0:X} {1} {2} {3}",pair.Key.H,pair.Key.C,pair.Value.W,pair.Value.Marked);
        }
        using(var b=new BinaryWriter(File.Create(path+".masks.partial"))) {
            foreach(var pair in masks){b.Write(pair.Key);b.Write(pair.Value);}
        }
        if(File.Exists(path+".masks")) File.Replace(path+".masks.partial",path+".masks",null);
        else File.Move(path+".masks.partial",path+".masks");
        File.Move(path+".partial",path);
    }
    static void Main(string[] args){
        Basis();for(int i=1;i<low.Length;i++)low[i]=(i%2==1?0:1+low[i/2]);
        var groups=File.ReadAllBytes(args[2]);
        byte[] templates=File.ReadAllBytes(args[7]);
        int start=int.Parse(args[4]),end=int.Parse(args[5]),step=int.Parse(args[6]);
        if(groups.Length!=921558)throw new Exception("wrong order file");
        Directory.CreateDirectory(args[3]);
        HashSet<Key> keys=new HashSet<Key>();var zeros=new Dictionary<ulong,int>();var buck=new Dictionary<Bucket,int>();
        var timer=Stopwatch.StartNew();
        int nrows=0,chunk=-1,rows=0;long raw=0;string path="";
        var acc=new Dictionary<Bucket,Accum>();
        bool skip=false;
        using(var extras=new StreamReader(args[1]))
        foreach(string line in File.ReadLines(args[0])){
            int id=int.Parse(line.Substring(0,line.IndexOf(' ')));
            string extra=extras.ReadLine();
            if(extra==null||int.Parse(extra.Substring(0,extra.IndexOf(' ')))!=id)throw new Exception("extra ID mismatch");
            if(id<start || id%step!=0)continue;
            if(id>=end)break;
            if(id/2048!=chunk){
                if(chunk>=0&&!skip)Flush(path,acc,rows,raw);
                chunk=id/2048;
                path=Path.Combine(args[3],String.Format("{0}-{1}-{2}-{3}.txt",start,end,step,chunk));
                skip=File.Exists(path);if(skip&&!File.Exists(path+".masks"))throw new Exception("degree checkpoint has no masks");acc.Clear();masks.Clear();rows=0;raw=0;
            }
            if(skip || id==460778)continue;
            string[] row=line.Split(' '),erow=extra.Split(' ');
            B[][,] tables=new B[][,]{Table(row,1),Table(row,28),Table(erow,1),Table(erow,28)};
            B[,] first=tables[0];
            var lines=new List<Line>();var lookup=new Dictionary<int,int>();var exclude=new HashSet<ulong>();
            ulong[] old=new ulong[9];
            Array.Clear(deg,0,10);
            for(int l=0;l<36;l++){
                int flat=0,sign=0;for(int j=0;j<9;j++){int s=first[l,j].Sign;
                    for(int t=1;t<4;t++)if(s!=tables[t][l,j].Sign)throw new Exception("sign mismatch");
                    if(s==0){flat|=1<<j;old[j]|=1UL<<l;if(j>Bidx[l]){deg[A[l]]++;deg[Bidx[l]]++;deg[j]++;}}else if(sign==0)sign=s;
                }
                int which;Line g;
                if(!lookup.TryGetValue(flat,out which)){which=lines.Count;g=new Line{A=l,U=A[l],V=Bidx[l]};lookup.Add(flat,which);lines.Add(g);}
                else g=lines[which];
                int firstSign=0;for(int j=0;j<9&&firstSign==0;j++)firstSign=first[g.A,j].Sign;
                if(firstSign==sign)g.Pos|=1UL<<l;else g.Neg|=1UL<<l;
            }
            foreach(ulong v in old)exclude.Add(v);
            keys.Clear();for(int t=0;t<4;t++)Fill(tables[t],lines,exclude,keys);
            zeros.Clear();foreach(Key k in keys){int oldCount;zeros.TryGetValue(k.Z,out oldCount);zeros[k.Z]=oldCount+1;}
            buck.Clear();
            foreach(var pair in zeros){
                var b=Shape(pair.Key);int oldCount;buck.TryGetValue(b,out oldCount);buck[b]=oldCount+pair.Value;
            }
            int gsize=groups[2*id]+256*groups[2*id+1];
            ulong template=(ulong)(templates[2*id]+256*templates[2*id+1]);
            foreach(var pair in zeros){
                ulong key=(template<<36)|pair.Key;long current;masks.TryGetValue(key,out current);
                masks[key]=current+(long)(144/gsize)*pair.Value;
            }
            if(144%gsize!=0)throw new Exception("group weight");
            foreach(var pair in buck){
                Accum a;if(!acc.TryGetValue(pair.Key,out a))acc.Add(pair.Key,a=new Accum());
                a.W+=(long)pair.Value*(144/gsize);
                a.Marked+=(pair.Value+gsize-1)/gsize;
            }
            nrows++;rows++;raw+=keys.Count;
        }
        if(chunk>=0&&!skip)Flush(path,acc,rows,raw);
        Console.WriteLine("{0} parents {1} wall {2} CPU seconds",nrows,timer.Elapsed.TotalSeconds,Process.GetCurrentProcess().TotalProcessorTime.TotalSeconds);
    }
}
