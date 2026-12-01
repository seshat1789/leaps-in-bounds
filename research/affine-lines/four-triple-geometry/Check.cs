using System;
using System.IO;
using System.Numerics;
using System.Security.Cryptography;

class Check {
    static long Var(BinaryReader s) {
        ulong value=0; int shift=0;
        for(int i=0;i<10;i++,shift+=7) {
            byte b=s.ReadByte(); if(i==9 && (b&254)!=0)throw new FormatException("Invalid signed integer");
            value|=((ulong)(b&127))<<shift;
            if(b<128)return ((long)(value>>1)) ^ -((long)(value&1));
        }
        throw new FormatException("Invalid signed integer");
    }
    static int Det(long[,] a,int i,int j,int k) {
        long ax=a[i,0],ay=a[i,1],az=a[i,2],bx=a[j,0],by=a[j,1],bz=a[j,2],cx=a[k,0],cy=a[k,1],cz=a[k,2];
        try{checked{return Math.Sign(ax*by*cz+ay*bz*cx+az*bx*cy-az*by*cx-ay*bx*cz-ax*bz*cy);}}
        catch(OverflowException){return ((BigInteger)ax*by*cz+(BigInteger)ay*bz*cx+(BigInteger)az*bx*cy-(BigInteger)az*by*cx-(BigInteger)ay*bx*cz-(BigInteger)ax*bz*cy).Sign;}
    }
    static void Main(string[] args) {
        const int W=17;
        int[] incidence=new int[10];for(int i=0;i<10;i++)incidence[i]=Convert.ToInt32(args[2][i].ToString(),16);
        long[,] pts=new long[10,3];int good=0,bad=0;long marks=0;byte[] record=new byte[W];
        using(var input=new BinaryReader(new BufferedStream(File.OpenRead(args[0]))))
        using(var coords=new BinaryReader(new BufferedStream(File.OpenRead(Path.Combine(args[1],"coords.bin")))))
        using(var hard=new BinaryReader(new BufferedStream(File.OpenRead(Path.Combine(args[1],"hard.bin")))))
        using(var hash=SHA256.Create()){
            int n;
            while((n=input.Read(record,0,W))!=0) {
                if(n!=W)throw new EndOfStreamException();
                switch(coords.ReadByte()){
                case 0:
                    for(int i=0;i<W;i++)if(hard.ReadByte()!=record[i])throw new Exception("Unresolved order");
                    bad++;continue;
                case 1:break;
                default:throw new FormatException("Coordinate tag");
                }
                for(int i=0;i<10;i++)for(int j=0;j<3;j++)pts[i,j]=Var(coords);
                int t=0;
                for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                    bool zero=(incidence[i]&incidence[j]&incidence[k])!=0;
                    bool positive=(record[t/8]&(128>>(t%8)))!=0;
                    if(zero&&positive || Det(pts,i,j,k)!=(zero?0:positive?1:-1))throw new Exception("Determinant mismatch");
                }
                hash.TransformBlock(record,0,W,record,0);good++;marks+=record[15];
            }
            if(coords.BaseStream.ReadByte()!=-1||hard.BaseStream.ReadByte()!=-1)throw new Exception("Trailing bytes");
            hash.TransformFinalBlock(new byte[0],0,0);
            string digest=BitConverter.ToString(hash.Hash).Replace("-","").ToLowerInvariant();
            Console.WriteLine("{{\"exact\":{0},\"markings\":{1},\"unresolved\":{2},\"acceptedKeySha256\":\"{3}\"}}",good,marks,bad,digest);
        }
    }
}
