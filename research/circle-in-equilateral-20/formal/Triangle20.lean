import LeapsInBounds.Proofs.DiskCertificates
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

/-!
# Twenty unit disks in an equilateral triangle

This module proves the interface from real point locations to linear
obstructions and the finite coverage rules. The companion module
Triangle20Proof supplies the data as checked Lean terms.

Prepared by OpenAI Codex for Leaps in Bounds.
-/

/-! ## Geometry -/

namespace T20

open Disk27

abbrev Up (u : Cell) := u 0 + u 1 + u 2 = 4
abbrev Down (u : Cell) := u 0 + u 1 + u 2 = 3
abbrev Axes (a b c : Fin 3) := a ≠ b ∧ a ≠ c ∧ b ≠ c
noncomputable abbrev M (u : Cell) (x : Point) := weightsAt 5 u x

variable {u v : Cell} {x y : Point} {a b c : Fin 3}

private theorem order_sum (f : Fin 3 → ℝ) (h : Axes a b c) :
    f a + f b + f c = f 0 + f 1 + f 2 := by
  have perms : ∀ i j k : Fin 3, Axes i j k →
      (i,j,k) ∈ [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)] := by decide
  have hp := perms a b c h
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with he | he | he | he | he | he <;> cases he <;> ring

private theorem reweight (hu : valid 5 u) (hx : located 5 u x) (h : Axes a b c) :
    Weights (M u x a) (M u x b) (M u x c) := by
  obtain ⟨hn,hs⟩ := weightsAt_simplex hu hx
  rw [Fin.sum_univ_three] at hs
  exact ⟨hn a, hn b, hn c, (order_sum (M u x) h).trans hs⟩

private theorem reorder_sep (hs : separated x y) (h : Axes a b c) :
    2 < (x a-y a)^2 + (x b-y b)^2 + (x c-y c)^2 := by
  calc
    2 < (x 0-y 0)^2 + (x 1-y 1)^2 + (x 2-y 2)^2 := hs
    _ = _ := (order_sum (fun i => (x i - y i)^2) h).symm

private theorem upCoord (hu : Up u) (t : Fin 3) :
    x t = (u t : ℝ) + M u x t := by
  have e : u 0 + u 1 + u 2 + 1 = 5 := by omega
  simp only [M, weightsAt, e, ↓reduceIte]
  ring

private theorem downCoord (hu : Down u) (t : Fin 3) :
    x t = (u t : ℝ) + 1 - M u x t := by
  have e : ¬ u 0 + u 1 + u 2 + 1 = 5 := by omega
  simp only [M, weightsAt, e, ↓reduceIte]
  ring

private theorem upValid (h : Up u) : valid 5 u := Or.inl (by omega)
private theorem downValid (h : Down u) : valid 5 u := Or.inr (by omega)

private theorem duu (hu : Up u) (hv : Up v) (t : Fin 3) (z : ℤ)
    (e : (u t : ℤ) - v t = z) :
    x t - y t = (z : ℝ) + M u x t - M v y t := by
  have er : (u t : ℝ) - v t = z := by exact_mod_cast e
  linarith only [upCoord (x:=x) hu t, upCoord (x:=y) hv t, er]

private theorem ddd (hu : Down u) (hv : Down v) (t : Fin 3) (z : ℤ)
    (e : (u t : ℤ) - v t = z) :
    x t - y t = (z : ℝ) - M u x t + M v y t := by
  have er : (u t : ℝ) - v t = z := by exact_mod_cast e
  linarith only [downCoord (x:=x) hu t, downCoord (x:=y) hv t, er]

private theorem dud (hu : Up u) (hv : Down v) (t : Fin 3) (z : ℤ)
    (e : (u t : ℤ) - v t = z) :
    x t - y t = (z : ℝ) - 1 + M u x t + M v y t := by
  have er : (u t : ℝ) - v t = z := by exact_mod_cast e
  linarith only [upCoord (x:=x) hu t, downCoord (x:=y) hv t, er]

private theorem box_alt {p q : ℝ} (hp : 0 ≤ p) (hq : 0 ≤ q)
    (hs : 2 < p^2 + q^2 + (q-p)^2) : 1 < p ∨ 1 < q := by
  by_contra! hh
  rcases le_total p q with h | h
  · nlinarith only [hs,mul_nonneg hp (sub_nonneg.mpr h),
      mul_nonneg (sub_nonneg.mpr hh.2) (show 0 ≤ 1+q by linarith)]
  · nlinarith only [hs,mul_nonneg hq (sub_nonneg.mpr h),
      mul_nonneg (sub_nonneg.mpr hh.1) (show 0 ≤ 1+p by linarith)]

private theorem axis_alt (hx : located 5 u x) (hy : located 5 v y)
    (hs : separated x y) (habc : Axes a b c) (ea : u a = v a + 1) (eb : v b = u b + 1) :
    1 < x a - y a ∨ 1 < y b - x b := by
  have ha : (u a : ℝ) = v a + 1 := by exact_mod_cast ea
  have hb : (v b : ℝ) = u b + 1 := by exact_mod_cast eb
  have pa : 0 ≤ x a - y a := by linarith only [ha,(hx.1 a).1,(hy.1 a).2]
  have pb : 0 ≤ y b - x b := by linarith only [hb,(hy.1 b).1,(hx.1 b).2]
  have ec : x c - y c = (y b-x b) - (x a-y a) := by
    linarith only [order_sum x habc,order_sum y habc,hx.2,hy.2]
  have hp := reorder_sep hs habc
  rw [ec] at hp
  apply box_alt pa pb
  nlinarith only [hp]

