// Count simple labeled one-element extensions, up to reversing the new point.
// Rank-three chirotopes are in colex order and have at most nine old labels.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;

class ExtensionCounts
{
    const int Max = 9;
    readonly int n;
    readonly int[,,] chi = new int[Max,Max,Max];
    readonly List<int>[] rows = new List<int>[Max];
    readonly uint[,,] choicesBySign = new uint[Max,Max,3];
    readonly uint[,] domains = new uint[Max+1,Max];
    readonly byte[] pop8 = new byte[256];
    int total;

    ExtensionCounts(int size)
    {
        n = size;
        for (int i=0;i<Max;i++) rows[i]=new List<int>(32);
        for (int i=1;i<256;i++) pop8[i]=(byte)(pop8[i/2]+i%2);
    }

    int Pop(uint x)
    {
        return pop8[x&255] + pop8[(x>>8)&255] + pop8[(x>>16)&255] + pop8[x>>24];
    }

    void Parent(string input)
    {
        int at=0;
        for(int c=2;c<n;c++) for(int b=1;b<c;b++) for(int a=0;a<b;a++) {
            int s = "+0-".IndexOf(input[at++]);
            if (s<0) throw new InvalidDataException("Invalid sign");
            s=1-s;
            chi[a,b,c]=chi[b,c,a]=chi[c,a,b]=s;
            chi[a,c,b]=chi[c,b,a]=chi[b,a,c]=-s;
        }
        if (at!=input.Length) throw new InvalidDataException("Wrong chirotope length");
    }

    void Pencils()
    {
        Array.Clear(choicesBySign,0,choicesBySign.Length);
        for (int p=0;p<n;p++) {
            var states = rows[p];
            states.Clear();
            for(int a=0;a<n;a++) {
                if(a==p) continue;
                int b=0;
                while(b<n && chi[p,a,b]==0) b++;
                if(b==n) throw new InvalidDataException("Rank-two parent");
                for(int direction=-1;direction<=1;direction+=2) for(int side=-1;side<=1;side++) {
                    int row=0;
                    for(int j=0;j<n;j++) {
                        int s=chi[p,j,a];
                        s=s==0 ? side*chi[p,j,b] : direction*s;
                        row |= (s+1) << (2*j);
                    }
                    if(!states.Contains(row)) states.Add(row);
                }
            }
            if(states.Count>32) throw new InvalidDataException("Pencil has too many states");
            for(int k=0;k<states.Count;k++) {
                int row=states[k];
                for(int j=0;j<n;j++)choicesBySign[p,j,(row>>(2*j))&3] |= 1u<<k;
            }
            domains[0,p]=states.Count==32 ? uint.MaxValue : (1u<<states.Count)-1;
        }
    }

    const int Scale=2520;
    int[,] charge=new int[Max,32];
    int target, weightTarget;
    void Visit(int depth, int remaining, int accumulated) {
        if(accumulated>target)return;
        int pivot=-1,best=33;
        for(int p=0;p<n;p++)if((remaining&(1<<p))!=0){
            int count=Pop(domains[depth,p]);if(count<best){best=count;pivot=p;}
        }
        uint candidates=domains[depth,pivot];int left=remaining^(1<<pivot);
        if(left==0){
            for(int k=0;candidates!=0;k++,candidates>>=1)
                if((candidates&1)!=0 && accumulated+charge[pivot,k]==target)total++;
            return;
        }
        for(int k=0;candidates!=0;k++,candidates>>=1){
            if((candidates&1)==0)continue;
            int row=rows[pivot][k];bool feasible=true;
            for(int q=0;q<n;q++)if((left&(1<<q))!=0){
                int s=(row>>(2*q))&3;uint narrowed=domains[depth,q]&choicesBySign[q,pivot,2-s];
                if(narrowed==0){feasible=false;break;}domains[depth+1,q]=narrowed;
            }
            if(feasible)Visit(depth+1,left,accumulated+charge[pivot,k]);
        }
    }
    void CountChambers(string word){
        total=0;
        int zeros=0;foreach(char c in word)if(c=='0')zeros++;
        if(zeros<weightTarget-4)return;
        Parent(word);var flats=new HashSet<int>();int weight=0;
        for(int p=0;p<n;p++)for(int q=p+1;q<n;q++){
            int line=0;for(int j=0;j<n;j++)if(chi[p,q,j]==0)line|=1<<j;
            if(flats.Add(line))weight+=Pop((uint)line)-2;
        }
        if(weight<weightTarget-4||weight>weightTarget)return;
        target=Scale*(weightTarget-weight);Pencils();
        for(int p=0;p<n;p++)for(int k=0;k<rows[p].Count;k++){
            int zero=0,first=0;
            for(int q=0;q<n;q++)if(q!=p){
                int s=((rows[p][k]>>(2*q))&3)-1;
                if(s==0)zero++;else if(first==0)first=s;
            }
            if(first==0)throw new InvalidDataException("Loop or coincidence");
            if(p==0&&first<0)domains[0,p]&=~(1u<<k);
            charge[p,k]=zero==0?0:Scale/(1+zero);
        }
        Visit(0,(1<<n)-1,0);

    }
    public static void Main(string[] args){
        int n=int.Parse(args[0]),start=int.Parse(args[3]),stop=int.Parse(args[4]);var e=new ExtensionCounts(n);e.weightTarget=int.Parse(args[5]);
        int id=0;var timer=Stopwatch.StartNew();
        using(var outp=new StreamWriter(args[2],false)){
            foreach(var word in File.ReadLines(args[1])){
                if(id>=stop)break;
                if(id>=start){e.CountChambers(word);if(e.total>0)outp.WriteLine("{0} {1}",id,e.total);}
                if((++id)%1024==0)outp.Flush();
            }
        }
        Console.WriteLine("{0}..{1}: {2:F2}s",start,id,timer.Elapsed.TotalSeconds);
    }
}

