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
    readonly int[] uniformRows = new int[Max];
    readonly byte[] pop8 = new byte[256];
    int total, uniform;
    bool uniformParent;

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
        uniformParent = true;
        for(int c=2;c<n;c++) for(int b=1;b<c;b++) for(int a=0;a<b;a++) {
            int s = "+0-".IndexOf(input[at++]);
            if (s<0) throw new InvalidDataException("Invalid sign");
            s=1-s;
            if (s==0) uniformParent = false;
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
            int nonzero=0;
            for(int k=0;k<states.Count;k++) {
                int row=states[k];
                bool open=true;
                for(int j=0;j<n;j++) {
                    int s=(row>>(2*j))&3;
                    choicesBySign[p,j,s] |= 1u<<k;
                    if(j!=p && s==1) open=false;
                }
                if(open) nonzero |= 1<<k;
            }
            domains[0,p]=states.Count==32 ? uint.MaxValue : (1u<<states.Count)-1;
            uniformRows[p]=nonzero;
        }
    }

    void Visit(int depth, int remaining, bool open)
    {
        int pivot=-1, best=33;
        for(int p=0;p<n;p++) if((remaining & (1<<p))!=0) {
            int count=Pop(domains[depth,p]);
            if(count<best) {pivot=p;best=count;}
        }
        uint candidates=domains[depth,pivot];
        int left=remaining ^ (1<<pivot);
        if(left==0) {
            total+=best;
            if(open) uniform+=Pop(candidates & (uint)uniformRows[pivot]);
            return;
        }
        for(int k=0;candidates!=0;k++,candidates>>=1) {
            if((candidates&1)==0) continue;
            int row=rows[pivot][k];
            bool feasible=true;
            for(int q=0;q<n;q++) if((left & (1<<q))!=0) {
                int sign=(row>>(2*q))&3;
                uint narrowed=domains[depth,q] & choicesBySign[q,pivot,2-sign];
                if(narrowed==0) {feasible=false;break;}
                domains[depth+1,q]=narrowed;
            }
            if(feasible) Visit(depth+1,left,open && (uniformRows[pivot]&(1<<k))!=0);
        }
    }

    void Count(string input)
    {
        Parent(input);
        Pencils();
        total=uniform=0;
        Visit(0,(1<<n)-1,uniformParent);
        if(total%2!=0 || uniform%2!=0) throw new InvalidDataException("Unpaired orientations");
        total/=2; uniform/=2;
    }


    static void Main(string[] args){
        var engine=new ExtensionCounts(9);
        long total=0;int n=0;
        using(var dst=new StreamWriter(args[1],false)){
            foreach(string record in File.ReadLines(args[0])){
                string word=record;
                engine.Parent(word);engine.Pencils();
                int count=0,h=0;var flats=new List<int>();
                for(int z=2;z<9;z++)for(int y=1;y<z;y++)for(int x=0;x<y;x++,h++)if(word[h]=='0')flats.Add((1<<x)|(1<<y)|(1<<z));
                int left=flats[0]&~flats[1],right=flats[1]&~flats[0];
                for(int b=1;b<9;b++)for(int a=0;a<b;a++){
                    if(!(((left>>a&1)==1&&(right>>b&1)==1)||((left>>b&1)==1&&(right>>a&1)==1)))continue; for(int p=0;p<9;p++){
                        if(p!=a && p!=b)engine.domains[0,p]=(uint)engine.uniformRows[p];
                        else {
                            int mate=p==a?b:a;
                            uint mask=engine.choicesBySign[p,mate,1];
                            for(int q=0;q<9;q++)
                                if(q!=mate && q!=p)mask&=~engine.choicesBySign[p,q,1];
                            engine.domains[0,p]=mask;
                        }
                    }
                    engine.total=engine.uniform=0;engine.Visit(0,511,false);
                    if(engine.total%2!=0)throw new InvalidDataException();
                    count+=engine.total/2;
                }
                dst.WriteLine(count);total+=count;n++;
            }
        }
        Console.WriteLine(n+" single-triple parents; "+total+" signed extensions");
    }
}