theorem edge_rule (hx : located 5 u x) (hy : located 5 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Up u) (hv : Down v)
    (ea : u a = v a+1) (eb : u b = v b) (ec : u c = v c) :
    1 < M u x a + M v y a ∧
      (5 < 4*(M u x a + M v y a) + M u x b + M v y b ∨
       5 < 4*(M u x a + M v y a) + M u x c + M v y c) := by
  obtain ⟨ha,hb,hc,hm⟩ := reweight (upValid hu) hx habc
  obtain ⟨ha',hb',hc',hn⟩ := reweight (downValid hv) hy habc
  have hp := reorder_sep hs habc
  rw [dud (x:=x) (y:=y) hu hv a 1 (by omega), dud (x:=x) (y:=y) hu hv b 0 (by omega),
    dud (x:=x) (y:=y) hu hv c 0 (by omega)] at hp
  norm_num only [Int.cast_one, Int.cast_zero] at hp
  obtain ⟨_,_,he,hbranches⟩ := shared_edge_two_cuts
    (T:=M u x a + M v y a) (X:=1-M u x b-M v y b) (Y:=1-M u x c-M v y c)
    (by linarith only [hm,hn]) (by linarith only [ha,ha']) (by linarith only [hb,hb'])
    (by linarith only [hc,hc']) (by nlinarith only [hp])
  refine ⟨he,?_⟩
  rcases hbranches with hb | hc
  · exact Or.inl (by linarith only [hb.1])
  · exact Or.inr (by linarith only [hc.1])

theorem upright_rule (hx : located 5 u x) (hy : located 5 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Up u) (hv : Up v)
    (ea : u a = v a+1) (eb : v b = u b+1) (ec : u c = v c) :
    M u x b + M v y a < 1 ∧ (M v y a < M u x a ∨ M u x b < M v y b) := by
  have hp := reorder_sep hs habc
  have da := duu (x:=x) (y:=y) hu hv a 1 (by omega)
  have db := duu (x:=x) (y:=y) hu hv b (-1) (by omega)
  have dc := duu (x:=x) (y:=y) hu hv c 0 (by omega)
  norm_num only [Int.cast_one,Int.cast_neg,Int.cast_zero] at da db dc
  rw [da,db,dc] at hp
  refine ⟨upright_turn (reweight (upValid hu) hx habc) (reweight (upValid hv) hy habc)
      (by nlinarith only [hp]),?_⟩
  rcases axis_alt hx hy hs habc ea eb with h | h
  · exact Or.inl (by linarith only [da,h])
  · exact Or.inr (by linarith only [db,h])

theorem inverted_rule (hx : located 5 u x) (hy : located 5 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Down u) (hv : Down v)
    (ea : u a = v a+1) (eb : v b = u b+1) (ec : u c = v c) :
    M v y b + M u x a < 1 ∧ (M u x a < M v y a ∨ M v y b < M u x b) := by
  have hp := reorder_sep hs habc
  have da := ddd (x:=x) (y:=y) hu hv a 1 (by omega)
  have db := ddd (x:=x) (y:=y) hu hv b (-1) (by omega)
  have dc := ddd (x:=x) (y:=y) hu hv c 0 (by omega)
  norm_num only [Int.cast_one,Int.cast_neg,Int.cast_zero] at da db dc
  rw [da,db,dc] at hp
  have hturn := inverted_turn (reweight (downValid hu) hx habc) (reweight (downValid hv) hy habc)
    (by nlinarith only [hp])
  refine ⟨by linarith only [hturn],?_⟩
  rcases axis_alt hx hy hs habc ea eb with h | h
  · exact Or.inl (by linarith only [da,h])
  · exact Or.inr (by linarith only [db,h])

theorem vertex_rule (hx : located 5 u x) (hy : located 5 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Up u) (hv : Down v)
    (ea : u a = v a+1) (eb : u b = v b+1) (ec : v c = u c+1) :
    M u x c + M v y c < 1 := by
  have hp := reorder_sep hs habc
  rw [dud (x:=x) (y:=y) hu hv a 1 (by omega), dud (x:=x) (y:=y) hu hv b 1 (by omega),
    dud (x:=x) (y:=y) hu hv c (-1) (by omega)] at hp
  norm_num only [Int.cast_one,Int.cast_neg,Int.cast_zero] at hp
  exact vertex_turn (reweight (upValid hu) hx habc) (reweight (downValid hv) hy habc)
    (by nlinarith only [hp])

end T20

/-! ## Coverage -/

/-! Generic soundness lemmas for the side-five partial-omission certificate.
Only the low 25 bits of a support or partial mask denote board labels.
The eventual geometric caller supplies the five omitted indices as `M`. -/
namespace T20

def maskCells (p : ℕ) : Finset ℕ :=
  (Finset.range 25).filter (fun i => p.testBit i = true)

def Hit (M : Finset ℕ) (s : ℕ) : Prop :=
  ∃ j ∈ maskCells s, j ∈ M

def Impossible (M : Finset ℕ) (p : ℕ) : Prop :=
  ¬ maskCells p ⊆ M

/-- Setting one previously unknown cell to omitted. Also works if already set. -/
def extend (p j : ℕ) : ℕ := p ||| (2 ^ j)

private theorem mem_extend {p j i : ℕ} (h : i ∈ maskCells (extend p j)) :
    i ∈ maskCells p ∨ i = j := by
  have pair := Finset.mem_filter.mp h
  have bit : (p ||| 2 ^ j).testBit i = true := pair.2
  by_cases eq : i = j
  · exact Or.inr eq
  · exact Or.inl (Finset.mem_filter.mpr ⟨pair.1, by
      simpa [Nat.testBit_or, Nat.testBit_two_pow, eq, Ne.symm eq] using bit⟩)

/-- Five identified omissions exhaust the omission set. -/
theorem leaf {M : Finset ℕ} {p s : ℕ} (sizeM : M.card = 5)
    (sizeP : (maskCells p).card = 5)
    (disj : Disjoint (maskCells p) (maskCells s)) (hit : Hit M s) : Impossible M p := by
  intro sub
  have equal : maskCells p = M := Finset.eq_of_subset_of_card_le sub (by omega)
  obtain ⟨j, inS, inM⟩ := hit
  exact Finset.disjoint_left.mp disj (equal.symm ▸ inM) inS

/-- Every hit of the chosen support leads to a certified child. Child validity
    suffices even without a disjointness premise at internal nodes. -/
theorem node {M : Finset ℕ} {p s : ℕ} (hit : Hit M s)
    (children : ∀ j ∈ maskCells s, Impossible M (extend p j)) : Impossible M p := by
  intro sub
  obtain ⟨j, inS, inM⟩ := hit
  apply children j inS
  intro i hi
  rcases mem_extend hi with old | rfl
  · exact sub old
  · exact inM

/-- A list of child theorem references, in the generator's chosen order. -/
def Branches (M : Finset ℕ) (p : ℕ) : List ℕ → Prop
  | [] => True
  | j :: js => Impossible M (extend p j) ∧ Branches M p js

private theorem branch_at {M : Finset ℕ} {p j : ℕ} {js : List ℕ}
    (children : Branches M p js) (member : j ∈ js) : Impossible M (extend p j) := by
  induction js with
  | nil => simp at member
  | cons k ks ih =>
    rcases List.mem_cons.mp member with rfl | tail
    · exact children.1
    · exact ih children.2 tail

/-- Generator interface. The coverage check allows extra children, but cannot
    drop any bit of the selected support. -/
theorem node_list {M : Finset ℕ} {p s : ℕ} (js : List ℕ)
    (covers : maskCells s ⊆ js.toFinset) (hit : Hit M s)
    (children : Branches M p js) : Impossible M p := by
  apply node hit
  intro j hj
  apply branch_at children
  simpa using covers hj

theorem root {M : Finset ℕ} (h : Impossible M 0) : False := by
  apply h
  rw [show maskCells 0 = ∅ by decide]
  exact Finset.empty_subset _

-- A leaf for bits 0 through 4, confronted with a hit of the singleton bit 5.
example {M : Finset ℕ} (size : M.card = 5) (hit : Hit M 32) : Impossible M 31 :=
  leaf size (by decide) (by decide) hit

-- Partial mask 4 with two possible hits of mask 3. Child masks reduce to
-- the literals 5 and 6, so other generated theorems can be referenced directly.
example {M : Finset ℕ} (hit : Hit M 3) (a : Impossible M 5) (b : Impossible M 6) :
    Impossible M 4 :=
  node_list [0,1] (by decide) hit ⟨a, b, True.intro⟩

end T20

/-! ## Board -/

namespace T20
open Disk27

def label (i : ℕ) : Disk27.Cell :=
  (Disk27.grid 5).getD i (fun _ => 0)

def missing (A : Finset Disk27.Cell) : Finset ℕ :=
  (Finset.range 25).filter (fun i => label i ∉ A)

private theorem all_valid : ∀ i : Fin 25, valid 5 (label i.val) := by
  unfold valid
  decide +kernel

theorem label_valid {i : ℕ} (hi : i < 25) : valid 5 (label i) :=
  all_valid ⟨i, hi⟩

-- This one closed cardinality check establishes uniqueness of all indices.
private theorem index_inj : Set.InjOn label (↑(Finset.range 25) : Set ℕ) := by
  apply Finset.card_image_iff.mp
  decide +kernel

theorem label_ne {i j : ℕ} (hi : i < 25) (hj : j < 25) (hne : i ≠ j) :
    label i ≠ label j := by
  intro eq
  exact hne (index_inj (Finset.mem_range.mpr hi) (Finset.mem_range.mpr hj) eq)

private theorem index_of_valid {u : Disk27.Cell} (hu : valid 5 u) :
    ∃ i < 25, label i = u := by
  obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.mp (Disk27.mem_grid hu)
  refine ⟨i, by simpa [Disk27.grid_sizes.1] using hi, ?_⟩
  simp [label, List.getD_eq_getElem?_getD, hi]

theorem missing_card {A : Finset Disk27.Cell} (ha : A.card = 20)
    (hv : ∀ u ∈ A, valid 5 u) : (missing A).card = 5 := by
  let present := (Finset.range 25).filter (fun i => label i ∈ A)
  have image_eq : present.image label = A := by
    ext u
    constructor
    · intro hu
      obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hu
      exact (Finset.mem_filter.mp hi).2
    · intro hu
      obtain ⟨i, hi, rfl⟩ := index_of_valid (hv u hu)
      exact Finset.mem_image.mpr ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hi, hu⟩, rfl⟩
  have card_eq : (present.image label).card = present.card := by
    apply Finset.card_image_iff.mpr
    intro i hi j hj eq
    exact index_inj (Finset.mem_filter.mp hi).1 (Finset.mem_filter.mp hj).1 eq
  rw [image_eq, ha] at card_eq
  have partition := Finset.card_filter_add_card_filter_not
    (s := Finset.range 25) (fun i => label i ∈ A)
  change present.card + (missing A).card = (Finset.range 25).card at partition
  rw [Finset.card_range] at partition
  omega

theorem labels_present {A : Finset Disk27.Cell} {s : ℕ} (ok : ¬ Hit (missing A) s) :
    ∀ i ∈ maskCells s, label i ∈ A := by
  intro i hi
  by_contra absent
  exact ok ⟨i, hi, Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hi).1, absent⟩⟩

end T20

/-! ## Masses -/

namespace T20

open Disk27

def slot (i : ℕ) (t : Fin 3) : ℕ := 3*i+t.val+1

structure Model where
  absent : Finset ℕ
  points : Cell → Point
  here : ∀ i, i < 25 → i ∉ absent → located 5 (label i) (points (label i))
  apart : ∀ i j, i < 25 → j < 25 → i ∉ absent → j ∉ absent → i ≠ j →
    separated (points (label i)) (points (label j))

namespace Model

private noncomputable def mass (model : Model) (i : ℕ) (t : Fin 3) : ℝ :=
  if i ∈ model.absent then (if t = 0 then 1 else 0)
  else M (label i) (model.points (label i)) t

noncomputable def x (model : Model) : ℕ → ℝ
  | 0 => 1
  | j+1 => mass model (j/3) ⟨j%3, Nat.mod_lt _ (by decide)⟩

theorem x_zero (model : Model) : model.x 0 = 1 := rfl

private theorem slot_mass (model : Model) (i : ℕ) (t : Fin 3) :
    model.x (slot i t) = mass model i t := by
  unfold slot
  let axis : Fin 3 := ⟨(3*i+t.val)%3,Nat.mod_lt _ (by decide)⟩
  change mass model ((3*i+t.val)/3) axis = mass model i t
  have ht := t.isLt
  have hi : (3*i+t.val)/3 = i := by omega
  have he : axis = t := by
    apply Fin.ext
    change (3*i+t.val)%3 = t.val
    omega
  rw [hi,he]

theorem x_slot (model : Model) (i : ℕ) (t : Fin 3) (h : i ∉ model.absent) :
    model.x (slot i t) = M (label i) (model.points (label i)) t := by
  rw [slot_mass]
  simp [mass,h]

theorem x_nonneg (model : Model) (j : ℕ) (hj : j < 76) : 0 ≤ model.x j := by
  cases j with
  | zero => rw [x_zero]; norm_num
  | succ k =>
    let t : Fin 3 := ⟨k%3,Nat.mod_lt _ (by decide)⟩
    change 0 ≤ mass model (k/3) t
    by_cases h : k/3 ∈ model.absent
    · simp only [mass,h,↓reduceIte]
      split <;> norm_num
    · have hi : k/3 < 25 := by omega
      have hm := weightsAt_simplex (label_valid hi) (model.here (k/3) hi h)
      simpa only [mass,h,↓reduceIte] using hm.1 t

theorem x_sum (model : Model) (i : ℕ) (hi : i < 25) :
    model.x (3*i+1) + model.x (3*i+2) + model.x (3*i+3) = model.x 0 := by
  change model.x (slot i 0) + model.x (slot i 1) + model.x (slot i 2) = model.x 0
  rw [slot_mass,slot_mass,slot_mass,x_zero]
  by_cases h : i ∈ model.absent
  · norm_num [mass,h]
  · have hm := (weightsAt_simplex (label_valid hi) (model.here i hi h)).2
    rw [Fin.sum_univ_three] at hm
    simpa only [mass,h,↓reduceIte] using hm

end Model
end T20

/-! ## Radix -/

namespace T20

def B : ℕ := 2 ^ 32

def digit (z i : ℕ) : ℕ := z / B ^ i % B

def Small (z m : ℕ) : Prop := ∀ i : ℕ, digit z i ≤ m

private theorem base_pos : 0 < B := by decide

private theorem base_gt_one : 1 < B := by decide

@[simp] theorem digit_zero (z : ℕ) : digit z 0 = z % B := by simp [digit]

theorem digit_succ (z i : ℕ) : digit z (i + 1) = digit (z / B) i := by
  simp only [digit, pow_succ, Nat.div_div_eq_div_mul, Nat.mul_comm B (B ^ i)]

theorem small_div {z m : ℕ} (h : Small z m) : Small (z / B) m :=
  fun i => (digit_succ z i) ▸ h (i + 1)

theorem digit_pow (j i : ℕ) : digit (B ^ j) i = if i = j then 1 else 0 := by
  induction j generalizing i with
  | zero =>
    cases i with
    | zero => simp [Nat.mod_eq_of_lt base_gt_one]
    | succ i =>
      rw [pow_zero, digit_succ, Nat.div_eq_of_lt base_gt_one]
      simp [digit]
  | succ j ih =>
    cases i with
    | zero => simp [pow_succ]
    | succ i =>
      rw [digit_succ, pow_succ, Nat.mul_div_cancel _ base_pos, ih]
      simp

theorem small_pow (j : ℕ) : Small (B ^ j) 1 := by
  intro i
  rw [digit_pow]
  split <;> decide

/-- Read both the low digit and the high part of a carry-free decomposition. -/
private theorem parts {z lo hi : ℕ} (he : z = lo + B * hi) (hlt : lo < B) :
    z % B = lo ∧ z / B = hi := by
  rw [he, Nat.add_mul_mod_self_left, Nat.add_mul_div_left _ _ base_pos,
    Nat.mod_eq_of_lt hlt, Nat.div_eq_of_lt hlt, Nat.zero_add]
  exact ⟨rfl, rfl⟩

private theorem add_parts {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) :
    (p + q) % B = p % B + q % B ∧ (p + q) / B = p / B + q / B := by
  apply parts
  · calc
      p + q = (p % B + B * (p / B)) + (q % B + B * (q / B)) := by
        rw [Nat.mod_add_div, Nat.mod_add_div]
      _ = _ := by ring
  · exact lt_of_le_of_lt (Nat.add_le_add (by simpa using hp 0) (by simpa using hq 0)) h

theorem digit_add {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) (i : ℕ) : digit (p + q) i = digit p i + digit q i := by
  induction i generalizing p q with
  | zero => simpa only [digit_zero] using (add_parts hp hq h).1
  | succ i ih =>
    simp only [digit_succ, (add_parts hp hq h).2]
    apply ih <;> first | exact small_div hp | exact small_div hq

theorem small_add {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) : Small (p + q) (m + n) := by
  intro i
  rw [digit_add hp hq h]
  exact Nat.add_le_add (hp i) (hq i)

private theorem mul_parts {p m : ℕ} (w : ℕ) (hp : Small p m) (h : w * m < B) :
    (w * p) % B = w * (p % B) ∧ (w * p) / B = w * (p / B) := by
  apply parts
  · calc
      w * p = w * (p % B + B * (p / B)) := by rw [Nat.mod_add_div]
      _ = _ := by ring
  · exact lt_of_le_of_lt (Nat.mul_le_mul_left w (by simpa using hp 0)) h

theorem digit_mul {p m : ℕ} (w : ℕ) (hp : Small p m)
    (h : w * m < B) (i : ℕ) : digit (w * p) i = w * digit p i := by
  induction i generalizing p with
  | zero => simpa only [digit_zero] using (mul_parts w hp h).1
  | succ i ih =>
    simp only [digit_succ, (mul_parts w hp h).2]
    apply ih
    exact small_div hp

theorem small_mul {p m : ℕ} (w : ℕ) (hp : Small p m)
    (h : w * m < B) : Small (w * p) (w * m) := by
  intro i
  rw [digit_mul w hp h]
  exact Nat.mul_le_mul_left w (hp i)

end T20

/-! ## Packed -/

namespace T20

/-- Slot zero represents the constant one. The other 75 slots are the
three simplex weights at each of the 25 labels. -/
noncomputable def value (x : ℕ → ℝ) (p : ℕ) : ℝ :=
  ∑ i ∈ Finset.range 76, (digit p i : ℝ) * x i

theorem value_pow (x : ℕ → ℝ) {j : ℕ} (hj : j < 76) :
    value x (B^j) = x j := by
  simp [value, digit_pow, Finset.mem_range, hj, eq_comm]

theorem value_add (x : ℕ → ℝ) {p q m n : ℕ}
    (hp : Small p m) (hq : Small q n) (h : m+n < B) :
    value x (p+q) = value x p + value x q := by
  simp only [value, digit_add hp hq h, Nat.cast_add, add_mul, Finset.sum_add_distrib]

theorem value_mul (x : ℕ → ℝ) {p m : ℕ} (w : ℕ) (hp : Small p m)
    (h : w*m < B) : value x (w*p) = (w : ℝ) * value x p := by
  simp only [value, digit_mul w hp h, Nat.cast_mul, mul_assoc, Finset.mul_sum]

structure Row where
  lhs : ℕ
  rhs : ℕ
  cost : ℕ

/-- Signed rows have separate natural number encodings for the positive
and negative parts. The cost is a uniform upper bound for every digit. -/
def Good (x : ℕ → ℝ) (z : Row) (strict : Bool) : Prop :=
  z.cost < B → Small z.lhs z.cost ∧ Small z.rhs z.cost ∧
    (if strict then value x z.rhs < value x z.lhs else value x z.rhs ≤ value x z.lhs)

def combine (w : ℕ) (z t : Row) : Row :=
  ⟨w*z.lhs + t.lhs, w*z.rhs + t.rhs, w*z.cost+t.cost⟩

theorem step {x : ℕ → ℝ} {z t : Row} {s b : Bool} (w : ℕ)
    (hw : 0 < w) (hz : Good x z s) (ht : Good x t b) :
    Good x (combine w z t) b := by
  intro h
  change w*z.cost + t.cost < B at h
  have hwz : w*z.cost < B := by omega
  have hz0 : z.cost < B := lt_of_le_of_lt (Nat.le_mul_of_pos_left _ hw) hwz
  obtain ⟨pl,pr,hz'⟩ := hz hz0
  obtain ⟨ql,qr,ht'⟩ := ht (by omega)
  have pl' := small_mul w pl hwz
  have pr' := small_mul w pr hwz
  refine ⟨small_add pl' ql h,small_add pr' qr h,?_⟩
  have le : value x z.rhs ≤ value x z.lhs := by
    cases s
    · exact hz'
    · exact (show value x z.rhs < value x z.lhs from hz').le
  have scaled := mul_le_mul_of_nonneg_left le (Nat.cast_nonneg (α := ℝ) w)
  cases b <;> simp only [combine, Bool.false_eq_true, ↓reduceIte,
    value_add x pl' ql h, value_add x pr' qr h, value_mul x w pl hwz,
    value_mul x w pr hwz] at ht' ⊢
  · exact add_le_add scaled ht'
  · exact add_lt_add_of_le_of_lt scaled ht'

def balanced (r : Row) : Bool := (r.lhs == r.rhs) && decide (r.cost < B)

theorem close {x : ℕ → ℝ} {r : Row} (h : Good x r true)
    (ok : balanced r = true) : False := by
  have he : r.lhs = r.rhs ∧ r.cost < B := by simpa [balanced] using ok
  have bad : value x r.rhs < value x r.lhs := (h he.2).2.2
  rw [he.1] at bad
  exact (lt_irrefl _) bad

end T20

/-! ## Atoms -/

namespace T20

def dom (i j : ℕ) : Row := ⟨B^i, B^j, 1⟩
def edge (i j : ℕ) : Row := ⟨B^i + B^j, B^0, 2⟩
def turn (i j : ℕ) : Row := ⟨B^0, B^i + B^j, 2⟩
def cut (i j k l : ℕ) : Row := ⟨4*(B^i + B^j) + (B^k + B^l), 5*B^0, 10⟩
def nonneg (i : ℕ) : Row := ⟨B^i, 0, 1⟩
def total (i j k : ℕ) : Row := ⟨B^i + B^j + B^k, B^0, 3⟩
def invtotal (i j k : ℕ) : Row := ⟨B^0, B^i + B^j + B^k, 3⟩

private theorem relax {p m n : ℕ} (h : Small p m) (hmn : m ≤ n) : Small p n :=
  fun t => le_trans (h t) hmn

private theorem pair_small (i j : ℕ) : Small (B^i + B^j) 2 :=
  small_add (small_pow i) (small_pow j) (by decide)

private theorem triple_small (i j k : ℕ) : Small (B^i + B^j + B^k) 3 :=
  small_add (pair_small i j) (small_pow k) (by decide)

private theorem pair_value (x : ℕ → ℝ) {i j : ℕ} (hi : i < 76) (hj : j < 76) :
    value x (B^i + B^j) = x i + x j := by
  rw [value_add x (small_pow i) (small_pow j) (by decide), value_pow x hi, value_pow x hj]

private theorem triple_value (x : ℕ → ℝ) {i j k : ℕ}
    (hi : i < 76) (hj : j < 76) (hk : k < 76) :
    value x (B^i + B^j + B^k) = x i + x j + x k := by
  rw [value_add x (pair_small i j) (small_pow k) (by decide), pair_value x hi hj, value_pow x hk]

theorem dom_ok {x : ℕ → ℝ} (i j : ℕ) (hi : i < 76) (hj : j < 76)
    (h : x i > x j) : Good x (dom i j) true := by
  intro _
  refine ⟨small_pow i, small_pow j, ?_⟩
  change value x (B^j) < value x (B^i)
  simpa only [value_pow x hi, value_pow x hj] using h

theorem edge_ok {x : ℕ → ℝ} (i j : ℕ) (hi : i < 76) (hj : j < 76)
    (h : x i + x j > x 0) : Good x (edge i j) true := by
  intro _
  refine ⟨pair_small i j, relax (small_pow 0) (by decide : 1 ≤ 2), ?_⟩
  change value x (B^0) < value x (B^i + B^j)
  rw [pair_value x hi hj, value_pow x (by decide : 0 < 76)]
  exact h

theorem turn_ok {x : ℕ → ℝ} (i j : ℕ) (hi : i < 76) (hj : j < 76)
    (h : x i + x j < x 0) : Good x (turn i j) true := by
  intro _
  refine ⟨relax (small_pow 0) (by decide : 1 ≤ 2), pair_small i j, ?_⟩
  change value x (B^i + B^j) < value x (B^0)
  rw [pair_value x hi hj, value_pow x (by decide : 0 < 76)]
  exact h

theorem cut_ok {x : ℕ → ℝ} (i j k l : ℕ)
    (hi : i < 76) (hj : j < 76) (hk : k < 76) (hl : l < 76)
    (h : 4*(x i + x j) + x k + x l > 5*x 0) : Good x (cut i j k l) true := by
  intro _
  have h8 : Small (4*(B^i + B^j)) 8 := small_mul 4 (pair_small i j) (by decide)
  have h5 : Small (5*B^0) 5 := small_mul 5 (small_pow 0) (by decide)
  refine ⟨small_add h8 (pair_small k l) (by decide), relax h5 (by decide : 5 ≤ 10), ?_⟩
  change value x (5*B^0) < value x (4*(B^i+B^j) + (B^k+B^l))
  rw [value_add x h8 (pair_small k l) (by decide),
      value_mul x 4 (pair_small i j) (by decide), value_mul x 5 (small_pow 0) (by decide),
      pair_value x hi hj, pair_value x hk hl, value_pow x (by decide : 0 < 76)]
  simpa only [Nat.cast_ofNat, add_assoc] using h

theorem nonneg_ok {x : ℕ → ℝ} (i : ℕ) (hi : i < 76)
    (h : 0 ≤ x i) : Good x (nonneg i) false := by
  intro _
  refine ⟨small_pow i, ?_, ?_⟩
  · intro t
    simp [nonneg, digit]
  · change value x 0 ≤ value x (B^i)
    rw [value_pow x hi]
    simpa [value, digit] using h

theorem total_ok {x : ℕ → ℝ} (i j k : ℕ) (hi : i < 76) (hj : j < 76) (hk : k < 76)
    (h : x i + x j + x k = x 0) : Good x (total i j k) false := by
  intro _
  refine ⟨triple_small i j k, relax (small_pow 0) (by decide : 1 ≤ 3), ?_⟩
  change value x (B^0) ≤ value x (B^i + B^j + B^k)
  rw [triple_value x hi hj hk, value_pow x (by decide : 0 < 76)]
  exact h.ge

theorem invtotal_ok {x : ℕ → ℝ} (i j k : ℕ) (hi : i < 76) (hj : j < 76) (hk : k < 76)
    (h : x i + x j + x k = x 0) : Good x (invtotal i j k) false := by
  intro _
  refine ⟨relax (small_pow 0) (by decide : 1 ≤ 3), triple_small i j k, ?_⟩
  change value x (B^i + B^j + B^k) ≤ value x (B^0)
  rw [triple_value x hi hj hk, value_pow x (by decide : 0 < 76)]
  exact h.le

end T20

/-! ## Interface -/

namespace T20.Model

private theorem slot_lt {i : ℕ} (hi : i < 25) (t : Fin 3) : slot i t < 76 := by
  unfold slot
  have ht := t.isLt
  omega

theorem edgePair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 25) (hj : j < 25) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (edge (slot i a) (slot j a)) true ∧
      (Good m.x (cut (slot i a) (slot j a) (slot i b) (slot j b)) true ∨
       Good m.x (cut (slot i a) (slot j a) (slot i c) (slot j c)) true) := by
  have xi (t : Fin 3) := m.x_slot i t li
  have xj (t : Fin 3) := m.x_slot j t lj
  have h := edge_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply edge_ok (slot i a) (slot j a)
      (slot_lt hi a) (slot_lt hj a)
    simpa only [xi,xj,m.x_zero] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply cut_ok (slot i a) (slot j a) (slot i b) (slot j b)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi b) (slot_lt hj b)
      simpa only [xi,xj,m.x_zero,mul_one] using h
    · apply Or.inr
      apply cut_ok (slot i a) (slot j a) (slot i c) (slot j c)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi c) (slot_lt hj c)
      simpa only [xi,xj,m.x_zero,mul_one] using h

