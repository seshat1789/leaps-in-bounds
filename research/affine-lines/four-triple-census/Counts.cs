using System;
using System.Collections.Generic;
using System.IO;

partial class OrbitCounts
{
    const ulong PairMask=(1UL<<36)-1;


    int numberOfTriples;

    long unmarked,marked;
    int[,] rowZeros=new int[9,32];
    int[,] imageBits;
    bool[,] swaps;
    readonly int[] roots=new int[10];
    int Root(int i){while(i!=roots[i])i=roots[i];return i;}

    void ProcessShared()
    {
        ulong z=0,p=0;int t=0;
        for(int b=1;b<9;b++)for(int a=0;a<b;a++,t++){
            int s=(selected[a]>>(2*b))&3;
            if(s==1)z|=1UL<<t;
            if(s==2)p|=1UL<<t;
        }
        p=Math.Min(p,PairMask^z^p);
        ulong key=seedCode | z;
        FourCanonical.Plan plan;
        if(!cache.TryGetValue(key,out plan)){
            int[] flats=new int[4];int k=0;
            foreach(int old in oldFlats)flats[k++]=old;
            for(int bit=0;bit<36;bit++)if(((z>>bit)&1)!=0)flats[k++]=FourCanonical.pairMasks[bit]|512;
            plan=canon.Layout(flats);
            if(cache.Count>=100000)cache.Clear();cache[key]=plan;
        }
        if(!plan.inOrbit)return;
        plan.shape.raw++;
        int group0=images.Length;
        weights[plan.shape.id][group0]++;
        int group=1,markings=10;
        if(images.Length>1){
            for(int i=0;i<10;i++)roots[i]=i;
            for(int h=0;h<images.Length;h++){
                if(identities[h])continue;
                ulong oz=0,op=0;
                for(int i=0;i<36;i++){
                    ulong bit=1UL<<imageBits[h,i];
                    if(((z>>i)&1)!=0) oz|=bit;
                    else if((((p>>i)&1)!=0)!=swaps[h,i]) op|=bit;
                }
                op=Math.Min(op,PairMask^oz^op);
                if(oz<z || (oz==z && op<p))return;
                if(oz==z && op==p){
                    group++;
                    for(int i=0;i<9;i++){
                        int u=Root(i),v=Root(images[h][i]);
                        if(u!=v){roots[u]=v;markings--;}
                    }
                }
            }
        }
        plan.shape.rooted++;
        if(mode=="raw")return;
        for(int i=0;i<36;i++)input[84+i]=(byte)(((p>>i)&1)^1);
        if(!canon.Canon(plan,input,true,record))return;
        unmarked++;marked+=record[15];plan.shape.count++;plan.shape.marks+=record[15];
        files[plan.shape.id].Write(record);
    }

    void SearchShared(int depth,int remaining,int zeroEntries)
    {
        int pivot=-1,best=33;
        for(int p=0;p<9;p++)if((remaining & 1<<p)!=0){
            int count=Pop(domains[depth,p]);
            if(count<best){best=count;pivot=p;}
        }
        uint candidates=domains[depth,pivot];
        int left=remaining^(1<<pivot);
        for(int k=0;candidates!=0;k++,candidates>>=1){
            if((candidates&1)==0)continue;
            int z=zeroEntries+rowZeros[pivot,k];
            if(z>2*numberOfTriples || z+(8-depth)<2*numberOfTriples)continue;
            int row=rows[pivot][k];selected[pivot]=row;
            if(left==0){if(z==2*numberOfTriples)ProcessShared();continue;}
            bool feasible=true;
            for(int q=0;q<9;q++)if((left & 1<<q)!=0){
                int s=(row>>(2*q))&3;
                uint d=domains[depth,q] & choicesBySign[q,pivot,2-s];
                if(d==0){feasible=false;break;}domains[depth+1,q]=d;
            }
            if(feasible)SearchShared(depth+1,left,z);
        }
    }

