using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;

partial class OrbitCounts
{
    uint[] unrestricted;
    List<int> longest;
    int qualifying;
    int largest;

    void FindLongFlats()
    {
        largest=2;
        longest=new List<int>();
        for(int p=0;p<n;p++) for(int q=p+1;q<n;q++)
        {
            int flat=0;
            for(int j=0;j<n;j++) if(chi[p,q,j]==0) flat |= 1<<j;
            int size=Pop((uint)flat);
            if(size>largest) {largest=size;longest.Clear();}
            if(size>=3 && size==largest && !longest.Contains(flat)) longest.Add(flat);
        }
    }

    void ForceUnion(int start,int occupied,int parity,List<int> forced)
    {
        for(int i=start;i<longest.Count;i++)
        {
            int flat=longest[i];
            // Distinct old joins sharing a label meet only at that old point.
            if((occupied & flat)!=0) continue;
            forced.Add(flat);
            for(int p=0;p<n;p++) domains[0,p]=unrestricted[p];
            foreach(int line in forced)
            {
                for(int p=0;p<n;p++) if((line & 1<<p)!=0)
                {
                    int q=0;
                    while(q==p || (line & 1<<q)==0) q++;
                    domains[0,p] &= choicesBySign[p,q,1];
                }
            }
            total=uniform=fixedTotal=fixedUniform=0;
            Visit(0,(1<<n)-1,false);
            qualifying+=parity*(images.Length==1 ? total : fixedTotal);
            ForceUnion(i+1,occupied|flat,-parity,forced);
            forced.RemoveAt(forced.Count-1);
        }
    }

    int MarkingsOnLongest(string word,string action,int allMarked,int general)
    {
        Parent(word);
        FindLongFlats();
        if(largest==2) return allMarked-general;
        LoadActions(action);
        Pencils();
        unrestricted=new uint[n];
        for(int p=0;p<n;p++) unrestricted[p]=domains[0,p];
        qualifying=0;
        ForceUnion(0,0,1,new List<int>());
        int divisor=2*images.Length;
        if(qualifying%divisor!=0 || qualifying<0 || qualifying>allMarked*divisor)
            throw new InvalidDataException("Burnside bounds failed");
        return qualifying/divisor;
    }

    public static void Main(string[] args)
    {
        int n=int.Parse(args[0]);
        var counter=new OrbitCounts(n);
        string prefix=Path.Combine(args[1],args[2]+"-");
        var parents=File.ReadAllLines(prefix+"parents.txt");
        var raw=File.ReadAllLines(prefix+"raw.txt");
        if(raw.Length!=parents.Length) throw new InvalidDataException("Incomplete parent count table");
        string identity="ABCDEFGHI".Substring(0,n);
        var actions=new Dictionary<int,string>();
        var marked=new Dictionary<int,int>();
        var uniformCounts=new Dictionary<int,int>();
        foreach(string row in File.ReadLines(prefix+"actions.txt")){
            var f=row.Split(' '); actions.Add(int.Parse(f[0]),f[2]);
        }
        foreach(string row in File.ReadLines(prefix+"symmetric.txt")){
            var f=row.Split(' '); int i=int.Parse(f[0]);
            marked.Add(i,int.Parse(f[5]));uniformCounts.Add(i,int.Parse(f[6]));
        }
        long[] bins=new long[n+1];
        int limit=args.Length>4 ? int.Parse(args[4]) : parents.Length;
        var watch=Stopwatch.StartNew();
        using(var target=new StreamWriter(args[3],false)){
            for(int i=0;i<limit;i++){
                var f=raw[i].Split(' ');
                if(int.Parse(f[0])!=i) throw new InvalidDataException("Row order");
                int all=marked.ContainsKey(i)?marked[i]:int.Parse(f[1]);
                int gp=marked.ContainsKey(i)?uniformCounts[i]:int.Parse(f[2]);
                string code=actions.ContainsKey(i)?actions[i]:identity;
                int moved=counter.MarkingsOnLongest(parents[i].Trim(),code,all,gp);
                bins[counter.largest]+=all-moved;
                bins[counter.largest+1]+=moved;
                target.WriteLine("{0} {1} {2} {3}",i,counter.largest,all-moved,moved);
                if((i+1)%4096==0) target.Flush();
            }
        }
        Console.WriteLine("Marked rank-three children with a spanning deletion, by largest flat:");
        Console.WriteLine(string.Join(" ",bins));
        Console.WriteLine("Parents {0}, elapsed seconds {1:F1}",limit,watch.Elapsed.TotalSeconds);
    }
}