theorem uprightPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 25) (hj : j < 25) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Up (label j))
    (ea : label i a = label j a + 1) (eb : label j b = label i b + 1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i b) (slot j a)) true ∧
      (Good m.x (dom (slot i a) (slot j a)) true ∨
       Good m.x (dom (slot j b) (slot i b)) true) := by
  have xi (t : Fin 3) := m.x_slot i t li
  have xj (t : Fin 3) := m.x_slot j t lj
  have h := upright_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply turn_ok (slot i b) (slot j a)
      (slot_lt hi b) (slot_lt hj a)
    simpa only [xi,xj,m.x_zero] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply dom_ok (slot i a) (slot j a)
        (slot_lt hi a) (slot_lt hj a)
      simpa only [xi,xj,m.x_zero,mul_one] using h
    · apply Or.inr
      apply dom_ok (slot j b) (slot i b)
        (slot_lt hj b) (slot_lt hi b)
      simpa only [xi,xj,m.x_zero,mul_one] using h

theorem invertedPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 25) (hj : j < 25) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Down (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label j b = label i b + 1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i a) (slot j b)) true ∧
      (Good m.x (dom (slot j a) (slot i a)) true ∨
       Good m.x (dom (slot i b) (slot j b)) true) := by
  have xi (t : Fin 3) := m.x_slot i t li
  have xj (t : Fin 3) := m.x_slot j t lj
  have h := inverted_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply turn_ok (slot i a) (slot j b)
      (slot_lt hi a) (slot_lt hj b)
    simpa only [xi,xj,m.x_zero,add_comm] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply dom_ok (slot j a) (slot i a)
        (slot_lt hj a) (slot_lt hi a)
      simpa only [xi,xj,m.x_zero,mul_one] using h
    · apply Or.inr
      apply dom_ok (slot i b) (slot j b)
        (slot_lt hi b) (slot_lt hj b)
      simpa only [xi,xj,m.x_zero,mul_one] using h

