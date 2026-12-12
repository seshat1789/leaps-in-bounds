import LeapsInBounds.Proofs.Packing27.Geometry

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Weighted -/

namespace K27

def Holds (x : ℕ → ℝ) (tab : ℕ → ℕ) (s : ℕ) : Prop :=
  ∀ j, s.testBit j = true → Good x (tab j)

def rowId (d : ℕ) : ℕ := d &&& 1023

/-- The first n limbs store a row index and a multiplier minus one.
The final row has coefficient one. -/
def foldSum (tab : ℕ → ℕ) : ℕ → ℕ → ℕ
  | 0, d => tab (rowId d)
  | n+1, d =>
    let a := d &&& (2^64-1)
    ((a >>> 10)+1) * (tab (rowId d)) + foldSum tab n (d >>> 64)

def uses : ℕ → ℕ → ℕ
  | 0, d => 1 <<< (rowId d)
  | n+1, d => (1 <<< (rowId d)) ||| uses n (d >>> 64)

private theorem ownBit (j : ℕ) : ((1 : ℕ) <<< j).testBit j = true := by
  simp [Nat.testBit_shiftLeft]

theorem foldSum_good (tab : ℕ → ℕ) (n d : ℕ) {x : ℕ → ℝ} (h : Holds x tab (uses n d)) :
    Good x (foldSum tab n d) := by
  induction n generalizing d with
  | zero => exact h (rowId d) (ownBit _)
  | succ n ih =>
    apply acc
    · apply h (rowId d)
      simp only [uses,Nat.testBit_or,ownBit,Bool.true_or]
    · apply ih
      intro j hj
      apply h j
      simp only [uses,Nat.testBit_or,hj,Bool.or_true]

theorem leaf_sound (tab : ℕ → ℕ) (n d : ℕ) (ok : reject (foldSum tab n d) = true)
    {x : ℕ → ℝ} (v : Valid x) (h : Holds x tab (uses n d)) : False :=
  close v (foldSum_good tab n d h) ok

end K27

/-! ## Resolve -/

namespace K27

def Live (m : Model) (s : ℕ) : Prop :=
  ∀ j, s.testBit j = true → j ∉ m.absent

def Dead (tab : ℕ → ℕ) (s r : ℕ) : Prop :=
  ∀ m : Model, Live m s → Holds m.x tab r → False

def Rule1 (tab : ℕ → ℕ) (S i : ℕ) : Prop :=
  ∀ m : Model, Live m S → Good m.x (tab i)

def Rule2 (tab : ℕ → ℕ) (S i j : ℕ) : Prop :=
  ∀ m : Model, Live m S → Good m.x (tab i) ∨ Good m.x (tab j)

def Rule4 (tab : ℕ → ℕ) (S i j k l : ℕ) : Prop :=
  ∀ m : Model, Live m S →
    Good m.x (tab i) ∨ Good m.x (tab j) ∨ Good m.x (tab k) ∨ Good m.x (tab l)

def clear (r i : ℕ) : ℕ := r ^^^ (r &&& (1 <<< i))

theorem deadLeaf (tab : ℕ → ℕ) (n d : ℕ) (ok : reject (foldSum tab n d) = true) :
    Dead tab 0 (uses n d) :=
  fun m _ h => leaf_sound tab n d ok m.valid h

private theorem restrictOr {P : ℕ → Prop} {a b : ℕ}
    (h : ∀ j, (a ||| b).testBit j = true → P j) :
    (∀ j, a.testBit j = true → P j) ∧ (∀ j, b.testBit j = true → P j) := by
  constructor <;> intro j hj <;> apply h j <;> simp [Nat.testBit_or, hj]

private theorem restore {x : ℕ → ℝ} {tab : ℕ → ℕ} {u i : ℕ}
    (survives : Holds x tab (clear u i)) (arm : Good x (tab i)) : Holds x tab u := by
  intro j hj
  by_cases eq : i = j
  · simpa only [eq] using arm
  · apply survives j
    simp [clear, Nat.testBit_xor, Nat.testBit_and, Nat.shiftLeft_eq,
      eq, hj]

