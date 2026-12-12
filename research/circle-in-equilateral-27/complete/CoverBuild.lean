import LeapsInBounds.Proofs.Packing27.Logic
import Lean

/-! Read postorder coverage records with their original zero-based indices.
The generator selects constants and assembles applications. The kernel checks
the mask arithmetic, child states, witness theorems and final result types. -/

open Lean
namespace K27.CoverBuild
open K27.Partition

-- These constructors keep generated conjunction types out of the input.
private theorem noWitness (p : ℕ) : Witnesses p [] := True.intro

private theorem addWitness (p s : ℕ) (ss : List ℕ) (hit : Blocked s)
    (disj : p &&& s = 0) (tail : Witnesses p ss) : Witnesses p (s :: ss) :=
  ⟨hit, disj, tail⟩

private theorem noBranch (p a k : ℕ) : Branches p a k [] := True.intro

private theorem addBranch (p a k j : ℕ) (js : List ℕ)
    (child : Lost (p ||| 2^j) (clear a j) k) (tail : Branches p (clear a j) k js) :
    Branches p a k (j :: js) := ⟨child,tail⟩

private def natNil : Expr := mkApp (mkConst ``List.nil [.zero]) (mkConst ``Nat)

private def natCons (i : Nat) (xs : Expr) : Expr :=
  mkApp3 (mkConst ``List.cons [.zero]) (mkConst ``Nat) (mkNatLit i) xs

private def eqNat (i : Nat) : Expr :=
  mkApp2 (mkConst ``Eq.refl [.succ .zero]) (mkConst ``Nat) (mkNatLit i)

private def nodeName (i : Nat) : Name := Name.str `K27 s!"lost_{i}"
private def hitProof (s : Nat) : Expr := mkConst (Name.str `K27 s!"hit_{s}")

private def parse (line : String) : CoreM (Array Nat) := do
  let mut result := #[]
  let clean := line.map fun c => if c.isWhitespace then ' ' else c
  for field in clean.splitOn " " do
    unless field.isEmpty do
      let some n := field.toNat? | throwError "expected a decimal natural, got {field}"
      result := result.push n
  return result

private def validate (r : Array Nat) : CoreM Unit := do
  if r.size < 6 then throwError "short coverage record"
  match r[1]! with
  | 0 => if r.size != 6 then throwError "malformed missed record {r[0]!}"
  | 2 =>
    if r[4]! == 0 || (r.size - 6) % 2 != 0 then throwError "malformed split {r[0]!}"
    for z in [0:(r.size-6)/2] do
      if r[6+2*z]! >= 36 || r[7+2*z]! >= r[0]! then
        throwError "invalid cell or nonbackward child in {r[0]!}"
  | 3 => if r[4]! != 1 then throwError "one-hole terminal {r[0]!} has wrong cardinality"
  | t => throwError "unsupported coverage tag {t}, record {r[0]!}"

private structure Piece where
  term : Expr
  nodes : Nat
  deriving Inhabited

