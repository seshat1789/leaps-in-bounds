using System;
using System.IO;
using System.Numerics;

class CheckCoordinates
{
    static long ReadCoordinate(BinaryReader src){
        ulong v=0;
        for(int shift=0;shift<64;shift+=7){
            int b=src.ReadByte();
            if(shift==63 && (b&126)!=0)throw new InvalidDataException("Oversize coordinate");
            v|=(ulong)(b&127)<<shift;
            if(b<128)return ((long)(v>>1))^-(long)(v&1);
        }
        throw new InvalidDataException("Unterminated coordinate");
    }

    static int Det(long[,] m,int i,int j,int k){
        long a=m[i,0],b=m[i,1],c=m[i,2],d=m[j,0],e=m[j,1],f=m[j,2],g=m[k,0],h=m[k,1],v=m[k,2];
        try{checked{return Math.Sign(a*e*v+d*h*c+g*b*f-g*e*c-d*b*v-a*h*f);}}
        catch(OverflowException){return ((BigInteger)a*e*v+(BigInteger)d*h*c+(BigInteger)g*b*f-(BigInteger)g*e*c-(BigInteger)d*b*v-(BigInteger)a*h*f).Sign;}
    }

    public static void Main(string[] args){
        var catalog=File.ReadAllLines(args[0]);long[,] m=new long[10,3];
        long solved=0,unresolved=0,solvedMarks=0,missedMarks=0;
        using(var rec=new BinaryReader(File.OpenRead(args[1])))
        using(var wit=new BinaryReader(File.OpenRead(args[2])))
        using(var missing=new BinaryReader(File.OpenRead(args[3]))){
            while(rec.BaseStream.Position<rec.BaseStream.Length){
                byte[] record=rec.ReadBytes(22);
                if(record.Length!=22)throw new InvalidDataException("Incomplete case");
                int idx=BitConverter.ToInt32(record,0),marks=record[20];
                byte flag=wit.ReadByte();
                if(flag==0){
                    unresolved++;missedMarks+=marks;
                    foreach(byte b in record)if(missing.ReadByte()!=b)throw new InvalidDataException("Wrong complementary case");
                    continue;
                }
                if(flag!=1)throw new InvalidDataException("Unknown tag");
                var word=catalog[idx];
                ulong z=BitConverter.ToUInt64(record,4),p=BitConverter.ToUInt64(record,12);
                for(int i=0;i<10;i++)for(int col=0;col<3;col++)m[i,col]=ReadCoordinate(wit);
                int t=0;
                for(int k=2;k<10;k++)for(int j=1;j<k;j++)for(int i=0;i<j;i++,t++){
                    int target;
                    if(t<84){target=word[t]=='+'?1:word[t]=='-'?-1:0;}
                    else {ulong bit=1UL<<(t-84);target=(z&bit)!=0?0:(p&bit)!=0?1:-1;}
                    if(Det(m,i,j,k)!=target)throw new InvalidDataException("Signed determinant failed");
                }
                solved++;solvedMarks+=marks;
            }
            if(wit.BaseStream.Position!=wit.BaseStream.Length||missing.BaseStream.Position!=missing.BaseStream.Length)
                throw new InvalidDataException("Unexpected trailing cases");
        }
        Console.WriteLine("Exact determinant checks {0}; projective solved {1} pending {2}; marked solved {3} pending {4}",
                          120*solved,solved,unresolved,solvedMarks,missedMarks);
    }
}