theorem resolve1 {tab : ℕ → ℕ} {S i A u : ℕ}
    (rule : Rule1 tab S i) (child : Dead tab A u) :
    Dead tab (S ||| A) (clear u i) := by
  intro m live residual
  obtain ⟨ls, la⟩ := restrictOr live
  exact child m la (restore residual (rule m ls))

theorem resolve2 {tab : ℕ → ℕ} {S i j A B u v : ℕ}
    (rule : Rule2 tab S i j) (left : Dead tab A u) (right : Dead tab B v) :
    Dead tab (S ||| A ||| B) (clear u i ||| clear v j) := by
  intro m live residual
  obtain ⟨lsa, lb⟩ := restrictOr live
  obtain ⟨ls, la⟩ := restrictOr lsa
  obtain ⟨hu, hv⟩ := restrictOr residual
  rcases rule m ls with arm | arm
  · exact left m la (restore hu arm)
  · exact right m lb (restore hv arm)

theorem resolve4 {tab : ℕ → ℕ} {S i j k l A B C D u v w z : ℕ}
    (rule : Rule4 tab S i j k l) (childI : Dead tab A u) (childJ : Dead tab B v)
    (childK : Dead tab C w) (childL : Dead tab D z) :
    Dead tab (S ||| A ||| B ||| C ||| D)
      (clear u i ||| clear v j ||| clear w k ||| clear z l) := by
  intro m live residual
  obtain ⟨lsabc, ld⟩ := restrictOr live
  obtain ⟨lsab, lc⟩ := restrictOr lsabc
  obtain ⟨lsa, lb⟩ := restrictOr lsab
  obtain ⟨ls, la⟩ := restrictOr lsa
  obtain ⟨huvw, hz⟩ := restrictOr residual
  obtain ⟨huv, hw⟩ := restrictOr huvw
  obtain ⟨hu, hv⟩ := restrictOr huv
  rcases rule m ls with arm | arm | arm | arm
  · exact childI m la (restore hu arm)
  · exact childJ m lb (restore hv arm)
  · exact childK m lc (restore hw arm)
  · exact childL m ld (restore hz arm)

def Blocked (s : ℕ) : Prop := ∀ m : Model, Live m s → False

theorem done {tab : ℕ → ℕ} {s : ℕ} (h : Dead tab s 0) : Blocked s := by
  intro m live
  apply h m live
  intro j hj
  simp at hj

end K27

/-! ## Partition -/

namespace K27.Partition

/-- R is exactly the still-unselected part of the omissions. The field
    available permits A to contain extra cells which will never be selected. -/
structure Fits (m : Model) (p a : ℕ) (R : Finset ℕ) : Prop where
  known : ∀ i, p.testBit i = true → i ∈ m.absent
  missing : R ⊆ m.absent
  fresh : ∀ i ∈ R, p.testBit i = false
  available : ∀ i ∈ R, a.testBit i = true
  cover : ∀ i ∈ m.absent, p.testBit i = true ∨ i ∈ R

def Lost (p a k : ℕ) : Prop :=
  ∀ m : Model, m.absent.card = 9 → m.absent ⊆ Finset.range 36 →
    ∀ R : Finset ℕ, R.card = k → Fits m p a R → False

def listMask : List ℕ → ℕ
  | [] => 0
  | j :: js => 2^j ||| listMask js

def Branches (p a k : ℕ) : List ℕ → Prop
  | [] => True
  | j :: js => Lost (p ||| 2^j) (clear a j) k ∧ Branches p (clear a j) k js

private theorem list_bit {i : ℕ} (js : List ℕ) (h : (listMask js).testBit i = true) :
    i ∈ js := by
  induction js with
  | nil => simp [listMask] at h
  | cons j js ih =>
    by_cases eq : j = i
    · exact List.mem_cons.mpr (Or.inl eq.symm)
    · apply List.mem_cons.mpr
      apply Or.inr
      apply ih
      simpa [listMask, Nat.testBit_or, Nat.testBit_two_pow, eq] using h

