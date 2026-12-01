using System;
using System.Collections.Generic;
using System.IO;

partial class OrbitCounts
{
    const ulong PairMask=(1UL<<36)-1;
    int catalogId;
    int rawShared;
    int numberOfTriples;
    BinaryWriter stream;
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
        rawShared++;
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
        unmarked++;marked+=markings;
        stream.Write(catalogId);stream.Write(z);stream.Write(p);
        stream.Write((byte)markings);stream.Write((byte)group);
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

    void FromOneTriple(string word,string code)
    {
        Parent(word);LoadActions(code);Pencils();
        int firstLine=0,secondLine=0;
        for(int c=2;c<9;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++)
            if(chi[a,b,c]==0){
                int flat=(1<<a)|(1<<b)|(1<<c);
                if(firstLine==0)firstLine=flat;else if(secondLine==0)secondLine=flat;else throw new InvalidDataException();
            }
        if(secondLine==0 || (firstLine&secondLine)!=0)throw new InvalidDataException("Expected two disjoint triples");
        for(int p=0;p<9;p++)for(int k=0;k<rows[p].Count;k++){
            int z=0,first=0;bool exterior=true;
            for(int i=0;i<9;i++)if(i!=p){
                int s=((rows[p][k]>>(2*i))&3)-1;
                if(s==0){
                    z++;
                    if(!(((firstLine&(1<<p))!=0 && (secondLine&(1<<i))!=0) || ((firstLine&(1<<i))!=0 && (secondLine&(1<<p))!=0)))exterior=false;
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

    public static void Main(string[] args)
    {
        string prefix=Path.Combine(args[0],args[1]+"-");
        var actions=new Dictionary<int,string>();
        foreach(string row in File.ReadLines(prefix+"actions.txt")){
            var f=row.Split(' ');actions.Add(int.Parse(f[0]),f[2]);
        }
        var counter=new OrbitCounts(9);
        counter.numberOfTriples=1;
        
        int index=0,uniformParents=0,raw=0;
        using(var target=new BinaryWriter(File.Create(args[2])))
        using(var summary=new StreamWriter(args[3],false)){
            counter.stream=target;
            foreach(string word in File.ReadLines(prefix+"parents.txt")){
                int zero=word.IndexOf('0');
                int zz=zero<0?-1:word.IndexOf('0',zero+1);
                if(zz>=0 && word.IndexOf('0',zz+1)<0){
                    int t=0,f=0,h=0;
                    for(int c=2;c<9;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++,t++){
                        if(t==zero)f=(1<<a)|(1<<b)|(1<<c);
                        if(t==zz)h=(1<<a)|(1<<b)|(1<<c);
                    }
                    if((f&h)!=0){index++;continue;}
                    counter.catalogId=index;counter.rawShared=0;
                    var u0=counter.unmarked;var m0=counter.marked;
                    counter.FromOneTriple(word,actions.ContainsKey(index)?actions[index]:"ABCDEFGHI");
                    summary.WriteLine("{0} {1} {2} {3}",index,counter.rawShared,counter.unmarked-u0,counter.marked-m0);
                    raw+=counter.rawShared;uniformParents++;
                }
                index++;
                if(args.Length>4 && uniformParents>=int.Parse(args[4]))break;
            }
        }
        Console.WriteLine("Disjoint-two parents {0}, suffixes {1}, projective {2}, marked {3}",uniformParents,raw,counter.unmarked,counter.marked);
    }
}
