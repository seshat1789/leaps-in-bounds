using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;

// Fixed-frame orbit enumeration for PG(2,7). An input-free executable prints one
// representative, its number of normalized subsets, ordered frames and orbit size.
public class PlaneSeven {
    const int Q=7, N=57;
    static List<int[]> pts=new List<int[]>();
    static int[,,] norm=new int[7,7,7], D=new int[N,N,N];
    static int[,] div=new int[Q,Q], choose=new int[54,7];
    static int[,,] part=new int[7,256,7];
    static int[] bits=new int[256];
    static List<ulong[]> action=new List<ulong[]>();
    static int mod(int x){return (x%Q+Q)%Q;}
    static int det(int[] a,int[] b,int[] c){
        return mod(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]));
    }
    static int Image(int a,int b,int c,int d,int p){
        return norm[div[D[b,c,p],D[b,c,d]],div[D[c,a,p],D[c,a,d]],div[D[a,b,p],D[a,b,d]]];
    }
    static void Init(){
        for(int d=1;d<Q;d++)for(int x=0;x<Q;x++)div[d*x%Q,d]=x;
        pts.AddRange(new[]{new[]{1,0,0},new[]{0,1,0},new[]{0,0,1},new[]{1,1,1}});
        for(int a=0;a<Q;a++)for(int b=0;b<Q;b++)for(int c=0;c<Q;c++){
            int t=a!=0?a:b!=0?b:c;
            if(t!=1)continue;
            var point=new[]{a,b,c};
            if(!pts.Any(v=>v.SequenceEqual(point)))pts.Add(point);
        }
        if(pts.Count!=N)throw new Exception("Point count");
        for(int p=0;p<N;p++)for(int s=1;s<Q;s++)norm[pts[p][0]*s%Q,pts[p][1]*s%Q,pts[p][2]*s%Q]=p;
        for(int a=0;a<N;a++)for(int b=0;b<N;b++)for(int c=0;c<N;c++)D[a,b,c]=det(pts[a],pts[b],pts[c]);
        for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){
            if(a==b||a==c||a==d||b==c||b==d||c==d)continue;
            var row=new ulong[N];
            for(int p=4;p<N;p++)row[p]=1UL<<(Image(a,b,c,d,p)-4);
            action.Add(row);
        }
        for(int n=0;n<=53;n++){choose[n,0]=1;for(int j=1;j<=6;j++)if(j<=n)choose[n,j]=choose[n-1,j]+choose[n-1,j-1];}
        for(int v=1;v<256;v++)bits[v]=bits[v/2]+(v&1);
        for(int block=0;block<7;block++)for(int v=0;v<256;v++)for(int used=0;used<=6;used++){
            int j=used;
            for(int b=0;b<8;b++)if((v&(1<<b))!=0){j++;if(j<=6&&8*block+b<53)part[block,v,used]+=choose[8*block+b,j];}
        }
    }
    static int Rank(ulong s){
        int used=0,sum=0;
        for(int b=0;s!=0;b++,s>>=8){int v=(int)(s&255);sum+=part[b,v,used];used+=bits[v];}
        return sum;
    }
    static int Main(string[] args){
        Init();
        int[] p={0,1,2,3,4,5,6,7,8,9};
        bool[] seen=new bool[choose[53,6]];
        int covered=0,orbits=0;long subsets=0;
        var orbit=new HashSet<int>();int[] o=new int[6];
        using(var log=new StreamWriter(args[0])){
            while(true){
                ulong s=0;for(int j=4;j<10;j++)s|=1UL<<(p[j]-4);
                if(!seen[Rank(s)]){
                    int frames=0;orbit.Clear();
                    for(int i=0;i<7;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<9;k++)for(int l=k+1;l<10;l++){
                        int a=p[i],b=p[j],c=p[k],d=p[l];
                        if(D[a,b,c]==0||D[a,b,d]==0||D[a,c,d]==0||D[b,c,d]==0)continue;
                        int t=0;for(int h=0;h<10;h++)if(h!=i&&h!=j&&h!=k&&h!=l)o[t++]=Image(a,b,c,d,p[h]);
                        foreach(var perm in action)orbit.Add(Rank(perm[o[0]]|perm[o[1]]|perm[o[2]]|perm[o[3]]|perm[o[4]]|perm[o[5]]));
                        frames+=24;
                    }
                    if(!orbit.Contains(Rank(s)))throw new Exception("Frame identity");
                    foreach(int h in orbit){if(seen[h])throw new Exception("Orbit overlap");seen[h]=true;}
                    covered+=orbit.Count;orbits++;
                    long pairs=(long)orbit.Count*342*336*294/6;
                    if(pairs%frames!=0)throw new Exception("Nonintegral orbit");
                    subsets+=pairs/frames;
                    log.WriteLine(string.Join(" ",p)+" "+orbit.Count+" "+frames+" "+(pairs/frames));
                }
                int t2=9;
                while(t2>=4&&p[t2]==N-10+t2)t2--;
                if(t2<4)break;
                p[t2]++;for(int h=t2+1;h<10;h++)p[h]=p[h-1]+1;
            }
        }
        Console.WriteLine("Normalized: {0}; PGL orbits: {1}; subsets: {2}",covered,orbits,subsets);
        return (covered==22957480 && subsets==43183019880L)?0:1;
    }
}
