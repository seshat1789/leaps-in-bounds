"""Replay the eight- and nine-pseudoline census with Python 3.9+ and Node.js."""
import argparse
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.request import Request, urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCES = {
    "eight": ("om8.html", "https://finschi.com/math/om/?p=catom&rank=3&card=8"),
    "positive": ("r_n9r3.zip", "https://web.archive.org/web/20110722081745id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/r_n9r3.zip"),
    "negative": ("n_n9r6.zip", "https://web.archive.org/web/20110722081730id_/http://www-imai.is.s.u-tokyo.ac.jp/~hmiyata/oriented_matroids/n_n9r6.zip"),
}
ZIP_SHA = {
    "positive": "297f985ff0c07d5363e67881a123b4efd0a0887ee1817d102ffbe35883ddd139",
    "negative": "a92e762f744211f4046184ce1087c54c415565fdd2087f67724bb04465375ce7",
}
PARENTS = {
    "eight": (4890,"b9a6bc751bb94d6db41b89b23b16c4b2ccdb00ccc689541152179d11a8a0a929"),
    "positive": (460779,"57e9e3b57c604bfd4bdf634c96abfd973e44cc35231192b9e847f7e71d1c2fbd"),
    "negative": (274,"5a09b12d4634abaf9fe50cbbf530e6d9fb444021dc8beb41a51e201bfa87ba5b"),
}
RAW_SHA = {
    "eight":"fdfc50c588a9af8633cfa93b3e42df38f29c9c69e0c26a657e1da8b0ba22ff60",
    "positive":"c2f0ff79c08ba162723d7d3a9f923270ee87ce6b6b5df60415cd5d4511ce0256",
    "negative":"0601f9c53ad4ee39a94834c9d8845ec436f45d85cdc4684dc3af04402da72d77",
}
TRIPLES=[m for m in range(512) if bin(m).count("1")==3]
FLIP=bytes.maketrans(b"+-",b"-+")
EXPECTED={
    "eight": (4329162,47490,194224,8878),
    "positive": (954119998,3186569,4147811,73119),
    "negative": (365722,622,23699,412),
}


def dual(row):
    # The complement reverses colex order. Multiply by the shuffle sign of
    # (three sorted labels, their sorted complement) in the ground-set order.
    result=bytearray()
    for mask, sign in zip(TRIPLES,reversed(row)):
        swaps=sum(i for i in range(9) if mask & (1<<i))-3
        result.append(FLIP[sign] if swaps%2 else sign)
    return bytes(result)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def acquire(case, supplied, cache):
    name,url=SOURCES[case]
    path=supplied or cache/name
    if not path.exists():
        if supplied:
            raise FileNotFoundError(path)
        print(f"Downloading {name}",flush=True)
        request=Request(url,headers={"User-Agent":"pseudoline-census-replay/1.0"})
        with urlopen(request,timeout=120) as response:
            payload=response.read()
        if case in ZIP_SHA and sha256(payload).hexdigest()!=ZIP_SHA[case]:
            raise ValueError(f"Unexpected download for {name}")
        path.write_bytes(payload)
    if case in ZIP_SHA and digest(path)!=ZIP_SHA[case]:
        raise ValueError(f"Unexpected archive checksum for {path}")
    if case=="eight":
        page=html.unescape(path.read_text(encoding="utf-8"))
        records=re.findall(r"IC\(8,3,\s*(\d+)\)\s*=\s*([+0-]{56})(?=\s*<)",page)
        if [int(i) for i,_ in records]!=list(range(1,4891)):
            raise ValueError("Incomplete eight-element catalogue")
        rows=[s.encode("ascii") for _,s in records]
    else:
        with ZipFile(path) as archive:
            rows=archive.read(name.replace(".zip",".txt")).splitlines()
        if case=="negative":
            rows=[dual(r) for r in rows]
    count,expected=PARENTS[case]
    data=b"\n".join(rows)+b"\n"
    if len(rows)!=count or sha256(data).hexdigest()!=expected:
        raise ValueError(f"Parent records disagree for {case}")
    parents=cache/f"{case}-parents.txt"
    parents.write_bytes(data)
    return parents


def replay_case(case,supplied,cache,node):
    size="8" if case=="eight" else "9"
    parents=acquire(case,supplied,cache)
    raw=cache/f"{case}-raw.txt"
    if not raw.exists() or digest(raw)!=RAW_SHA[case]:
        temporary=raw.with_suffix(".partial")
        subprocess.run([node,HERE/"extensions.cjs",size,parents,temporary],check=True)
        if digest(temporary)!=RAW_SHA[case]:
            raise ValueError(f"Raw suffix count mismatch: {temporary}")
        temporary.replace(raw)
    actions=cache/f"{case}-actions.txt"
    orbit=cache/f"{case}-symmetric.txt"
    subprocess.run([node,HERE/"actions.cjs",size,parents,actions],check=True)
    subprocess.run([node,HERE/"extensions.cjs",size,parents,orbit,actions],check=True)
    corrections={}
    for line in orbit.read_text().splitlines():
        i,order,lifts,all_raw,uniform_raw,all_orbits,uniform_orbits=map(int,line.split())
        if i in corrections or lifts<order or all_orbits>all_raw or uniform_orbits>uniform_raw:
            raise ValueError("Invalid group correction")
        corrections[i]=(all_raw,uniform_raw,all_orbits,uniform_orbits)
    all_total=uniform_total=all_reduction=uniform_reduction=0
    count=0
    with raw.open() as stream:
        for i,line in enumerate(stream):
            row,a,u=map(int,line.split())
            if i!=row:raise ValueError("Missing or repeated raw row")
            count+=1
            all_total+=a
            uniform_total+=u
            if i in corrections:
                aa,uu,ao,uo=corrections.pop(i)
                if (a,u)!=(aa,uu):raise ValueError(f"Raw subtotal mismatch at row {i}")
                all_reduction+=a-ao
                uniform_reduction+=u-uo
    result=(all_total,uniform_total,all_reduction,uniform_reduction)
    if corrections or count!=PARENTS[case][0] or result!=EXPECTED[case]:
        raise ValueError(f"Unexpected census for {case}: {result}")
    return dict(parents=count,raw=all_total,rawUniform=uniform_total,
                correction=all_reduction,correctionUniform=uniform_reduction,
                marked=all_total-all_reduction,markedUniform=uniform_total-uniform_reduction,
                rawSHA256=digest(raw),actionsSHA256=digest(actions),symmetricSHA256=digest(orbit))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--eight",type=Path,help="local Finschi HTML catalogue")
    parser.add_argument("--positive",type=Path,help="local FMM r_n9r3.zip")
    parser.add_argument("--negative",type=Path,help="local FMM n_n9r6.zip")
    parser.add_argument("--control-only",action="store_true",help="run only the eight-line control")
    args=parser.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    node=shutil.which("node")
    if not node:raise RuntimeError("Node.js is required")
    result={}
    cases=["eight"] if args.control_only else list(SOURCES)
    for case in cases:
        result[case]=replay_case(case,getattr(args,case),args.cache,node)
    # One central arrangement has rank-two deletion. The all-parallel
    # arrangement has rank two itself. Neither is in general position.
    result["affineEight"]={"total":result["eight"]["marked"]+2,"uniform":result["eight"]["markedUniform"]}
    if not args.control_only:
        result["affineNine"]={"total":sum(result[k]["marked"] for k in ("positive","negative"))+2,
                              "uniform":sum(result[k]["markedUniform"] for k in ("positive","negative"))}
    print(json.dumps(result,indent=2))
    (args.cache/"census.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    main()