private theorem clear_other {a i j : ℕ} (ne : j ≠ i) :
    (clear a j).testBit i = a.testBit i := by
  simp [clear, Nat.testBit_xor, Nat.testBit_and, Nat.shiftLeft_eq, ne]

private theorem disjoint_bit {p s : ℕ} (disj : p &&& s = 0)
    {i : ℕ} (hp : p.testBit i = true) (hs : s.testBit i = true) : False := by
  have h := congrArg (fun z : ℕ => z.testBit i) disj
  simp [Nat.testBit_and, hp, hs] at h

theorem forced {m : Model} {p a s : ℕ} {R : Finset ℕ} (f : Fits m p a R)
    (blocked : Blocked s) (disj : p &&& s = 0) : ∃ j ∈ R, s.testBit j = true := by
  by_contra neg
  apply blocked m
  intro j hs hj
  rcases f.cover j hj with known | rest
  · exact disjoint_bit disj known hs
  · exact neg ⟨j, rest, hs⟩

private theorem skip {m : Model} {p a j : ℕ} {R : Finset ℕ}
    (f : Fits m p a R) (hj : j ∉ R) : Fits m p (clear a j) R := by
  refine ⟨f.known, f.missing, f.fresh, ?_, f.cover⟩
  intro i hi
  have ne : j ≠ i := fun eq => hj (eq.symm ▸ hi)
  rw [clear_other ne]
  exact f.available i hi

private theorem takeCell {m : Model} {p a j : ℕ} {R : Finset ℕ}
    (f : Fits m p a R) (hj : j ∈ R) : Fits m (p ||| 2^j) (clear a j) (R.erase j) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro i hi
    by_cases eq : j = i
    · exact eq ▸ f.missing hj
    · apply f.known i
      simpa [Nat.testBit_or, Nat.testBit_two_pow, eq] using hi
  · intro i hi
    exact f.missing (Finset.mem_erase.mp hi).2
  · intro i hi
    obtain ⟨ne, mem⟩ := Finset.mem_erase.mp hi
    simp [Nat.testBit_or, ne.symm, f.fresh i mem]
  · intro i hi
    obtain ⟨ne, mem⟩ := Finset.mem_erase.mp hi
    rw [clear_other ne.symm]
    exact f.available i mem
  · intro i hi
    by_cases eq : j = i
    · left
      simp [Nat.testBit_or, eq]
    · rcases f.cover i hi with old | rest
      · exact Or.inl (by simp [Nat.testBit_or, old])
      · exact Or.inr (Finset.mem_erase.mpr ⟨Ne.symm eq,rest⟩)

private theorem firstHit {m : Model} (hm : m.absent.card = 9)
    (bounded : m.absent ⊆ Finset.range 36) {p a k : ℕ} {R : Finset ℕ}
    (hcard : R.card = k+1) (f : Fits m p a R) (js : List ℕ)
    (children : Branches p a k js) (hit : ∃ i ∈ R, i ∈ js) : False := by
  induction js generalizing a with
  | nil => simp at hit
  | cons j js ih =>
    by_cases hj : j ∈ R
    · apply children.1 m hm bounded (R.erase j) _ (takeCell f hj)
      rw [Finset.card_erase_of_mem hj, hcard]
      omega
    · apply ih (skip f hj) children.2
      obtain ⟨i,hir,his⟩ := hit
      rcases List.mem_cons.mp his with rfl | tail
      · exact False.elim (hj hir)
      · exact ⟨i,hir,tail⟩

/-- The list may use any order. Each later branch excludes earlier cells.
    All the available bits of the chosen support must appear in the list. -/
theorem node {p a k s : ℕ} {js : List ℕ} (blocked : Blocked s) (pDisj : p &&& s = 0)
    (listCovers : (a &&& s) &&& listMask js = a &&& s)
    (children : Branches p a k js) : Lost p a (k+1) := by
  intro m hm bounded R hcard f
  obtain ⟨i, hi, hs⟩ := forced f blocked pDisj
  have ha := f.available i hi
  have he := congrArg (fun z : ℕ => z.testBit i) listCovers
  have hl : (listMask js).testBit i = true := by simpa [Nat.testBit_and,ha,hs] using he
  exact firstHit hm bounded hcard f js children ⟨i,hi,list_bit js hl⟩