theorem vertexPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 25) (hj : j < 25) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b + 1) (ec : label j c = label i c + 1)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i c) (slot j c)) true := by
  have xi (t : Fin 3) := m.x_slot i t li
  have xj (t : Fin 3) := m.x_slot j t lj
  have h := vertex_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  apply turn_ok (slot i c) (slot j c)
      (slot_lt hi c) (slot_lt hj c)
  simpa only [xi,xj,m.x_zero] using h

end T20.Model

/-! ## Symmetry -/

namespace T20
open Disk27

-- Lexicographic order, as in itertools.permutations(range(3)).
private def axis (r : Fin 6) : Fin 3 → Fin 3 :=
  ![![0,1,2], ![0,2,1], ![1,0,2], ![1,2,0], ![2,0,1], ![2,1,0]] r

private def inverse (r : Fin 6) : Fin 6 := ![0,1,2,4,3,5] r

private theorem inverse_left : ∀ (r : Fin 6) (t : Fin 3), axis (inverse r) (axis r t) = t := by
  decide +kernel

private theorem inverse_right : ∀ (r : Fin 6) (t : Fin 3), axis r (axis (inverse r) t) = t := by
  decide +kernel

private def axes (r : Fin 6) : Fin 3 ≃ Fin 3 where
  toFun := axis r
  invFun := axis (inverse r)
  left_inv := inverse_left r
  right_inv := inverse_right r

