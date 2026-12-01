using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Globalization;
using System.Security.Cryptography;

partial class Realize {
    const int BlockRows=8192;
    static string KeyWord(byte[] record){
        char[] chars=new char[120];chars[0]='0';
        if((record[0]&128)!=0)throw new InvalidDataException("nonzero first canonical bit");
        for(int i=1;i<120;i++)chars[i]=((record[i>>3]&(128>>(i&7)))!=0?'+':'-');
        return new String(chars);
    }
    static string Hex(byte[] v,int n){
        var s=new StringBuilder(2*n);for(int i=0;i<n;i++)s.Append(v[i].ToString("x2"));return s.ToString();
    }
    static void WriteVar(BinaryWriter w,long signed){
        ulong v=unchecked((ulong)((signed<<1)^(signed>>63)));
        while(v>=128){w.Write((byte)((v&127)|128));v>>=7;}w.Write((byte)v);
    }
    static uint Seed(string s,uint salt){
        uint h=2166136261^salt;unchecked{foreach(char c in s)h=(h^(uint)c)*16777619;}
        return h;
    }
    static void Binary(string[] args){
        string input=args[1],folder=args[2];
        int limit=int.Parse(args[3]);
        int from=args.Length>4?int.Parse(args[4]):0;
        int stop=args.Length>5?int.Parse(args[5]):Int32.MaxValue;
        uint salt=args.Length>6?uint.Parse(args[6]):0;
        if(from<0 || from%BlockRows!=0 || stop<=from)throw new ArgumentException("start must be block-aligned");
        Directory.CreateDirectory(folder);
        var engine=new Engine();if(args.Length>7)engine.skipFirst=int.Parse(args[7]);var timer=Stopwatch.StartNew();
        using(var src=new FileStream(input,FileMode.Open,FileAccess.Read,FileShare.Read)){
            if(src.Length%16!=0 || src.Length/16>Int32.MaxValue)throw new InvalidDataException("input record alignment");
            stop=Math.Min(stop,(int)(src.Length/16));src.Position=16L*from;
            var bytes=new byte[16*BlockRows];var rec=new byte[16];
            for(int start=from;start<stop;start+=BlockRows){
                int n=Math.Min(BlockRows,stop-start);
                int got=0;while(got<n*16){int read=src.Read(bytes,got,n*16-got);if(read==0)throw new EndOfStreamException();got+=read;}
                string pref=Path.Combine(folder,start.ToString("D8"));
                byte[] hash;using(var sha=SHA256.Create())hash=sha.ComputeHash(bytes,0,n*16);
                string sig=Hex(hash,hash.Length);
                if(File.Exists(pref+".done")){
                    string[] meta=File.ReadAllText(pref+".done").Split(' ');
                    if(meta[0]!=sig || !File.Exists(pref+".coords") || !File.Exists(pref+".hard.jsonl"))throw new InvalidDataException("bad checkpoint");
                    if(meta[2]==meta[1] || (meta[9]==limit.ToString() && meta[10]==salt.ToString()))continue;
                }
                int solved=0,marks=0,fast=0,medium=0,deep=0;
                long beginLP=engine.trials,beginBad=engine.invalid;
                using(var output=new BinaryWriter(new BufferedStream(File.Create(pref+".coords.tmp"),65536)))
                using(var hard=new StreamWriter(pref+".hard.tmp",false)){
                    for(int i=0;i<n;i++){
                        Buffer.BlockCopy(bytes,i*16,rec,0,16);
                        if(rec[15]<1||rec[15]>10)throw new InvalidDataException("mark count");
                        string word=KeyWord(rec);
                        if(engine.Find(word,limit,Seed(word,salt))){
                            output.Write((byte)1);for(int j=0;j<10;j++)for(int k=0;k<3;k++)WriteVar(output,engine.pts[j,k]);
                            solved++;marks+=rec[15];if(engine.used<=5)fast++;else if(engine.used<=160)medium++;else deep++;
                        }else{
                            output.Write((byte)0);hard.WriteLine("{{\"key\":\"{0}\",\"word\":\"{1}\",\"marks\":{2}}}",Hex(rec,15),word,rec[15]);
                        }
                    }
                }
                MoveOutput(pref+".coords.tmp",pref+".coords");MoveOutput(pref+".hard.tmp",pref+".hard.jsonl");
                File.WriteAllText(pref+".done.tmp",String.Join(" ",new string[]{sig,n.ToString(),solved.ToString(),marks.ToString(),fast.ToString(),medium.ToString(),deep.ToString(),(engine.trials-beginLP).ToString(),(engine.invalid-beginBad).ToString(),limit.ToString(),salt.ToString()}));
                MoveOutput(pref+".done.tmp",pref+".done");
                if((start/BlockRows)%16==0||solved!=n)Console.WriteLine("block {0} rows {1} solved {2} elapsed {3:F2}s",start,n,solved,timer.Elapsed.TotalSeconds);
            }
        }
        Console.WriteLine("Finished in {0:F3} wall / {1:F3} CPU seconds",timer.Elapsed.TotalSeconds,Process.GetCurrentProcess().TotalProcessorTime.TotalSeconds);
    }
    static void MoveOutput(string src,string dst){
        if(File.Exists(dst))File.Replace(src,dst,null);else File.Move(src,dst);
    }
}
