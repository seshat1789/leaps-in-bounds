using System;
using System.IO;
using System.Collections.Generic;
class Words{
    static void Main(string[] args){
        var c=new FourCanonical(args[0]);Directory.CreateDirectory(args[2]);
        var outs=new Dictionary<string,BinaryWriter>();var seen=new Dictionary<string,HashSet<string>>();
        foreach(var s in c.shapes){outs[s.id]=new BinaryWriter(File.Create(Path.Combine(args[2],s.id+".bin")));seen[s.id]=new HashSet<string>();}
        foreach(string row in File.ReadLines(args[1])){
            var cols=row.Split(' ');string id=cols[0],word=cols[2];int marks=int.Parse(cols[1]);byte[] buf=new byte[120],outp=new byte[17];
            var flats=new List<int>();for(int i=0;i<120;i++){buf[i]=(byte)(word[i]=='-'?1:0);if(word[i]=='0')flats.Add(FourCanonical.masks[i]);}
            if(flats.Count!=4)throw new Exception("Incidence");
            var plan=c.Layout(flats.ToArray());if(plan.shape.id!=id)throw new Exception("Shape");
            c.Canon(plan,buf,false,outp);if(marks>=0&&outp[15]!=marks)throw new Exception("Mark count");
            if(!seen[id].Add(Convert.ToBase64String(outp)))throw new Exception("Duplicate projective class");
            outs[id].Write(outp);
        }
        foreach(var o in outs)o.Value.Close();
    }
}