def permIndex (r : Fin 6) (i : ℕ) : ℕ :=
  let rows : Fin 6 → List ℕ := ![
    [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24],
    [4,3,2,1,0,8,7,6,5,11,10,9,13,12,14,18,17,16,15,21,20,19,23,22,24],
    [0,5,9,12,14,1,6,10,13,2,7,11,3,8,4,15,19,22,24,16,20,23,17,21,18],
    [4,8,11,13,14,3,7,10,12,2,6,9,1,5,0,18,21,23,24,17,20,22,16,19,15],
    [14,12,9,5,0,13,10,6,1,11,7,2,8,3,4,24,22,19,15,23,20,16,21,17,18],
    [14,13,11,8,4,12,10,7,3,9,6,2,5,1,0,24,23,21,18,22,20,17,19,16,15]]
  (rows r).getD i 0

private theorem bounds : ∀ (r : Fin 6) (i : Fin 25), permIndex r i.val < 25 := by
  decide +kernel

private theorem undo : ∀ (r : Fin 6) (i : Fin 25),
    permIndex (inverse r) (permIndex r i.val) = i.val := by decide +kernel

-- Check the table against the geometric labels once. Later transfers read
-- only the small integer permutation table.
private theorem index_coord : ∀ (r : Fin 6) (i : Fin 25) (t : Fin 3),
    label (permIndex r i.val) t = label i.val (axis r t) := by
  decide +kernel

