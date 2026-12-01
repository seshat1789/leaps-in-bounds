using System;
using System.IO;
using System.Collections.Generic;
using System.Diagnostics;
partial class OrbitCounts {
    int wanted,oldN;
    readonly int[] oldFlags=new int[10],triangleMasks=new int[36];
    readonly ulong[,] rowMask=new ulong[9,32];
    readonly byte[,] rowCount=new byte[9,32];
    readonly Dictionary<ulong,int> lookup=new Dictionary<ulong,int>(),local=new Dictionary<ulong,int>();
    readonly int[] raw=new int[15],fixedSum=new int[15];
    readonly int[] flags=new int[10];
    int Classify(ulong mask){
        int result;if(local.TryGetValue(mask,out result))return result;
        Array.Copy(oldFlags,flags,10);int bit=1<<oldN;
        for(int p=0;mask!=0;p++,mask>>=1){
            if((mask&1)==0)continue;
            int edge=triangleMasks[p];
            for(int j=0;j<10;j++)if((edge&(1<<j))!=0)flags[j]|=bit;
            bit<<=1;
        }
        if(bit!=16)throw new InvalidDataException("wrong incidence size");
        ulong pattern=0;
        for(int j=0;j<10;j++)pattern+=1UL<<(4*flags[j]);
        result=lookup[pattern];return local[mask]=result;
    }
    void VisitFour(int depth,int remaining,int twice,ulong zeros){
        int p=-1,best=33;
        for(int j=0;j<9;j++)if((remaining&(1<<j))!=0){
            int size=Pop(domains[depth,j]);if(size<best){best=size;p=j;}
        }
        int left=remaining^(1<<p);uint choices=domains[depth,p];
        if(left==0 && images.Length==1){
            // Every pair meeting the final pivot has already been decided by its other end.
            if(best==0)return;
            int first=0;for(uint v=choices;(v&1)==0;v>>=1)first++;
            if(twice+rowCount[p,first]==wanted*2){
                int shape=Classify(zeros);raw[shape]+=best;fixedSum[shape]+=best;
            }
            return;
        }
        for(int k=0;choices!=0;k++,choices>>=1){
            if((choices&1)==0)continue;
            int taken=twice+rowCount[p,k];if(taken>2*wanted)continue;
            int row=rows[p][k];selected[p]=row;ulong nextZeros=zeros|rowMask[p,k];
            if(left==0){
                if(taken!=2*wanted)continue;
                int tag=Classify(nextZeros);raw[tag]++;
                for(int h=0;h<images.Length;h++)if(Fixed(h))fixedSum[tag]++;
                continue;
            }
            bool ok=true;
            for(int q=0;q<9;q++)if((left&(1<<q))!=0){
                uint narrowed=domains[depth,q]&choicesBySign[q,p,2-((row>>(2*q))&3)];
                if(narrowed==0){ok=false;break;} domains[depth+1,q]=narrowed;
            }
            if(ok)VisitFour(depth+1,left,taken,nextZeros);
        }
    }
    public bool Compute(string word,string action){
        int count=0;foreach(char x in word)if(x=='0')count++;
        if(count>4)return false;
        Array.Clear(raw,0,15);Array.Clear(fixedSum,0,15);Array.Clear(oldFlags,0,10);local.Clear();oldN=0;wanted=4-count;
        int idx=0;for(int z=2;z<9;z++)for(int y=1;y<z;y++)for(int x=0;x<y;x++){
            if(word[idx++]!='0')continue;int bit=1<<oldN++;oldFlags[x]|=bit;oldFlags[y]|=bit;oldFlags[z]|=bit;
        }
        Parent(word);LoadActions(action);Pencils();
        for(int p=0;p<9;p++)for(int k=0;k<rows[p].Count;k++){
            ulong mask=0;int z=0,row=rows[p][k];
            for(int q=0;q<9;q++)if(p!=q && ((row>>(2*q))&3)==1){
                int a=Math.Min(p,q),b=Math.Max(p,q);mask|=1UL<<(b*(b-1)/2+a);z++;
            }
            rowMask[p,k]=mask;rowCount[p,k]=(byte)z;
            if(z>wanted)domains[0,p]&=~(1u<<k);
        }
        VisitFour(0,511,0,0);
        for(int j=0;j<15;j++){
            if(raw[j]%2!=0||fixedSum[j]%(2*images.Length)!=0)throw new InvalidDataException("Burnside");
            raw[j]/=2;fixedSum[j]/=2*images.Length;
        }
        return true;
    }
    public static void Main(string[] args){
        var engine=new OrbitCounts(9);
        foreach(var line in File.ReadLines(args[0])){var f=line.Split(' ');engine.lookup.Add(Convert.ToUInt64(f[0],16),int.Parse(f[1]));}
        for(int b=1;b<9;b++)for(int a=0;a<b;a++)engine.triangleMasks[b*(b-1)/2+a]=(1<<a)|(1<<b)|512;
        string source=Path.Combine(args[1],args[2]+"-");var actions=new Dictionary<int,string>();
        foreach(var line in File.ReadLines(source+"actions.txt")){var f=line.Split(' ');actions.Add(int.Parse(f[0]),f[2]);}
        int start=args.Length>4?int.Parse(args[4]):0,limit=args.Length>5?int.Parse(args[5]):Int32.MaxValue;
        int i=-1,kept=0;var timer=Stopwatch.StartNew();
        using(var target=new StreamWriter(args[3],false)){
            foreach(var word in File.ReadLines(source+"parents.txt")){
                i++;if(i<start)continue;if(i>=limit)break;string action;
                if(!actions.TryGetValue(i,out action))action="ABCDEFGHI";
                if(!engine.Compute(word,action))continue;
                target.WriteLine(i+" "+engine.images.Length+" "+String.Join(" ",engine.raw)+" "+String.Join(" ",engine.fixedSum));
                if(++kept%4096==0)target.Flush();
            }
        }
        Console.WriteLine(args[2]+" parents "+kept+" seconds "+timer.Elapsed.TotalSeconds);
    }
}
