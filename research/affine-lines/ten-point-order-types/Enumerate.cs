using System;
using System.IO;
using System.Collections.Generic;

partial class OrbitCounts {
    OrbitCounts enlarged;
    List<int> involutions;
    string parentWord;
    StreamWriter sink;
    long xTotal,pairsTotal;
    static char Symbol(int s){return "-0+"[s+1];}
    int[,] y=new int[8,8];
    int[] possibilities=new int[8],last=new int[8];

    void ProcessFirst(){
        char[] x=new char[28];int t=0;
        for(int b=1;b<8;b++)for(int a=0;a<b;a++)x[t++]=Symbol(((selected[a]>>(2*b))&3)-1);
        string first=parentWord+new string(x);
        enlarged.Parent(first);enlarged.Pencils();xTotal++;
        foreach(int h in involutions){
            var p=images[h];var f=flips[h];
            for(int j=1;j<8;j++)for(int i=0;i<j;i++){
                int s=(((selected[i]>>(2*j))&3)-1)*f[i]*f[j];
                y[p[i],p[j]]=s;y[p[j],p[i]]=-s;
            }
            bool feasible=true;
            for(int i=0;i<8;i++){
                int mask=0;
                foreach(int row in enlarged.rows[i]){
                    bool match=true;
                    for(int j=0;j<8&&match;j++)if(i!=j)match=((row>>(2*j))&3)==y[i,j]+1;
                    if(match)mask|=1<<((row>>16)&3);
                }
                possibilities[i]=mask;
                if(mask==0){feasible=false;break;}
            }
            if(!feasible)continue;
            foreach(int row in enlarged.rows[8]){
                bool ok=true;
                for(int i=0;i<8&&ok;i++){
                    last[i]=1-((row>>(2*i))&3);
                    if((possibilities[i]&(1<<(last[i]+1)))==0)ok=false;
                }
                if(!ok)continue;
                for(int i=0;i<8&&ok;i++)if(last[p[i]]!=-f[i]*last[i])ok=false;
                if(!ok)continue;
                char[] tail=new char[36];t=0;
                for(int j=1;j<8;j++)for(int i=0;i<j;i++)tail[t++]=Symbol(y[i,j]);
                for(int i=0;i<8;i++)tail[t++]=Symbol(last[i]);
                sink.WriteLine(first+new string(tail));pairsTotal++;
            }
        }
    }

    void VisitFirst(int depth,int available){
        int pivot=-1,best=33;
        for(int p=0;p<8;p++)if((available & 1<<p)!=0){
            int n=Pop(domains[depth,p]);if(n<best){best=n;pivot=p;}
        }
        int rest=available^(1<<pivot);uint choices=domains[depth,pivot];
        for(int k=0;choices!=0;k++,choices>>=1){
            if((choices&1)==0)continue;
            int row=rows[pivot][k];selected[pivot]=row;
            if(rest==0){ProcessFirst();continue;}
            bool viable=true;
            for(int q=0;q<8;q++)if((rest&1<<q)!=0){
                int s=(row>>(2*q))&3;
                uint d=domains[depth,q]&choicesBySign[q,pivot,2-s];
                if(d==0){viable=false;break;}domains[depth+1,q]=d;
            }
            if(viable)VisitFirst(depth+1,rest);
        }
    }

    public static void Main(string[] args){
        var counter=new OrbitCounts(8);counter.enlarged=new OrbitCounts(9);
        string prefix=Path.Combine(args[0],"eight-");
        var words=File.ReadAllLines(prefix+"parents.txt");
        int parents=0,hs=0;
        using(var dst=new StreamWriter(args[1],false)){
            counter.sink=dst;
            foreach(string line in File.ReadLines(prefix+"actions.txt")){
                var fields=line.Split(' ');int id=int.Parse(fields[0]);
                counter.Parent(words[id]);counter.LoadActions(fields[2]);
                var keep=new List<int>();
                for(int h=0;h<counter.images.Length;h++){
                    var p=counter.images[h];var f=counter.flips[h];bool ok=true;
                    for(int i=0;i<8;i++)if(p[i]==i||p[p[i]]!=i||f[i]!=f[p[i]])ok=false;
                    if(ok)keep.Add(h);
                }
                if(keep.Count==0)continue;
                counter.parentWord=words[id];counter.involutions=keep;counter.Pencils();
                for(int k=0;k<counter.rows[0].Count;k++){
                    int row=counter.rows[0][k];
                    for(int i=1;i<8;i++){
                        int s=((row>>(2*i))&3)-1;if(s==0)continue;
                        if(s<0)counter.domains[0,0]&=~(1u<<k);
                        break;
                    }
                }
                counter.VisitFirst(0,255);parents++;hs+=keep.Count;
            }
        }
        Console.WriteLine("Parents {0}; actions {1}; first extensions {2}; two-point extensions {3}",parents,hs,counter.xTotal,counter.pairsTotal);
    }
}