private def turnCell (r : Fin 6) (u : Cell) : Cell := fun t => u (axes r t)

private theorem turn_eq (r : Fin 6) {i : ℕ} (hi : i < 25) :
    label (permIndex r i) = turnCell r (label i) :=
  funext (index_coord r ⟨i,hi⟩)

private theorem zero_map (r : Fin 6) (u : Cell) :
    mapsLabel (axes r) false (fun _ => 0) u (turnCell r u) := by
  intro t
  simp [turnCell]

private def rotateAbsent (r : Fin 6) (m : Model) : Finset ℕ :=
  (Finset.range 25).filter (fun i => permIndex r i ∈ m.absent)

private theorem present_image {r : Fin 6} {m : Model} {i : ℕ} (hi : i < 25)
    (present : i ∉ rotateAbsent r m) : permIndex r i ∉ m.absent := by
  intro absent
  exact present (Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hi,absent⟩)

private noncomputable def rotated (r : Fin 6) (m : Model) : Model where
  absent := rotateAbsent r m
  points := fun u => pullPoint (axes r) false (fun _ => 0) (m.points (turnCell r u))
  here := by
    intro i hi present
    have h := m.here (permIndex r i) (bounds r ⟨i,hi⟩) (present_image hi present)
    rw [turn_eq r hi] at h
    exact ⟨pullPoint_inCell (zero_map r (label i)) h.1,
      pullPoint_boardSum (k := 5) (K := 5) (f := axes r) (b := false)
        (w := fun _ => 0) (q := m.points (turnCell r (label i))) h.2 (by norm_num [boardSum])⟩
  apart := by
    intro i j hi hj pi pj ne
    have different : permIndex r i ≠ permIndex r j := by
      intro eq
      exact ne (((undo r ⟨i,hi⟩).symm.trans (congrArg (permIndex (inverse r)) eq)).trans
        (undo r ⟨j,hj⟩))
    have h := m.apart _ _ (bounds r ⟨i,hi⟩) (bounds r ⟨j,hj⟩)
      (present_image hi pi) (present_image hj pj) different
    rw [turn_eq r hi, turn_eq r hj] at h
    change 2 < boardSquaredDifference
      (pullPoint (axes r) false (fun _ => 0) (m.points (turnCell r (label i))))
      (pullPoint (axes r) false (fun _ => 0) (m.points (turnCell r (label j))))
    rw [pullPoint_squaredDifference]
    exact h

