using System;
using System.IO;
using System.Diagnostics;

partial class SharedSolver
{
    static void SignedInteger(BinaryWriter dst,long num){
        ulong v=unchecked((ulong)((num<<1)^(num>>63)));
        while(v>=128){dst.Write((byte)((v&127)|128));v>>=7;}
        dst.Write((byte)v);
    }

    static void Main(string[] args){
        int attempts=int.Parse(args[4]);
        int cap=args.Length>5 ? int.Parse(args[5]) : Int32.MaxValue;
        uint salt=args.Length>6 ? uint.Parse(args[6]) : 13579u;
        string[] parents=File.ReadAllLines(args[0]);
        var engine=new Engine();
        long ok=0,classes=0,goodMarks=0,marks=0;
        var watch=Stopwatch.StartNew();
        using(var reader=new BinaryReader(File.OpenRead(args[1])))
        using(var witness=new BinaryWriter(File.Create(args[2])))
        using(var pending=new BinaryWriter(File.Create(args[3]))){
            if(reader.BaseStream.Length%22!=0)throw new InvalidDataException("Truncated input");
            while(reader.BaseStream.Position<reader.BaseStream.Length && classes<cap){
                int id=reader.ReadInt32();ulong z=reader.ReadUInt64(),p=reader.ReadUInt64();
                byte m=reader.ReadByte(),g=reader.ReadByte();
                var s=new char[120];parents[id].CopyTo(0,s,0,84);
                for(int bit=0;bit<36;bit++)s[84+bit]=(z&(1UL<<bit))!=0?'0':(p&(1UL<<bit))!=0?'+':'-';
                uint seed=unchecked(salt*16777619u+(uint)id+17u*(uint)(z^(z>>32))+31u*(uint)(p^(p>>32)));
                classes++;marks+=m;
                if(engine.Find(new string(s),attempts,seed)){
                    ok++;goodMarks+=m;witness.Write((byte)1);
                    for(int i=0;i<10;i++)for(int j=0;j<3;j++)SignedInteger(witness,engine.pts[i,j]);
                }else{
                    witness.Write((byte)0);pending.Write(id);pending.Write(z);pending.Write(p);pending.Write(m);pending.Write(g);
                }
                if(classes%131072==0){witness.Flush();pending.Flush();}
            }
        }
        Console.WriteLine("Projective {0}/{1}; marked {2}/{3}; LPs {4}; rejected proposals {5}; elapsed {6:F1}s",ok,classes,goodMarks,marks,engine.trials,engine.invalid,watch.Elapsed.TotalSeconds);
    }
}