theorem missed {p a k s : ℕ} (blocked : Blocked s) (pDisj : p &&& s = 0)
    (aDisj : a &&& s = 0) : Lost p a k := by
  intro m _ _ R _ f
  obtain ⟨i, hi, hs⟩ := forced f blocked pDisj
  exact disjoint_bit aDisj (f.available i hi) hs

theorem zero {p a s : ℕ} (blocked : Blocked s) (pDisj : p &&& s = 0) : Lost p a 0 := by
  intro m _ _ R hcard f
  obtain ⟨i,hi,_⟩ := forced f blocked pDisj
  have none : R = ∅ := Finset.card_eq_zero.mp hcard
  simp [none] at hi

theorem noRoom {p a k : ℕ}
    (small : ((Finset.range 36).filter (fun i => a.testBit i = true)).card < k) : Lost p a k := by
  intro m _ bounded R hcard f
  have sub : R ⊆ (Finset.range 36).filter (fun i => a.testBit i = true) :=
    fun i hi => Finset.mem_filter.mpr ⟨bounded (f.missing hi), f.available i hi⟩
  have := Finset.card_le_card sub
  omega

theorem root (h : Lost 0 (2^36 - 1) 9) :
    ∀ m : Model, m.absent.card = 9 → m.absent ⊆ Finset.range 36 → False := by
  intro m hm bounded
  apply h m hm bounded m.absent hm
  refine ⟨?_, fun _ hi => hi, ?_, ?_, fun _ hi => Or.inr hi⟩
  · intro i hi
    simp at hi
  · intro i _
    simp
  · intro i hi
    have allBits : ∀ j : Fin 36, (2^36-1 : ℕ).testBit j.val = true := by decide +kernel
    exact allBits ⟨i, Finset.mem_range.mp (bounded hi)⟩

end K27.Partition

/-! ## Terminal -/

namespace K27.Partition

/-- For each terminal witness, provide its blocked theorem and one closed
    numeric equation checking disjointness from the known omissions. -/
def Witnesses (p : ℕ) : List ℕ → Prop
  | [] => True
  | s :: ss => Blocked s ∧ p &&& s = 0 ∧ Witnesses p ss

private theorem witness_hit {m : Model} {p a s : ℕ} {R : Finset ℕ}
    (f : Fits m p a R) {ss : List ℕ} (cert : Witnesses p ss) (mem : s ∈ ss) :
    ∃ j ∈ R, s.testBit j = true := by
  induction ss with
  | nil => simp at mem
  | cons h t ih =>
    rcases List.mem_cons.mp mem with rfl | tail
    · exact forced f cert.1 cert.2.1
    · exact ih cert.2.2 tail

/-- Cumulatively intersect the candidate set with selected witnesses. -/
def intersectWhen (use : ℕ → Bool) (a : ℕ) : List ℕ → ℕ
  | [] => a
  | s :: ss => intersectWhen use (if use s then a &&& s else a) ss

private theorem survives {use : ℕ → Bool} {a j : ℕ} (ha : a.testBit j = true)
    {ss : List ℕ} (hs : ∀ s ∈ ss, use s = true → s.testBit j = true) :
    (intersectWhen use a ss).testBit j = true := by
  induction ss generalizing a with
  | nil => exact ha
  | cons s ss ih =>
    unfold intersectWhen
    apply ih
    · cases e : use s with
      | false => simpa [e] using ha
      | true => simp [Nat.testBit_and, ha, hs s (by simp) e]
    · exact fun t ht htest => hs t (List.mem_cons_of_mem _ ht) htest

def oneMask (a : ℕ) (ss : List ℕ) : ℕ := intersectWhen (fun _ => true) a ss