private def build (r : Array Nat) (localProofs : Std.HashMap Nat Piece) : CoreM Piece := do
  let p := r[2]!
  let a := r[3]!
  let k := r[4]!
  let s := r[5]!
  let P := mkNatLit p
  let A := mkNatLit a
  let S := mkNatLit s
  let zeroEq := eqNat 0
  if r[1]! == 0 then
    return ⟨mkAppN (mkConst ``Partition.missed)
      #[P,A,mkNatLit k,S,hitProof s,zeroEq,zeroEq], 1⟩
  if r[1]! == 3 then
    let mut ss := natNil
    let mut cert := mkApp (mkConst ``noWitness) P
    for z in [0:r.size-5] do
      let mask := r[r.size-1-z]!
      cert := mkAppN (mkConst ``addWitness) #[P,mkNatLit mask,ss,hitProof mask,zeroEq,cert]
      ss := natCons mask ss
    return ⟨mkAppN (mkConst ``Partition.one) #[P,A,ss,cert,zeroEq],1⟩
  let n := (r.size-6)/2
  let K := mkNatLit (k-1)
  let mut avail := a
  let mut starts := Array.emptyWithCapacity n
  for z in [0:n] do
    starts := starts.push avail
    let bit := 1 <<< r[6+2*z]!
    avail := avail ^^^ (avail &&& bit)
  let mut js := natNil
  let mut cert := mkApp3 (mkConst ``noBranch) P (mkNatLit avail) K
  let mut weight := 1
  for z in [0:n] do
    let rev := n-1-z
    let j := r[6+2*rev]!
    let childId := r[7+2*rev]!
    let child := localProofs.getD childId ⟨mkConst (nodeName childId),0⟩
    cert := mkAppN (mkConst ``addBranch)
      #[P,mkNatLit starts[rev]!,K,mkNatLit j,js,child.term,cert]
    js := natCons j js
    weight := weight + child.nodes
  return ⟨mkAppN (mkConst ``Partition.node)
    #[P,A,K,S,js,hitProof s,zeroEq,eqNat (a &&& s),cert],weight⟩

private def publishNode (r : Array Nat) (proof : Expr) : CoreM Unit := do
  let ty := mkApp3 (mkConst ``Partition.Lost) (mkNatLit r[2]!) (mkNatLit r[3]!) (mkNatLit r[4]!)
  addDecl <| .thmDecl {name := nodeName r[0]!, levelParams := [], type := ty, value := proof}

/-- Every input record becomes its own opaque theorem. Children in an earlier
    file are read by name, just like children from an earlier input line. -/
def generate (path : System.FilePath) : CoreM Unit := do
  let lines ← IO.FS.lines path
  let start ← IO.monoMsNow
  let mut count := 0
  for line in lines do
    let r ← parse line
    unless r.isEmpty do
      validate r
      let proof ← build r {}
      publishNode r proof.term
      count := count+1
  IO.println s!"{path}: {count} named coverage nodes, {(← IO.monoMsNow)-start}ms"

/-- Compact mode for a shard. Always export its final row plus the requested
    original indices. Name shared children and subtrees at least `checkpoint`
    nodes large. Other single-use internal proofs are inlined and released.
    All children needed by a later shard must be exported by the producing
    shard (or already exist in its imports). -/
def generateChunk (path : System.FilePath) (exports : Array Nat := #[])
    (checkpoint : Nat := 128) : CoreM Unit := do
  let lines ← IO.FS.lines path
  let start ← IO.monoMsNow
  let mut uses : Std.HashMap Nat Nat := {}
  let mut seen : Std.HashSet Nat := {}
  let mut requested : Std.HashSet Nat := {}
  for i in exports do requested := requested.insert i
  let mut lastId := 0
  for line in lines do
    let r ← parse line
    unless r.isEmpty do
      validate r
      lastId := r[0]!
      if seen.contains lastId then throwError "duplicate coverage record {lastId}"
      seen := seen.insert lastId
      if r[1]! == 2 then
        for z in [0:(r.size-6)/2] do
          let child := r[7+2*z]!
          uses := uses.insert child (uses.getD child 0 + 1)
  let mut localProofs : Std.HashMap Nat Piece := {}
  let mut named := 0
  let mut count := 0
  for line in lines do
    let r ← parse line
    unless r.isEmpty do
      let id := r[0]!
      let proof ← build r localProofs
      if r[1]! == 2 then
        for z in [0:(r.size-6)/2] do
          localProofs := localProofs.erase r[7+2*z]!
      if id == lastId || requested.contains id || uses.getD id 0 != 1 ||
          proof.nodes >= checkpoint then
        publishNode r proof.term
        requested := requested.erase id
        named := named+1
      else
        localProofs := localProofs.insert id proof
      count := count+1
  unless requested.isEmpty do throwError "a requested coverage export was absent from the shard"
  IO.println s!"{path}: {count} coverage nodes, {named} named, {(← IO.monoMsNow)-start}ms"

end K27.CoverBuild
