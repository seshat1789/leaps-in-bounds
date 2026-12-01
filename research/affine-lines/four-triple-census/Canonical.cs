using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;

class FourCanonical {
    public static int[] masks=new int[120], pairMasks=new int[36];
    static int[] bymask=new int[1024],par=new int[1024];
    static byte[][] gauge=new byte[1024][];
    static List<int[]> linePerms=new List<int[]>();
    public class Action {public int[] p;public byte[] map;}
    public class Shape {public string id;public int[] masks,orbit,pivots,solve,cols;public Action[] actions;public bool[] zero;public long raw,rooted,count,marks;}
    class Variant {public Shape shape;public int[] transfer;}
    public class Plan {public Shape shape;public int xp;public byte[] map;public bool inOrbit;}
    Dictionary<ulong,Variant> variants=new Dictionary<ulong,Variant>();
    public List<Shape> shapes=new List<Shape>();
    byte[] local=new byte[120],best=new byte[120],trial=new byte[120];int[] roots=new int[10];
    static byte[] Map(int[] p){
        byte[] result=new byte[120];int t=0;
        for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){
            int a=p[i],b=p[j],c=p[k],rev=((a>b?1:0)^(a>c?1:0)^(b>c?1:0));
            result[t++]=(byte)(bymask[(1<<a)|(1<<b)|(1<<c)]|(rev<<7));
        }
        return result;
    }
    static ulong Signature(int[] v){var copy=(int[])v.Clone();Array.Sort(copy);ulong key=0;foreach(int i in copy)key=(key<<4)|(uint)i;return key;}
    public FourCanonical(string templates){
        for(int i=1;i<1024;i++)par[i]=par[i>>1]^(i&1);
        for(int k=2,t=0;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++){masks[t]=(1<<i)|(1<<j)|(1<<k);bymask[masks[t]]=t++;}
        for(int b=1,t=0;b<9;b++)for(int a=0;a<b;a++)pairMasks[t++]=(1<<a)|(1<<b);
        for(int flip=0;flip<1024;flip++){gauge[flip]=new byte[120];for(int i=0;i<120;i++)gauge[flip][i]=(byte)par[flip&masks[i]];}
        linePerms.Clear();
        for(int a=0;a<4;a++)for(int b=0;b<4;b++)if(a!=b)for(int c=0;c<4;c++)if(c!=a&&c!=b)linePerms.Add(new[]{a,b,c,6-a-b-c});
        foreach(string row in File.ReadLines(templates)){
            var cells=row.Split(' ');var s=new Shape();s.id=cells[0];s.masks=s.id.Select(c=>Convert.ToInt32(c.ToString(),16)).ToArray();
            s.orbit=cells[1].Select(c=>c-'0').ToArray();s.actions=cells.Skip(2).Select(v=>{var p=v.Select(c=>c-'0').ToArray();return new Action{p=p,map=Map(p)};}).ToArray();
            int[] flats=new int[4];for(int i=0;i<10;i++)for(int j=0;j<4;j++)if((s.masks[i]&(1<<j))!=0)flats[j]|=1<<i;
            s.zero=masks.Select(m=>flats.Any(f=>(f&m)==m)).ToArray();
            var piv=new List<int>();int[] basis=new int[10];
            for(int i=0;i<120;i++)if(!s.zero[i]){
                int m=masks[i];
                for(int j=9;j>=0;j--)if((m&(1<<j))!=0){
                    if(basis[j]!=0)m^=basis[j];else{basis[j]=m;piv.Add(i);break;}
                }
            }
            if(piv.Count!=10)throw new Exception("Sign-gauge rank");
            s.pivots=piv.ToArray();s.cols=Enumerable.Range(0,120).Where(i=>!s.zero[i]&&!piv.Contains(i)).ToArray();
            s.solve=new int[1024];
            for(int f=0;f<1024;f++){int b=0;for(int j=0;j<10;j++)b|=gauge[f][piv[j]]<<j;s.solve[b]=f;}
            foreach(var lp in linePerms){
                int[] mix=new int[16],inv=new int[16];
                for(int v=0;v<16;v++){for(int j=0;j<4;j++)if((v&(1<<j))!=0)mix[v]|=1<<lp[j];inv[mix[v]]=v;}
                ulong sig=Signature(s.masks.Select(m=>mix[m]).ToArray());
                if(!variants.ContainsKey(sig))variants[sig]=new Variant{shape=s,transfer=inv};
            }
            shapes.Add(s);
        }
    }
    public Plan Layout(int[] flats){
        int[] v=new int[10];for(int i=0;i<10;i++)for(int j=0;j<4;j++)if((flats[j]&(1<<i))!=0)v[i]|=1<<j;
        var var=variants[Signature(v)];int[] p=Enumerable.Range(0,10).OrderBy(i=>var.transfer[v[i]]).ThenBy(i=>i).ToArray();
        int xp=Array.IndexOf(p,9);return new Plan{shape=var.shape,xp=xp,inOrbit=Array.IndexOf(var.shape.orbit,xp)>=0,map=Map(p)};
    }
    int Root(int x){while(roots[x]!=x)x=roots[x];return x;}
    // input uses negative sign bits; values of the four zero slots are ignored.
    public bool Canon(Plan plan,byte[] input,bool enforceOwner,byte[] record){
        var s=plan.shape;var lm=plan.map;
        for(int j=0;j<120;j++){int b=lm[j];local[j]=(byte)(input[b&127]^(b>>7));}
        bool have=false,owner=false;int[] first=null;int group=0,nmarks=0;
        int anchor=s.orbit[0];
        foreach(var act in s.actions){
            var map=act.map;int bits=0;
            for(int j=0;j<10;j++){int b=map[s.pivots[j]];bits|=(local[b&127]^(b>>7))<<j;}
            var g=gauge[s.solve[bits]];int rel=have?0:-1;
            foreach(int j in s.cols){
                int b=map[j];byte val=(byte)(local[b&127]^(b>>7)^g[j]);trial[j]=val;
                if(rel==0&&val!=best[j]){if(val>best[j]){rel=1;break;}rel=-1;}
            }
            if(rel>0)continue;
            if(rel<0){
                var tmp=best;best=trial;trial=tmp;have=true;first=act.p;group=1;nmarks=10;owner=act.p[anchor]==plan.xp;
                for(int j=0;j<10;j++)roots[j]=j;
            }else{
                group++;if(act.p[anchor]==plan.xp)owner=true;
                for(int j=0;j<10;j++){int a=Root(first[j]),b=Root(act.p[j]);if(a!=b){roots[a]=b;nmarks--;}}
            }
        }
        if(enforceOwner&&!owner)return false;
        if(group>255||group<1)throw new Exception("Group overflow");
        Array.Clear(record,0,17);
        for(int j=0;j<120;j++)if(!s.zero[j])record[j>>3]|=(byte)(128>>(j&7));
        foreach(int j in s.cols)if(best[j]!=0)record[j>>3]^=(byte)(128>>(j&7));
        record[15]=(byte)nmarks;record[16]=(byte)group;return true;
    }
}
