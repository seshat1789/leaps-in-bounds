using System;
using System.IO;
using System.Collections.Generic;

class Independent {
    const int N=10,All=1023;
    static int[,] triple=new int[120,3];
    static List<int[]> fours=new List<int[]>(),pairs=new List<int[]>();
    int[,,] chi=new int[N,N,N];
    int[] col=new int[N],image=new int[N],flip=new int[N],frame=new int[4],rest=new int[6];
    int[,] options=new int[6,N];
    bool[] chamber=new bool[512];int[] roots=new int[512];
    int group,chambers;
    static int Triple(int a,int b,int c){return c*(c-1)*(c-2)/6+b*(b-1)/2+a;}
    static Independent(){
        for(int d=0;d<N;d++)for(int c=0;c<d;c++){
            pairs.Add(new int[]{c,d});
            for(int b=0;b<c;b++){
                int idx=Triple(b,c,d);triple[idx,0]=b;triple[idx,1]=c;triple[idx,2]=d;
                for(int a=0;a<b;a++)fours.Add(new int[]{a,b,c,d});
            }
        }
    }
    void Word(string w){
        if(w.Length!=120)throw new InvalidDataException("Expected 120 brackets");
        Array.Clear(col,0,N);
        for(int i=0;i<120;i++){
            int s="-0+".IndexOf(w[i])-1,a=triple[i,0],b=triple[i,1],c=triple[i,2];
            if(s< -1)throw new InvalidDataException("Invalid sign");
            chi[a,b,c]=chi[b,c,a]=chi[c,a,b]=s;chi[a,c,b]=chi[c,b,a]=chi[b,a,c]=-s;
            if(s==0){col[a]++;col[b]++;col[c]++;}
        }
    }
    void Axioms(){
        foreach(var p in pairs){
            int a=p[0],b=p[1];bool independent=false;
            for(int i=0;i<N;i++)if(chi[a,b,i]!=0)independent=true;
            if(!independent)throw new InvalidDataException("Parallel points");
            foreach(var q in fours){
                int x=q[0],y=q[1],z=q[2],t=q[3];
                int s0=chi[a,b,x]*chi[y,z,t],s1=-chi[a,b,y]*chi[x,z,t],s2=chi[a,b,z]*chi[x,y,t],s3=-chi[a,b,t]*chi[x,y,z];
                bool plus=s0>0||s1>0||s2>0||s3>0,minus=s0<0||s1<0||s2<0||s3<0;
                if(plus!=minus)throw new InvalidDataException("Strong Grassmann-Pluecker relation");
            }
        }
    }
    void RemoveCircuit(int[] labels,int[] signs){
        int mask=0,pos=0;
        for(int k=0;k<labels.Length;k++){
            if(signs[k]==0)throw new InvalidDataException("Nonminimal circuit");
            mask|=1<<labels[k];if(signs[k]>0)pos|=1<<labels[k];
        }
        for(int v=0;v<512;v++){
            int s=v&mask;if(s==pos||s==(mask^pos))chamber[v]=false;
        }
    }
    void Topes(){
        for(int v=0;v<512;v++){chamber[v]=true;roots[v]=v;}
        for(int i=0;i<120;i++){
            int a=triple[i,0],b=triple[i,1],c=triple[i,2];if(chi[a,b,c]!=0)continue;
            int q=0;while(chi[a,b,q]==0)q++;
            RemoveCircuit(new int[]{a,b,c},new int[]{chi[b,c,q],-chi[a,c,q],chi[a,b,q]});
        }
        foreach(var q in fours){
            int a=q[0],b=q[1],c=q[2],d=q[3];var signs=new int[]{chi[b,c,d],-chi[a,c,d],chi[a,b,d],-chi[a,b,c]};
            if(Array.IndexOf(signs,0)<0)RemoveCircuit(q,signs);
        }
        chambers=0;foreach(bool v in chamber)if(v)chambers++;
    }
    int Root(int v){while(roots[v]!=v)v=roots[v];return v;}
    void ConfirmAction(){
        for(int j=0;j<120;j++){
            int a=triple[j,0],b=triple[j,1],c=triple[j,2];
            if(chi[a,b,c]!=flip[a]*flip[b]*flip[c]*chi[image[a],image[b],image[c]])return;
        }
        group++;
        for(int v=0;v<512;v++)if(chamber[v]){
            int f=0;for(int j=0;j<N;j++)if(((v>>j)&1)!=(flip[j]<0?1:0))f|=1<<image[j];
            f=Math.Min(f,All^f);if(!chamber[f])throw new InvalidDataException("Tope mismatch");
            roots[Root(v)]=Root(f);
        }
    }
    void Assign(int depth,int occupied){
        if(depth==6){ConfirmAction();return;}
        int a=rest[depth];
        for(int b=0;b<N;b++)if((occupied&(1<<b))==0&&options[depth,b]!=0){
            image[a]=b;flip[a]=options[depth,b];Assign(depth+1,occupied|(1<<b));
        }
    }
    void TestFrame(int A,int B,int C,int D){
        int a=frame[0],b=frame[1],c=frame[2],d=frame[3];
        int ra=chi[b,c,d]*chi[B,C,D],rb=chi[a,c,d]*chi[A,C,D],rc=chi[a,b,d]*chi[A,B,D],rd=chi[a,b,c]*chi[A,B,C];
        int r=ra*rb*rc*rd;if(r==0)return;
        flip[a]=ra*r;flip[b]=rb*r;flip[c]=rc*r;flip[d]=rd*r;
        image[a]=A;image[b]=B;image[c]=C;image[d]=D;
        int occupied=(1<<A)|(1<<B)|(1<<C)|(1<<D);
        for(int i=0;i<6;i++){
            int x=rest[i];bool any=false;
            for(int y=0;y<N;y++){
                options[i,y]=0;
                if((occupied&(1<<y))!=0||col[x]!=col[y])continue;
                int s=0;bool ok=true;
                for(int k=1;k<4&&ok;k++)for(int j=0;j<k;j++){
                    int u=frame[j],v=frame[k],v1=chi[u,v,x],v2=chi[image[u],image[v],y]*flip[u]*flip[v];
                    if(v1==0||v2==0){if(v1!=v2){ok=false;break;}}
                    else if(s==0)s=v1*v2;else if(s!=v1*v2){ok=false;break;}
                }
                if(ok&&s!=0){options[i,y]=s;any=true;}
            }
            if(!any)return;
        }
        Assign(0,occupied);
    }
    void Groups(){
        var counts=new int[100];foreach(int c in col)counts[c]++;
        int best=Int32.MaxValue;
        foreach(var q in fours){
            int a=q[0],b=q[1],c=q[2],d=q[3];
            if(chi[a,b,c]*chi[a,b,d]*chi[a,c,d]*chi[b,c,d]==0)continue;
            int weight=counts[col[a]]*counts[col[b]]*counts[col[c]]*counts[col[d]];
            if(weight<best){best=weight;Array.Copy(q,frame,4);}
        }
        if(best==Int32.MaxValue)throw new InvalidDataException("Near-pencil or nonspanning input");
        for(int x=0,i=0;x<N;x++)if(Array.IndexOf(frame,x)<0)rest[i++]=x;
        group=0;
        for(int a=0;a<N;a++)if(col[a]==col[frame[0]])
        for(int b=0;b<N;b++)if(a!=b&&col[b]==col[frame[1]])
        for(int c=0;c<N;c++)if(c!=a&&c!=b&&col[c]==col[frame[2]]&&chi[a,b,c]!=0)
        for(int d=0;d<N;d++)if(d!=a&&d!=b&&d!=c&&col[d]==col[frame[3]])TestFrame(a,b,c,d);
    }
    public static void Main(string[] args){
        var test=new Independent();int cases=0;
        string row;while((row=Console.ReadLine())!=null){
            var f=row.Split(' ');test.Word(f[0]);test.Axioms();test.Topes();test.Groups();
            int o=0;for(int i=0;i<512;i++)if(test.chamber[i]&&test.Root(i)==i)o++;
            if(test.group!=int.Parse(f[1])||test.chambers!=int.Parse(f[2])||o!=int.Parse(f[3]))
                throw new InvalidDataException("Expected group, chamber and orbit totals differ: "+row);
            cases++;
        }
        Console.WriteLine("All {0} representatives passed full rank-three sign axioms, frame-based groups and signed circuit chamber orbits.",cases);
    }
}