theorem one {p a : ℕ} (ss : List ℕ) (cert : Witnesses p ss)
    (closed : oneMask a ss = 0) : Lost p a 1 := by
  intro m _ _ R card f
  obtain ⟨i,rfl⟩ := Finset.card_eq_one.mp card
  have ha := f.available i (by simp)
  have alive : (oneMask a ss).testBit i = true := by
    apply survives ha
    intro s mem _
    obtain ⟨j,hj,bit⟩ := witness_hit f cert mem
    have eq : j = i := Finset.mem_singleton.mp hj
    simpa only [eq] using bit
  simp [closed] at alive

/-- If i is the first of two remaining omissions, only the witnesses
    which i misses constrain the second omission. -/
def rowMask (i a : ℕ) (ss : List ℕ) : ℕ :=
  intersectWhen (fun s => !s.testBit i) a ss

def rowsClear (a : ℕ) (ss : List ℕ) : ℕ → Bool
  | 0 => true
  | n+1 => ((!a.testBit n) || decide (rowMask n a ss = 0)) && rowsClear a ss n

private theorem empty_row {a i n : ℕ} {ss : List ℕ} (closed : rowsClear a ss n = true)
    (hi : i < n) (ha : a.testBit i = true) : rowMask i a ss = 0 := by
  induction n with
  | zero => omega
  | succ n ih =>
    have pair : ((!a.testBit n) || decide (rowMask n a ss = 0)) = true ∧
        rowsClear a ss n = true := by simpa [rowsClear] using closed
    by_cases eq : i = n
    · subst i
      simpa [ha] using pair.1
    · exact ih pair.2 (by omega)

theorem two {p a : ℕ} (ss : List ℕ) (cert : Witnesses p ss)
    (closed : rowsClear a ss 36 = true) : Lost p a 2 := by
  intro m _ bounded R card f
  obtain ⟨i,j,_,rfl⟩ := Finset.card_eq_two.mp card
  have hi : i ∈ ({i,j} : Finset ℕ) := by simp
  have hj : j ∈ ({i,j} : Finset ℕ) := by simp
  have index : i < 36 := Finset.mem_range.mp (bounded (f.missing hi))
  have erow := empty_row closed index (f.available i hi)
  have alive : (rowMask i a ss).testBit j = true := by
    apply survives (f.available j hj)
    intro s mem missed
    obtain ⟨k,hk,bit⟩ := witness_hit f cert mem
    have cases' : k = i ∨ k = j := by simpa using hk
    rcases cases' with rfl | rfl
    · simp [bit] at missed
    · exact bit
  simp [erow] at alive

end K27.Partition

/-! ## Conclusion -/

namespace K27
open Disk27 LeapsInBounds.CircleInTriangle



/-- Every 27-label selection with a geometric realization supplies a model
whose absent set consists of the nine remaining labels. -/
theorem byPartition (h : Partition.Lost 0 (2^36 - 1) 9) :
    RadicalLowerBound 27 [(12,1),(2,3)] 1 := by
  classical
  let family := ((grid 6).toFinset.powersetCard 27).filter
    (fun A => ∀ u ∈ A, valid 6 u)
  apply lower_twenty_seven_of_cover (family := family)
  · intro A hcard hv
    refine ⟨A, Finset.mem_filter.mpr ⟨Finset.mem_powersetCard.mpr ⟨?_,hcard⟩,hv⟩,
      fun _ hu => hu⟩
    intro u hu
    exact List.mem_toFinset.mpr (mem_grid (hv u hu))
  · intro A hA p loc sep
    obtain ⟨hpow,hv⟩ := Finset.mem_filter.mp hA
    have hcard : A.card = 27 := (Finset.mem_powersetCard.mp hpow).2
    have present (i : ℕ) (hi : i < 36) (hp : i ∉ missing A) : label i ∈ A := by
      by_contra hn
      exact hp (Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hi,hn⟩)
    let m : Model := {
      absent := missing A
      points := p
      here := fun i hi li => loc (label i) (present i hi li)
      apart := fun i j hi hj li lj ne =>
        sep (label i) (present i hi li) (label j) (present j hj lj) (label_ne hi hj ne)
    }
    apply Partition.root h m (missing_card hcard hv)
    intro i hi
    exact (Finset.mem_filter.mp (show i ∈ missing A from hi)).1

end K27
