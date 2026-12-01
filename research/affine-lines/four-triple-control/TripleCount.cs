using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;

partial class OrbitCounts
{
    int cutoff;
    int[,] zeroCount;
    uint[,] byZeros;
    int[] fixedCounts;

    void VisitSparse(int depth,int remaining,int zeros)
    {
        int pivot=-1,best=33;
        for(int p=0;p<n;p++) if((remaining & 1<<p)!=0){
            int count=Pop(domains[depth,p]);
            if(count<best){best=count;pivot=p;}
        }
        uint candidates=domains[depth,pivot];
        int left=remaining^(1<<pivot);
        if(left==0 && images.Length==1){
            for(int j=0;j<=n-1 && j+zeros<=2*cutoff;j++){
                int count=Pop(candidates & byZeros[pivot,j]);
                if(count!=0){
                    if(((j+zeros)&1)!=0) throw new InvalidDataException("Odd doubled zero count");
                    fixedCounts[(j+zeros)/2]+=count;
                }
            }
            return;
        }
        for(int k=0;candidates!=0;k++,candidates>>=1){
            if((candidates&1)==0) continue;
            int z=zeros+zeroCount[pivot,k];
            if(z>2*cutoff) continue;
            int row=rows[pivot][k];
            selected[pivot]=row;
            if(left==0){
                if((z&1)!=0) throw new InvalidDataException("Odd doubled zero count");
                for(int h=0;h<images.Length;h++) if(Fixed(h)) fixedCounts[z/2]++;
                continue;
            }
            bool feasible=true;
            for(int q=0;q<n;q++) if((left & 1<<q)!=0){
                int sign=(row>>(2*q))&3;
                uint narrowed=domains[depth,q] & choicesBySign[q,pivot,2-sign];
                if(narrowed==0){feasible=false;break;}
                domains[depth+1,q]=narrowed;
            }
            if(feasible) VisitSparse(depth+1,left,z);
        }
    }

    int[] Sparse(string word,string action,int limit)
    {
        int existing=0;
        foreach(char s in word) if(s=='0') existing++;
        if(existing>limit) return null;
        cutoff=limit-existing;
        Parent(word);
        LoadActions(action);
        Pencils();
        fixedCounts=new int[cutoff+1];
        zeroCount=new int[n,32];
        byZeros=new uint[n,n];
        for(int p=0;p<n;p++) for(int k=0;k<rows[p].Count;k++){
            int row=rows[p][k],z=0;
            for(int q=0;q<n;q++) if(q!=p && ((row>>(2*q))&3)==1) z++;
            zeroCount[p,k]=z;
            byZeros[p,z] |= 1u<<k;
        }
        for(int p=0;p<n;p++){
            uint feasible=0;
            for(int z=0;z<n && z<=cutoff;z++) feasible |= byZeros[p,z];
            domains[0,p] &= feasible;
        }
        VisitSparse(0,(1<<n)-1,0);
        int[] counts=new int[limit+1];
        for(int z=0;z<=cutoff;z++){
            int divisor=2*images.Length;
            if(fixedCounts[z]%divisor!=0) throw new InvalidDataException("Burnside divisibility");
            counts[z+existing]=fixedCounts[z]/divisor;
        }
        return counts;
    }

    public static void Main(string[] args)
    {
        int n=int.Parse(args[0]),threshold=int.Parse(args[3]);
        var counter=new OrbitCounts(n);
        string prefix=Path.Combine(args[1],args[2]+"-");
        var actions=new Dictionary<int,string>();
        foreach(string row in File.ReadLines(prefix+"actions.txt")){
            var f=row.Split(' ');actions.Add(int.Parse(f[0]),f[2]);
        }
        string identity="ABCDEFGHI".Substring(0,n);
        long[] sums=new long[threshold+1];int i=0,eligible=0;
        var watch=Stopwatch.StartNew();
        using(var target=new StreamWriter(args[4],false)){
            foreach(string word in File.ReadLines(prefix+"parents.txt")){
                string code=actions.ContainsKey(i)?actions[i]:identity;
                var totals=counter.Sparse(word,code,threshold);
                if(totals!=null){
                    for(int z=0;z<=threshold;z++) sums[z]+=totals[z];
                    target.WriteLine("{0} {1}",i,string.Join(" ",totals));
                    if(++eligible%2048==0) target.Flush();
                }
                i++;
            }
        }
        Console.WriteLine(string.Join(" ",sums));
        Console.WriteLine("Parents {0}; eligible {1}; elapsed seconds {2:F1}",i,eligible,watch.Elapsed.TotalSeconds);
    }
}