/-- Every source bit lands in the target mask. Supersets also work. -/
def Carries (r : Fin 6) (s t : ℕ) : Prop :=
  ∀ i : Fin 25, s.testBit i.val = true → t.testBit (permIndex r i.val) = true

/-- For a closed generated target, use
    `permute_hit r source_theorem (by unfold Carries; decide +kernel)`. -/
theorem permute_hit {s t : ℕ} (r : Fin 6) (source : ∀ m : Model, Hit m.absent s)
    (carries : Carries r s t) : ∀ m : Model, Hit m.absent t := by
  intro m
  obtain ⟨i, ins, missing⟩ := source (rotated r m)
  have pair := Finset.mem_filter.mp ins
  have hi : i < 25 := Finset.mem_range.mp pair.1
  have absent : permIndex r i ∈ m.absent :=
    (Finset.mem_filter.mp (show i ∈ rotateAbsent r m from missing)).2
  exact ⟨permIndex r i, Finset.mem_filter.mpr
    ⟨Finset.mem_range.mpr (bounds r ⟨i,hi⟩), carries ⟨i,hi⟩ pair.2⟩, absent⟩

end T20

/-! ## CompactCover -/

namespace T20

/-- Population count on board slots below the given cutoff. -/
def countLow (p : ℕ) : ℕ → ℕ
  | 0 => 0
  | n + 1 => if p.testBit n then countLow p n + 1 else countLow p n

