import LeapsInBounds.Proofs.Packing27.Gates
import Lean

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Direct -/

/-! Compact proof program. Each input record becomes a theorem declaration.
The kernel checks every reference, arithmetic condition, branch and support.
The input parser and this proof generator are outside the trust boundary. -/

open Lean
namespace K27.Direct

private def fields (line : String) : Array Nat :=
  ((line.trimAscii.toString.splitOn " ").map String.toNat!).toArray

private def refl (a : Expr) (x : Expr) : Expr :=
  mkApp2 (mkConst ``Eq.refl [.succ .zero]) a x

private def build (row : Array Nat) (refs : Array Expr) : IO Expr := do
  if row.size < 3 then throw (IO.userError "incomplete proof step")
  if row[0]! == 0 then
    if row.size != 3 then throw (IO.userError "long leaf")
    let d := row[2]!
    let atom (i : Nat) := mkConst (Name.str `K27 s!"a{i}")
    let mut res := atom (d >>> (64*row[1]!))
    for j in [0:row[1]!] do
      let code := (d >>> (64*(row[1]!-j-1))) &&& (2^64-1)
      res := mkApp3 (mkConst ``mix) (atom (code &&& 1023)) (mkNatLit (code >>> 10)) res
    return mkApp2 (mkConst ``finishCombo) res (refl (mkConst ``Bool) (mkConst ``Bool.true))
  if row[0]! != 1 then throw (IO.userError "unexpected proof step")
  let mut r := mkConst (Name.str `K27 s!"gate{row[1]!}")
  for i in [2:row.size] do
    let j := row[i]!
    if j >= refs.size then throw (IO.userError "invalid backward reference")
    r := mkApp r refs[j]!
  return r

def generate (path : System.FilePath) : CoreM Unit := do
  let lines ← IO.FS.lines path
  let start ← IO.monoMsNow
  let mut records := 0
  let mut n := 0
  let mut leaves := 0
  let mut generated := 0
  let mut checked := 0
  while n < lines.size do
    let header := fields lines[n]!
    if header.size != 4 then throwError "expected four header entries"
    let batch := header[0]!
    let row := header[1]!
    let mask := mkNatLit header[2]!
    let count := header[3]!
    n := n+1
    if n+count > lines.size || count == 0 then throwError "invalid body size"
    let mut refs := Array.emptyWithCapacity count
    for i in [n:n+count] do
      let parts := fields lines[i]!
      if parts[0]! == 0 then leaves := leaves+1
      if parts[0]! == 2 then
        let s := mkNatLit parts[1]!
        let r := mkNatLit parts[2]!
        let j := refs.size-1
        let subname := Name.str `K27 s!"checkpoint_{batch}_{row}_{j}"
        let subty := mkApp3 (mkConst ``Dead) (mkConst ``table) s r
        let subproof := mkApp5 (mkConst ``checkpoint) s r refs[j]!
          (refl (mkConst ``Nat) s) (refl (mkConst ``Nat) r)
        let running ← IO.monoMsNow
        addDecl <| .thmDecl {name:=subname, levelParams:=[], type:=subty, value:=subproof}
        checked := checked + ((← IO.monoMsNow)-running)
        refs := refs.set! j (mkApp3 (mkConst ``State.mk) s r (mkConst subname))
      else
        refs := refs.push (← build parts refs)
    let name := Name.str `K27 s!"block_{batch}_{row}"
    let type := mkApp (mkConst ``Blocked) mask
    let proof := mkApp4 (mkConst ``finalize) mask refs.back!
      (refl (mkConst ``Nat) mask) (refl (mkConst ``Nat) (mkNatLit 0))
    let doneBuilding ← IO.monoMsNow
    generated := (doneBuilding-start)-checked
    addDecl <| .thmDecl {name:=name, levelParams:=[], type:=type, value:=proof}
    checked := checked + ((← IO.monoMsNow)-doneBuilding)
    records := records+1
    n := n+count
  let elapsed := (← IO.monoMsNow)-start
  IO.println s!"{path} {records} theorems, {leaves} leaves in {elapsed}ms, generation {generated}ms, checking {checked}ms"

end K27.Direct
