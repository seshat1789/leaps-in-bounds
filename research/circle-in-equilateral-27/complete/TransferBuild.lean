import LeapsInBounds.Proofs.Packing27.Symmetry
import Lean

namespace K27.TransferBuild

open Lean

private def ix (r : ℕ) : Fin 6 := ⟨r % 6, Nat.mod_lt _ (by decide)⟩

private def carriesDecision (r : Fin 6) (s t : ℕ) : Decidable (Carries r s t) := by
  unfold Carries
  infer_instance

/-- Every generated proof supplies reflexivity at true. The kernel checks the
source bound and all six table chunks in reducing the expected Boolean. -/
private theorem checkedTransport (r s t : ℕ) (h : Blocked s)
    (ok : (decide (s < 2^36) &&
      @decide (Carries (ix r) s t) (carriesDecision (ix r) s t)) = true) :
    Blocked t := by
  have gates : s < 2^36 ∧ Carries (ix r) s t := by simpa using ok
  exact transport (ix r) h gates.1 gates.2

/-- Read decimal target, batch, source row, source mask and permutation from
each line. The importing caller makes the source declarations available. -/
def generate (path : System.FilePath) : CoreM Unit := do
  let lines ← IO.FS.lines path
  let start ← IO.monoMsNow
  let trueRefl := mkApp2 (mkConst ``Eq.refl [.succ .zero]) (mkConst ``Bool) (mkConst ``Bool.true)
  let check := mkConst ``checkedTransport
  let blocked := mkConst ``Blocked
  let mut count := 0
  for line in lines do
    let fields := (line.trimAscii.toString.splitOn " ").filter (fun s => !s.isEmpty)
    let some [t,batch,row,s,r] := fields.mapM String.toNat?
      | throwError "{path}, line {(count+1 : Nat)}: expected five decimal natural numbers"
    if r ≥ 6 then throwError "{path}, line {(count+1 : Nat)}: expected permutation 0 through 5"
    let source := mkConst (Name.str `K27 s!"block_{batch}_{row}")
    let target := mkNatLit t
    let value := mkApp5 check (mkNatLit r) (mkNatLit s) target source trueRefl
    addDecl <| .thmDecl {
      name := Name.str `K27 s!"hit_{t}"
      levelParams := []
      type := mkApp blocked target
      value := value
    }
    count := count+1
  IO.println s!"{path}: {count} transfers in {(← IO.monoMsNow)-start}ms"

end K27.TransferBuild