private theorem countLow_card (p n : ℕ) :
    ((Finset.range n).filter (fun i => p.testBit i = true)).card = countLow p n := by
  induction n with
  | zero => simp [countLow]
  | succ n ih =>
    have hf : n ∉ (Finset.range n).filter (fun i => p.testBit i = true) := by simp
    rw [Finset.range_add_one, Finset.filter_insert]
    cases hb : p.testBit n <;> simp [countLow, hb, hf, ih]

private theorem disjoint_of_and_zero {p s : ℕ} (h : p &&& s = 0) :
    Disjoint (maskCells p) (maskCells s) := by
  apply Finset.disjoint_left.mpr
  intro i hip his
  have hp : p.testBit i = true := (Finset.mem_filter.mp hip).2
  have hs : s.testBit i = true := (Finset.mem_filter.mp his).2
  have hbit := congrArg (fun z : ℕ => z.testBit i) h
  simp [Nat.testBit_and, hp, hs] at hbit

/-- Closed masks require only 25 bit tests for cardinality and a single
    bitwise AND for disjointness. High bits in p are ignored by countLow. -/
theorem leafFast {M : Finset ℕ} {p s : ℕ} (sizeM : M.card = 5)
    (sizeP : countLow p 25 = 5) (disj : p &&& s = 0) (hit : Hit M s) :
    Impossible M p :=
  leaf sizeM ((countLow_card p 25).trans sizeP) (disjoint_of_and_zero disj) hit

/-- Encode the child indices; extra or repeated indices are harmless. -/
def listMask : List ℕ → ℕ
  | [] => 0
  | j :: js => 2^j ||| listMask js

private theorem mem_of_listMask_bit {i : ℕ} (js : List ℕ)
    (hb : (listMask js).testBit i = true) : i ∈ js := by
  induction js with
  | nil => simp [listMask] at hb
  | cons j js ih =>
    by_cases h : j = i
    · exact List.mem_cons.mpr (Or.inl h.symm)
    · apply List.mem_cons.mpr
      apply Or.inr
      apply ih
      simpa [listMask, Nat.testBit_or, Nat.testBit_two_pow, h] using hb

theorem nodeFast {M : Finset ℕ} {p s : ℕ} (js : List ℕ)
    (covers : s &&& listMask js = s) (hit : Hit M s)
    (children : Branches M p js) : Impossible M p := by
  apply node_list js _ hit children
  intro i his
  have hs : s.testBit i = true := (Finset.mem_filter.mp his).2
  have he := congrArg (fun z : ℕ => z.testBit i) covers
  have hb : (listMask js).testBit i = true := by
    simpa [Nat.testBit_and, hs] using he
  exact List.mem_toFinset.mpr (mem_of_listMask_bit js hb)

example {M : Finset ℕ} (size : M.card = 5) (hit : Hit M 32) : Impossible M 31 :=
  leafFast size (by decide) (by decide) hit

example {M : Finset ℕ} (hit : Hit M 3) (a : Impossible M 5) (b : Impossible M 6) :
    Impossible M 4 :=
  nodeFast [0,1] (by decide) hit ⟨a, b, True.intro⟩

end T20

/-! ## Conclude -/

namespace T20

open Disk27 LeapsInBounds.CircleInTriangle

/-- Every twenty-label selection with a geometric realization supplies a model
whose absent set consists of the five remaining labels. -/
theorem bound_of_absences (h : ∀ m : Model, m.absent.card = 5 → False) :
    RadicalLowerBound 20 [(10,1),(2,3)] 1 := by
  classical
  let family := ((grid 5).toFinset.powersetCard 20).filter
    (fun A => ∀ u ∈ A, valid 5 u)
  apply lower_twenty_of_cover (family := family)
  · intro A hcard hv
    refine ⟨A, Finset.mem_filter.mpr ⟨Finset.mem_powersetCard.mpr ⟨?_,hcard⟩,hv⟩,
      fun _ hu => hu⟩
    intro u hu
    exact List.mem_toFinset.mpr (mem_grid (hv u hu))
  · intro A hA p loc sep
    obtain ⟨hpow,hv⟩ := Finset.mem_filter.mp hA
    have hcard : A.card = 20 := (Finset.mem_powersetCard.mp hpow).2
    have present (i : ℕ) (hi : i < 25) (hp : i ∉ missing A) : label i ∈ A := by
      by_contra hn
      exact hp (Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hi,hn⟩)
    let m : Model := {
      absent := missing A
      points := p
      here := fun i hi li => loc (label i) (present i hi li)
      apart := fun i j hi hj li lj ne =>
        sep (label i) (present i hi li) (label j) (present j hj lj) (label_ne hi hj ne)
    }
    exact h m (missing_card hcard hv)

end T20
