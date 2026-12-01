using System;
using System.IO;

partial class SharedSolver {
    static void Main(string[] args) {
        int rounds=int.Parse(args[3]);
        uint salt=uint.Parse(args[4]);
        var engine=new Engine();
        int accepted=0,count=0;
        using(var reader=new BinaryReader(File.OpenRead(args[0])))
        using(var coord=new StreamWriter(args[1],false))
        using(var pending=new BinaryWriter(File.Create(args[2]))) {
            if(reader.BaseStream.Length%26!=0)throw new InvalidDataException("Partial signed record");
            while(reader.BaseStream.Position<reader.BaseStream.Length){
                byte[] key=reader.ReadBytes(26);var word=new char[120];uint seed=salt;
                for(int i=0;i<24;i++){
                    if(key[i]>=243)throw new InvalidDataException("Bad bracket encoding");
                    int b=key[i];
                    for(int j=4;j>=0;j--){word[i*5+j]="-0+"[b%3];b/=3;}
                    unchecked{seed=(seed^key[i])*16777619;}
                }
                if(engine.Find(new string(word),rounds,seed)){
                    var fields=new long[30];
                    for(int i=0;i<10;i++)for(int j=0;j<3;j++)fields[3*i+j]=engine.pts[i,j];
                    coord.WriteLine(String.Join(" ",fields));accepted++;
                }else{coord.WriteLine("?");pending.Write(key);}
                count++;
            }
        }
        Console.WriteLine("Signed witnesses {0}/{1}; LPs {2}",accepted,count,engine.trials);
    }
}
