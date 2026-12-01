using System;
using System.Collections.Generic;
using System.IO;

partial class OrbitCounts {
    readonly int[] oldMultiple=new int[2];
    readonly int[,] tag=new int[9,32];
    readonly int[] parentBins=new int[200];
    readonly long[] bins=new long[200];
    int numberOld;

    bool PrepareTwo(string word,string action) {
        Parent(word);
        numberOld=0;
        for(int p=0;p<9;p++)for(int q=p+1;q<9;q++){
            int flat=0;for(int j=0;j<9;j++)if(chi[p,q,j]==0)flat|=1<<j;
            if(Pop((uint)flat)<3)continue;
            int index=Array.IndexOf(oldMultiple,flat,0,numberOld);
            if(index>=0)continue;
            if(numberOld==2)return false;
            oldMultiple[numberOld++]=flat;
        }
        LoadActions(action);Pencils();
        Array.Clear(parentBins,0,parentBins.Length);
        for(int p=0;p<9;p++)for(int k=0;k<rows[p].Count;k++){
            int row=rows[p][k],flat=1<<p,first=0;
            for(int q=0;q<9;q++)if(q!=p){
                int sign=((row>>(2*q))&3)-1;
                if(sign==0)flat|=1<<q;else if(first==0)first=sign;
            }
            if(first==0)throw new InvalidDataException("Degenerate pencil");
            if(p==0&&first<0)domains[0,p]&=~(1u<<k);
            int size=Pop((uint)flat);
            tag[p,k]=0;
            if(size==2&&numberOld==2)domains[0,p]&=~(1u<<k);
            if(size==1||(flat&-flat)!=(1<<p))continue;
            if(size==2)tag[p,k]=flat;
            else{
                int index=Array.IndexOf(oldMultiple,flat,0,numberOld);
                if(index<0)throw new InvalidDataException("Missing old flat");
                tag[p,k]=-(index+1);
            }
        }
        return true;
    }

    void Subtotal(int promote,int firstNew,int secondNew){
        const int marked=1<<9;
        int a=0,b=0;
        if(numberOld>0)a=oldMultiple[0]|((promote&1)!=0?marked:0);
        if(numberOld==2)b=oldMultiple[1]|((promote&2)!=0?marked:0);
        if(firstNew!=0){if(a==0)a=firstNew|marked;else b=firstNew|marked;}
        if(secondNew!=0)b=secondNew|marked;
        int m=Pop((uint)a),k=Pop((uint)b);
        int index=2*(10*Math.Max(m,k)+Math.Min(m,k))+((a&b)!=0?1:0);
        int fixedCount=1;
        if(images.Length>1){
            fixedCount=0;
            for(int h=0;h<images.Length;h++)if(Fixed(h))fixedCount++;
        }
        parentBins[index]+=fixedCount;
    }

    void VisitTwo(int depth,int left,int promote,int first,int second,int used){
        int pivot=-1,best=33;
        for(int p=0;p<9;p++)if((left&(1<<p))!=0){
            int n=Pop(domains[depth,p]);if(n<best){best=n;pivot=p;}
        }
        int rest=left^(1<<pivot);
        uint candidates=domains[depth,pivot];
        for(int k=0;candidates!=0;k++,candidates>>=1){
            if((candidates&1)==0)continue;
            int code=tag[pivot,k],pm=promote,a=first,b=second,count=used;
            if(code<0)pm|=1<<(-1-code);
            if(code>0){
                if(count==2)continue;
                count++;if(a==0)a=code;else b=code;
            }
            int row=rows[pivot][k];selected[pivot]=row;
            if(rest==0){Subtotal(pm,a,b);continue;}
            bool ok=true;
            for(int q=0;q<9;q++)if((rest&(1<<q))!=0){
                int sign=(row>>(2*q))&3;
                uint restricted=domains[depth,q]&choicesBySign[q,pivot,2-sign];
                if(restricted==0){ok=false;break;}domains[depth+1,q]=restricted;
            }
            if(ok)VisitTwo(depth+1,rest,pm,a,b,count);
        }
    }

    public static void Main(string[] args){
        string prefix=Path.Combine(args[0],args[1]+"-");
        var actions=new Dictionary<int,string>();
        foreach(string row in File.ReadLines(prefix+"actions.txt")){
            var f=row.Split(' ');actions.Add(int.Parse(f[0]),f[2]);
        }
        var count=new OrbitCounts(9);int id=0,kept=0;
        foreach(string word in File.ReadLines(prefix+"parents.txt")){
            string action=actions.ContainsKey(id)?actions[id]:"ABCDEFGHI";
            if(count.PrepareTwo(word,action)){
                count.VisitTwo(0,511,0,0,0,count.numberOld);
                for(int i=0;i<200;i++){
                    if(count.parentBins[i]%count.images.Length!=0)throw new InvalidDataException("Orbit divisibility");
                    count.bins[i]+=count.parentBins[i]/count.images.Length;
                }
                kept++;
            }
            id++;
        }
        using(var f=new StreamWriter(args[2],false)){
            for(int i=0;i<200;i++)if(count.bins[i]>0)f.WriteLine("{0} {1} {2} {3}",i/20,i/2%10,i%2,count.bins[i]);
        }
        Console.WriteLine("{0} parents examined, {1} parents admit at most two multiple lines",id,kept);
    }
}