    void EnumerateParent(string word,string code)
    {
        Parent(word);LoadActions(code);Pencils();
        oldFlats.Clear();seedCode=0;int t0=0;
        for(int c=2;c<9;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++,t0++){
            input[t0]=(byte)(word[t0]=='-'?1:0);
            if(chi[a,b,c]==0){seedCode=(seedCode<<7)|(ulong)(uint)(t0+1);oldFlats.Add((1<<a)|(1<<b)|(1<<c));}
        }
        seedCode<<=36;
        numberOfTriples=4-oldFlats.Count;
        for(int p=0;p<9;p++)for(int k=0;k<rows[p].Count;k++){
            int z=0,first=0;bool exterior=true;
            for(int i=0;i<9;i++)if(i!=p){
                int s=((rows[p][k]>>(2*i))&3)-1;
                if(s==0){
                    z++;
                    foreach(int flat in oldFlats)if((flat&((1<<i)|(1<<p)))==((1<<i)|(1<<p)))exterior=false;
                }else if(first==0)first=s;
            }
            if(z>1 || !exterior || first==0)domains[0,p]&=~(1u<<k);
            rowZeros[p,k]=z;
            if(p==0 && first<0)domains[0,p]&=~(1u<<k);
        }
        imageBits=new int[images.Length,36];swaps=new bool[images.Length,36];
        for(int h=0;h<images.Length;h++){
            int i=0;
            for(int b=1;b<9;b++)for(int a=0;a<b;a++,i++){
                int u=images[h][a],v=images[h][b];
                int hi=Math.Max(u,v),lo=Math.Min(u,v);
                imageBits[h,i]=hi*(hi-1)/2+lo;
                swaps[h,i]=(u>v) != (flips[h][a]!=flips[h][b]);
            }
        }
        SearchShared(0,511,0);
    }

    FourCanonical canon;
    Dictionary<ulong,FourCanonical.Plan> cache=new Dictionary<ulong,FourCanonical.Plan>();
    Dictionary<string,BinaryWriter> files=new Dictionary<string,BinaryWriter>();
    Dictionary<string,long[]> weights=new Dictionary<string,long[]>();
    string mode;ulong seedCode;List<int> oldFlats=new List<int>();
    byte[] input=new byte[120],record=new byte[17];
    static void Main(string[] args){
        // argv catalogue side output-directory templates mode [sampling-stride] [start,end]
        string prefix=Path.Combine(args[0],args[1]+"-"),folder=args[2];
        Directory.CreateDirectory(folder);
        int stride=args.Length>5?int.Parse(args[5]):1;
        int lo=args.Length>6?int.Parse(args[6]):0,hi=args.Length>7?int.Parse(args[7]):Int32.MaxValue;
        var actions=new Dictionary<int,string>();
        foreach(string row in File.ReadLines(prefix+"actions.txt")){
            var f=row.Split(' ');if(f.Length>=3)actions.Add(int.Parse(f[0]),f[2]);
        }
        var c=new OrbitCounts(9);c.mode=args[4];c.canon=new FourCanonical(args[3]);
        foreach(var s in c.canon.shapes){
            c.files[s.id]=new BinaryWriter(new BufferedStream(File.Create(Path.Combine(folder,s.id+".bin")),65536));
            c.weights[s.id]=new long[256];
        }
        int ix=0,parents=0;
        foreach(string word in File.ReadLines(prefix+"parents.txt")){
            if(ix>=hi)break;
            int id=ix++;if(id<lo||id%stride!=0)continue;
            int n=0;foreach(char ch in word)if(ch=='0' && ++n>2)break;
            if(n>2)continue;
            c.EnumerateParent(word,actions.ContainsKey(id)?actions[id]:"ABCDEFGHI");parents++;
        }
        using(var summaries=new StreamWriter(Path.Combine(folder,"counts.txt"))){
            foreach(var s in c.canon.shapes){
                c.files[s.id].Close();var hist=c.weights[s.id];var pairs=new List<string>();
                for(int j=1;j<hist.Length;j++)if(hist[j]>0)pairs.Add(j+":"+hist[j]);
                summaries.WriteLine("{0} {1} {2} {3} {4} {5}",s.id,s.raw,s.rooted,s.count,s.marks,String.Join(",",pairs));
            }
        }
        Console.WriteLine("Parents {0}; selected projective {1}; markings {2}",parents,c.unmarked,c.marked);
    }
}
