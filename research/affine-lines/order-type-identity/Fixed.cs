// Count simple labeled one-element extensions, up to reversing the new point.
// Rank-three chirotopes are in colex order and have at most nine old labels.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;

partial class OrbitCounts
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
    int fixedTotal, fixedUniform;
    readonly int[] selected = new int[Max];
    int[][] images, flips;
    bool[] identities;
    void LoadActions(string line)
    {
        string[] actions=line.Split(',');
        images=new int[actions.Length][];
        flips=new int[actions.Length][];
        identities=new bool[actions.Length];
        for(int h=0;h<actions.Length;h++){
            images[h]=new int[n];
            flips[h]=new int[n];
            identities[h]=true;
            for(int i=0;i<n;i++){
                int code=actions[h][i]-'A';
                images[h][i]=code%n;
                flips[h][i]=code>=n ? -1 : 1;
                if(images[h][i]!=i || flips[h][i]!=1) identities[h]=false;
            }
            for(int c=2;c<n;c++)for(int b=1;b<c;b++)for(int a=0;a<b;a++){
                int original=chi[a,b,c];
                int transformed=chi[images[h][a],images[h][b],images[h][c]]*flips[h][a]*flips[h][b]*flips[h][c];
                if(original!=transformed)throw new InvalidDataException("Action failed old chirotope");
            }
        }
    }

    bool Fixed(int h)
    {
        if(identities[h])return true;
        int direction=0;
        for(int j=1;j<n;j++)for(int i=0;i<j;i++){
            int old=((selected[i]>>(2*j))&3)-1;
            int dest=((selected[images[h][i]]>>(2*images[h][j]))&3)-1;
            if(old==0 || dest==0){
                if(old!=dest)return false;
            } else {
                int value=old*dest*flips[h][i]*flips[h][j];
                if(direction!=0&&value!=direction)return false;
                direction=value;
            }
        }
        return true;
    }

    OrbitCounts(int size)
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
            for(int k=0;candidates!=0;k++,candidates>>=1){
                if((candidates&1)==0)continue;
                selected[pivot]=rows[pivot][k];
                for(int h=0;h<images.Length;h++)if(moves[h] && Fixed(h)){
                    char[] word=new char[120];parentWord.CopyTo(0,word,0,84);int t=84;
                    for(int j=1;j<9;j++)for(int i=0;i<j;i++)word[t++]="-0+"[(selected[i]>>(2*j))&3];
                    // A nine-point flat has no four-point projective frame. It is
                    // the unique disconnected near-pencil and is handled directly.
                    if(isNear && childNear(word)){near++;break;}
                    output.WriteLine(word);hits++;break;
                }
            }
            return;
        }
        for(int k=0;candidates!=0;k++,candidates>>=1) {
            if((candidates&1)==0) continue;
            int row=rows[pivot][k];
            selected[pivot]=row;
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

    bool[] moves; string parentWord;StreamWriter output;bool isNear;long hits,near;
    static int idx(int a,int b,int c){return c*(c-1)*(c-2)/6+b*(b-1)/2+a;}
    static bool childNear(char[] w){
        for(int p=0;p<10;p++){
            bool good=true;
            for(int c=2;c<10 && good;c++)for(int b=1;b<c && good;b++)for(int a=0;a<b;a++)
                if(a!=p&&b!=p&&c!=p && w[idx(a,b,c)]!='0'){good=false;break;}
            if(good)return true;
        }
        return false;
    }
    static void Main(string[] args){
        var e=new OrbitCounts(9);
        string[] words=File.ReadAllLines(args[0]);int count=0;
        using(var dst=new StreamWriter(args[2],false)){
            e.output=dst;
            foreach(var line in File.ReadLines(args[1])){
                var f=line.Split(' ');int id=int.Parse(f[0]);e.parentWord=words[id];e.Parent(words[id]);e.LoadActions(f[2]);e.Pencils();
                e.isNear=words[id].Replace("+","").Replace("-","").Length==56;
                e.moves=new bool[e.images.Length];
                for(int h=0;h<e.images.Length;h++)for(int j=0;j<9;j++)if(e.images[h][j]!=j)e.moves[h]=true;
                for(int k=0;k<e.rows[0].Count;k++){
                    int row=e.rows[0][k],first=0;
                    for(int j=1;j<9&&first==0;j++)first=((row>>(2*j))&3)-1;
                    if(first<0)e.domains[0,0]&=~(1u<<k);
                }
                e.Visit(0,511,false);count++;
            }
        }
        Console.WriteLine("Parents {0}; symmetric fixed-label words {1}; near-pencil occurrences omitted {2}",count,e.hits,e.near);
    }
}
