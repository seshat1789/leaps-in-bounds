import LeapsInBounds.Proofs.Packing27.Coefficients
import LeapsInBounds.Proofs.DiskCertificates

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Regions -/

namespace K27

open Disk27

abbrev Up (u : Cell) := u 0 + u 1 + u 2 = 5
abbrev Down (u : Cell) := u 0 + u 1 + u 2 = 4
abbrev Axes (a b c : Fin 3) := a ≠ b ∧ a ≠ c ∧ b ≠ c
noncomputable abbrev M (u : Cell) (x : Point) := weightsAt 6 u x

variable {u v : Cell} {x y : Point} {a b c : Fin 3}

private theorem order_sum (f : Fin 3 → ℝ) (h : Axes a b c) :
    f a + f b + f c = f 0 + f 1 + f 2 := by
  have perms : ∀ i j k : Fin 3, Axes i j k →
      (i,j,k) ∈ [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)] := by decide
  have hp := perms a b c h
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with he | he | he | he | he | he <;> cases he <;> ring

private theorem reweight (hu : valid 6 u) (hx : located 6 u x) (h : Axes a b c) :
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
  have e : u 0 + u 1 + u 2 + 1 = 6 := by omega
  simp only [M, weightsAt, e, ↓reduceIte]
  ring

private theorem downCoord (hu : Down u) (t : Fin 3) :
    x t = (u t : ℝ) + 1 - M u x t := by
  have e : ¬ u 0 + u 1 + u 2 + 1 = 6 := by omega
  simp only [M, weightsAt, e, ↓reduceIte]
  ring

private theorem upValid (h : Up u) : valid 6 u := Or.inl (by omega)
private theorem downValid (h : Down u) : valid 6 u := Or.inr (by omega)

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

private theorem axis_alt (hx : located 6 u x) (hy : located 6 v y)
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

theorem edge_rule (hx : located 6 u x) (hy : located 6 v y) (hs : separated x y)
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

theorem sharp_rule (hx : located 6 u x) (hy : located 6 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Up u) (hv : Down v)
    (ea : u a = v a+1) (eb : u b = v b) (ec : u c = v c) :
    1 < M u x a + M v y a ∧
      (19 < 15*(M u x a + M v y a) + 4*(M u x b + M v y b) ∨
       19 < 15*(M u x a + M v y a) + 4*(M u x c + M v y c)) := by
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
  · exact Or.inl (by linarith only [hb.2])
  · exact Or.inr (by linarith only [hc.2])

theorem upright_rule (hx : located 6 u x) (hy : located 6 v y) (hs : separated x y)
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

theorem inverted_rule (hx : located 6 u x) (hy : located 6 v y) (hs : separated x y)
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

theorem vertex_rule (hx : located 6 u x) (hy : located 6 v y) (hs : separated x y)
    (habc : Axes a b c) (hu : Up u) (hv : Down v)
    (ea : u a = v a+1) (eb : u b = v b+1) (ec : v c = u c+1) :
    M u x c + M v y c < 1 := by
  have hp := reorder_sep hs habc
  rw [dud (x:=x) (y:=y) hu hv a 1 (by omega), dud (x:=x) (y:=y) hu hv b 1 (by omega),
    dud (x:=x) (y:=y) hu hv c (-1) (by omega)] at hp
  norm_num only [Int.cast_one,Int.cast_neg,Int.cast_zero] at hp
  exact vertex_turn (reweight (upValid hu) hx habc) (reweight (downValid hv) hy habc)
    (by nlinarith only [hp])

end K27

/-! ## Models -/

namespace K27
open Disk27

def label (i : ℕ) : Disk27.Cell :=
  (Disk27.grid 6).getD i (fun _ => 0)

def missing (A : Finset Disk27.Cell) : Finset ℕ :=
  (Finset.range 36).filter (fun i => label i ∉ A)

private theorem all_valid : ∀ i : Fin 36, valid 6 (label i.val) := by
  unfold valid
  decide +kernel

theorem label_valid {i : ℕ} (hi : i < 36) : valid 6 (label i) :=
  all_valid ⟨i, hi⟩

-- This one closed cardinality check establishes uniqueness of all indices.
private theorem index_inj : Set.InjOn label (↑(Finset.range 36) : Set ℕ) := by
  apply Finset.card_image_iff.mp
  decide +kernel

theorem label_ne {i j : ℕ} (hi : i < 36) (hj : j < 36) (hne : i ≠ j) :
    label i ≠ label j := by
  intro eq
  exact hne (index_inj (Finset.mem_range.mpr hi) (Finset.mem_range.mpr hj) eq)

private theorem index_of_valid {u : Disk27.Cell} (hu : valid 6 u) :
    ∃ i < 36, label i = u := by
  obtain ⟨i, hi, rfl⟩ := List.mem_iff_getElem.mp (Disk27.mem_grid hu)
  refine ⟨i, by simpa [Disk27.grid_sizes.2] using hi, ?_⟩
  simp [label, List.getD_eq_getElem?_getD, hi]

theorem missing_card {A : Finset Disk27.Cell} (ha : A.card = 27)
    (hv : ∀ u ∈ A, valid 6 u) : (missing A).card = 9 := by
  let present := (Finset.range 36).filter (fun i => label i ∈ A)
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
    (s := Finset.range 36) (fun i => label i ∈ A)
  change present.card + (missing A).card = (Finset.range 36).card at partition
  rw [Finset.card_range] at partition
  omega


/-- Three groups of 36 slots, in barycentric-axis order. -/
def slot (i : ℕ) (a : Fin 3) : ℕ := 36*a.val+i

structure Model where
  absent : Finset ℕ
  points : Cell → Point
  here : ∀ i, i < 36 → i ∉ absent → located 6 (label i) (points (label i))
  apart : ∀ i j, i < 36 → j < 36 → i ∉ absent → j ∉ absent → i ≠ j →
    separated (points (label i)) (points (label j))

namespace Model

private noncomputable def mass (m : Model) (i : ℕ) (a : Fin 3) : ℝ :=
  if i ∈ m.absent then (if a = 0 then 1 else 0)
  else M (label i) (m.points (label i)) a

noncomputable def x (m : Model) (j : ℕ) : ℝ :=
  mass m (j % 36) ⟨(j / 36) % 3, Nat.mod_lt _ (by decide)⟩

private theorem slot_mass (m : Model) (i : ℕ) (a : Fin 3) (hi : i < 36) :
    m.x (slot i a) = mass m i a := by
  let axis : Fin 3 := ⟨((36*a.val+i)/36)%3, Nat.mod_lt _ (by decide)⟩
  change mass m ((36*a.val+i)%36) axis = mass m i a
  have ha := a.isLt
  have cellEq : (36*a.val+i)%36 = i := by omega
  have axisEq : axis = a := by
    apply Fin.ext
    change ((36*a.val+i)/36)%3 = a.val
    omega
  rw [cellEq, axisEq]

theorem x_slot (m : Model) (i : ℕ) (a : Fin 3) (hi : i < 36) (h : i ∉ m.absent) :
    m.x (slot i a) = M (label i) (m.points (label i)) a := by
  rw [slot_mass m i a hi]
  simp [mass, h]

theorem valid (m : Model) : Valid m.x := by
  constructor
  · intro j hj
    let i := j % 36
    let a : Fin 3 := ⟨(j / 36) % 3, Nat.mod_lt _ (by decide)⟩
    change 0 ≤ mass m i a
    by_cases h : i ∈ m.absent
    · simp only [mass, h, ↓reduceIte]
      split <;> norm_num
    · have hi : i < 36 := Nat.mod_lt _ (by decide)
      have hn := (weightsAt_simplex (label_valid hi) (m.here i hi h)).1 a
      simpa only [mass, h, ↓reduceIte] using hn
  · intro i hi
    have e : m.x (slot i 0) + m.x (slot i 1) + m.x (slot i 2) = 1 := by
      rw [slot_mass m i 0 hi, slot_mass m i 1 hi, slot_mass m i 2 hi]
      by_cases h : i ∈ m.absent
      · norm_num [mass,h]
      · have ht := (weightsAt_simplex (label_valid hi) (m.here i hi h)).2
        rw [Fin.sum_univ_three] at ht
        simpa only [mass,h,↓reduceIte] using ht
    simpa [slot] using e

end Model

open LeapsInBounds.CircleInTriangle


/-- Every 27-label selection with a geometric realization supplies a model
whose absent set consists of the nine remaining labels. -/
theorem bound_of_absences (h : ∀ m : Model, m.absent.card = 9 → False) :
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
    exact h m (missing_card hcard hv)

end K27

/-! ## Interface27 -/

namespace K27.Model

private theorem slot_lt {i : ℕ} (hi : i < 36) (t : Fin 3) : slot i t < 108 := by
  unfold slot
  have ht := t.isLt
  omega

theorem edgePair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (edge (slot i a) (slot j a)) ∧
      (Good m.x (cut (slot i a) (slot j a) (slot i b) (slot j b)) ∨
       Good m.x (cut (slot i a) (slot j a) (slot i c) (slot j c))) := by
  have xi (t : Fin 3) := m.x_slot i t hi li
  have xj (t : Fin 3) := m.x_slot j t hj lj
  have h := edge_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply edge_ok m.valid (slot i a) (slot j a)
      (slot_lt hi a) (slot_lt hj a)
    simpa only [xi,xj] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply cut_ok m.valid (slot i a) (slot j a) (slot i b) (slot j b)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi b) (slot_lt hj b)
      simpa only [xi,xj] using h
    · apply Or.inr
      apply cut_ok m.valid (slot i a) (slot j a) (slot i c) (slot j c)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi c) (slot_lt hj c)
      simpa only [xi,xj] using h

theorem sharpPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (edge (slot i a) (slot j a)) ∧
      (Good m.x (sharp (slot i a) (slot j a) (slot i b) (slot j b)) ∨
       Good m.x (sharp (slot i a) (slot j a) (slot i c) (slot j c))) := by
  have xi (t : Fin 3) := m.x_slot i t hi li
  have xj (t : Fin 3) := m.x_slot j t hj lj
  have h := sharp_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply edge_ok m.valid (slot i a) (slot j a)
      (slot_lt hi a) (slot_lt hj a)
    simpa only [xi,xj] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply sharp_ok m.valid (slot i a) (slot j a) (slot i b) (slot j b)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi b) (slot_lt hj b)
      simpa only [xi,xj] using h
    · apply Or.inr
      apply sharp_ok m.valid (slot i a) (slot j a) (slot i c) (slot j c)
        (slot_lt hi a) (slot_lt hj a) (slot_lt hi c) (slot_lt hj c)
      simpa only [xi,xj] using h

theorem uprightPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Up (label j))
    (ea : label i a = label j a + 1) (eb : label j b = label i b + 1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i b) (slot j a)) ∧
      (Good m.x (dom (slot i a) (slot j a)) ∨
       Good m.x (dom (slot j b) (slot i b))) := by
  have xi (t : Fin 3) := m.x_slot i t hi li
  have xj (t : Fin 3) := m.x_slot j t hj lj
  have h := upright_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply turn_ok m.valid (slot i b) (slot j a)
      (slot_lt hi b) (slot_lt hj a)
    simpa only [xi,xj] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply dom_ok m.valid (slot i a) (slot j a)
        (slot_lt hi a) (slot_lt hj a)
      simpa only [xi,xj] using h
    · apply Or.inr
      apply dom_ok m.valid (slot j b) (slot i b)
        (slot_lt hj b) (slot_lt hi b)
      simpa only [xi,xj] using h

theorem invertedPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Down (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label j b = label i b + 1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i a) (slot j b)) ∧
      (Good m.x (dom (slot j a) (slot i a)) ∨
       Good m.x (dom (slot i b) (slot j b))) := by
  have xi (t : Fin 3) := m.x_slot i t hi li
  have xj (t : Fin 3) := m.x_slot j t hj lj
  have h := inverted_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  obtain ⟨h0,h1⟩ := h
  constructor
  · apply turn_ok m.valid (slot i a) (slot j b)
      (slot_lt hi a) (slot_lt hj b)
    simpa only [xi,xj,add_comm] using h0
  · rcases h1 with h | h
    · apply Or.inl
      apply dom_ok m.valid (slot j a) (slot i a)
        (slot_lt hj a) (slot_lt hi a)
      simpa only [xi,xj] using h
    · apply Or.inr
      apply dom_ok m.valid (slot i b) (slot j b)
        (slot_lt hi b) (slot_lt hj b)
      simpa only [xi,xj] using h

theorem vertexPair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b + 1) (ec : label j c = label i c + 1)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (turn (slot i c) (slot j c)) := by
  have xi (t : Fin 3) := m.x_slot i t hi li
  have xj (t : Fin 3) := m.x_slot j t hj lj
  have h := vertex_rule (m.here i hi li) (m.here j hj lj) (m.apart i j hi hj li lj hne)
    habc hu hv ea eb ec
  apply turn_ok m.valid (slot i c) (slot j c)
      (slot_lt hi c) (slot_lt hj c)
  simpa only [xi,xj] using h

end K27.Model

/-! ## Reverse -/

namespace K27.Model
open Disk27

private theorem ordered_sum (f : Fin 3 → ℝ) {a b c : Fin 3} (h : Axes a b c) :
    f a + f b + f c = f 0 + f 1 + f 2 := by
  have perms : ∀ i j k : Fin 3, Axes i j k →
      (i,j,k) ∈ [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)] := by decide
  have hp := perms a b c h
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with he | he | he | he | he | he <;> cases he <;> ring

private theorem slot_bound {i : ℕ} (hi : i < 36) (t : Fin 3) : slot i t < 108 := by
  unfold slot
  have ht := t.isLt
  omega

theorem reversePair (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36) (hne : i ≠ j)
    (habc : Axes a b c) (hu : Up (label i)) (hv : Down (label j))
    (ea : label i a = label j a + 1) (eb : label i b = label j b + 1) (ec : label j c = label i c + 1)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    Good m.x (reverseCut (slot i c) (slot j c) (slot i a) (slot j a)) ∨
    Good m.x (reverseCut (slot i c) (slot j c) (slot i b) (slot j b)) := by
  let d := fun t : Fin 3 => m.points (label i) t - m.points (label j) t
  let W := fun t : Fin 3 => m.x (slot i t) + m.x (slot j t)
  have up : label i 0 + label i 1 + label i 2 + 1 = 6 := by unfold Up at hu; omega
  have down : ¬ label j 0 + label j 1 + label j 2 + 1 = 6 := by unfold Down at hv; omega
  have weights (t : Fin 3) : d t = W t + (label i t : ℝ) - (label j t : ℝ) - 1 := by
    dsimp [d,W]
    rw [m.x_slot i t hi li, m.x_slot j t hj lj]
    simp only [M, weightsAt, up, down, ↓reduceIte]
    ring
  have da : d a = W a := by
    have h : (label i a : ℝ) = label j a + (1 : ℝ) := by exact_mod_cast ea
    linarith only [weights a,h]
  have db : d b = W b := by
    have h : (label i b : ℝ) = label j b + (1 : ℝ) := by exact_mod_cast eb
    linarith only [weights b,h]
  have dc : d c = W c - 2 := by
    have h : (label j c : ℝ) = label i c + (1 : ℝ) := by exact_mod_cast ec
    linarith only [weights c,h]
  have zero : d a + d b + d c = 0 := by
    rw [ordered_sum d habc]
    dsimp [d]
    linarith only [(m.here i hi li).2,(m.here j hj lj).2]
  have sep : 2 < (d a)^2 + (d b)^2 + (d c)^2 := by
    have perm := ordered_sum (fun t => (d t)^2) habc
    exact lt_of_lt_of_eq (m.apart i j hi hj li lj hne) perm.symm
  rw [da,db,dc] at zero sep
  have nonneg (t : Fin 3) : 0 ≤ W t :=
    add_nonneg (m.valid.1 _ (slot_bound hi t)) (m.valid.1 _ (slot_bound hj t))
  obtain ⟨_,alts⟩ := two_cuts (T := 2-W c) (X := W a) (Y := W b)
    (by linarith only [zero]) (nonneg a) (nonneg b) (by nlinarith only [sep])
  have certify (t : Fin 3) (h : 4*(2-W c)-W t > 4) :
      Good m.x (reverseCut (slot i c) (slot j c) (slot i t) (slot j t)) := by
    apply reverseCut_ok m.valid _ _ _ _
      (slot_bound hi c) (slot_bound hj c) (slot_bound hi t) (slot_bound hj t)
    change 4*(W c) + W t < 4
    linarith only [h]
  exact alts.elim (fun h => Or.inl (certify a h.1)) (fun h => Or.inr (certify b h.1))

end K27.Model

/-! ## FourWay -/

namespace K27

open Disk27

def four (w z P Q : ℝ) : Prop :=
  w*P-z*Q > w ∨ w*P+z*(Q-P) > w ∨ w*Q-z*P > w ∨ w*Q+z*(P-Q) > w

private theorem pairCuts {P Q : ℝ} (hp : 0 ≤ P) (hq : 0 ≤ Q)
    (hs : 2 < P^2 + Q^2 + (Q-P)^2) : four 4 1 P Q ∧ four 15 4 P Q := by
  rcases le_total Q P with he | he
  · have hh := (two_cuts (T:=P) (X:=Q) (Y:=P-Q) (by ring) hq
      (sub_nonneg.mpr he) (by nlinarith only [hs])).2
    rcases hh with ⟨h4,h15⟩ | ⟨h4,h15⟩
    · exact ⟨Or.inl (by linarith only [h4]),Or.inl (by linarith only [h15])⟩
    · exact ⟨Or.inr (Or.inl (by linarith only [h4])),
        Or.inr (Or.inl (by linarith only [h15]))⟩
  · have hh := (two_cuts (T:=Q) (X:=P) (Y:=Q-P) (by ring) hp
      (sub_nonneg.mpr he) (by nlinarith only [hs])).2
    rcases hh with ⟨h4,h15⟩ | ⟨h4,h15⟩
    · exact ⟨Or.inr (Or.inr (Or.inl (by linarith only [h4]))),
        Or.inr (Or.inr (Or.inl (by linarith only [h15])))⟩
    · exact ⟨Or.inr (Or.inr (Or.inr (by linarith only [h4]))),
        Or.inr (Or.inr (Or.inr (by linarith only [h15])))⟩

private theorem perm_sum (f : Fin 3 → ℝ) {a b c : Fin 3} (h : Axes a b c) :
    f a + f b + f c = f 0 + f 1 + f 2 := by
  have perms : ∀ i j k : Fin 3, Axes i j k →
      (i,j,k) ∈ [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)] := by decide
  have hp := perms a b c h
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with he | he | he | he | he | he <;> cases he <;> ring

namespace Model

theorem fourWay (m : Model) (i j : ℕ) (a b c : Fin 3) (hi : i < 36) (hj : j < 36)
    (hne : i ≠ j) (habc : Axes a b c)
    (ea : label i a = label j a + 1) (eb : label j b = label i b + 1) (_ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    let P := m.points (label i) a - m.points (label j) a
    let Q := m.points (label j) b - m.points (label i) b
    four 4 1 P Q ∧ four 15 4 P Q := by
  let x := m.points (label i)
  let y := m.points (label j)
  have hx : located 6 (label i) x := m.here i hi li
  have hy : located 6 (label j) y := m.here j hj lj
  have hs : separated x y := m.apart i j hi hj li lj hne
  have ha : (label i a : ℝ) = label j a + 1 := by exact_mod_cast ea
  have hb : (label j b : ℝ) = label i b + 1 := by exact_mod_cast eb
  have hp : 0 ≤ x a-y a := by linarith only [ha,(hx.1 a).1,(hy.1 a).2]
  have hq : 0 ≤ y b-x b := by linarith only [hb,(hy.1 b).1,(hx.1 b).2]
  have hc : x c-y c = (y b-x b)-(x a-y a) := by
    linarith only [perm_sum x habc,perm_sum y habc,hx.2,hy.2]
  have hdist : 2 < (x a-y a)^2 + (x b-y b)^2 + (x c-y c)^2 := calc
    2 < (x 0-y 0)^2 + (x 1-y 1)^2 + (x 2-y 2)^2 := hs
    _ = _ := (perm_sum (fun t => (x t-y t)^2) habc).symm
  rw [hc] at hdist
  exact pairCuts hp hq (by nlinarith only [hdist])

theorem axisDiff (m : Model) (i j : ℕ) (a : Fin 3) (hi : i < 36) (hj : j < 36)
    (ea : label i a = label j a + 1) (li : i ∉ m.absent) (lj : j ∉ m.absent)
    (hu : Up (label i)) (hv : Up (label j)) :
    m.points (label i) a - m.points (label j) a = 1 + m.x (slot i a) - m.x (slot j a) := by
  rw [m.x_slot i a hi li,m.x_slot j a hj lj]
  have ui : label i 0 + label i 1 + label i 2 + 1 = 6 := by omega
  have uj : label j 0 + label j 1 + label j 2 + 1 = 6 := by omega
  simp only [M,weightsAt,ui,uj,↓reduceIte]
  have er : (label i a : ℝ) = label j a + 1 := by exact_mod_cast ea
  linarith only [er]

theorem axisDiffDown (m : Model) (i j : ℕ) (a : Fin 3) (hi : i < 36) (hj : j < 36)
    (ea : label i a = label j a + 1) (li : i ∉ m.absent) (lj : j ∉ m.absent)
    (hu : Down (label i)) (hv : Down (label j)) :
    m.points (label i) a - m.points (label j) a = 1 + m.x (slot j a) - m.x (slot i a) := by
  rw [m.x_slot i a hi li,m.x_slot j a hj lj]
  have ui : ¬ label i 0 + label i 1 + label i 2 + 1 = 6 := by omega
  have uj : ¬ label j 0 + label j 1 + label j 2 + 1 = 6 := by omega
  simp only [M,weightsAt,ui,uj,↓reduceIte]
  have er : (label i a : ℝ) = label j a + 1 := by exact_mod_cast ea
  linarith only [er]

end Model
end K27

/-! ## Variants -/

namespace K27

def EitherDirection (x : ℕ → ℝ) (w z i j k l : ℕ) :=
  Good x (sideA w z i j k l) ∨ Good x (sideB w z i j k l) ∨
    Good x (sideA w z k l i j) ∨ Good x (sideB w z k l i j)

theorem fourRows {x : ℕ → ℝ} (v : Valid x) (w z i j k l : ℕ) (hw : w≤15) (hz : z≤4)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : four w z (1+x i-x j) (1+x k-x l)) : EitherDirection x w z i j k l := by
  rcases h with ha|hb|hc|hd
  · exact Or.inl (sideA_ok v w z i j k l hw hz hi hj hk hl ha)
  · exact Or.inr (Or.inl (sideB_ok v w z i j k l hw hz hi hj hk hl hb))
  · exact Or.inr (Or.inr (Or.inl (sideA_ok v w z k l i j hw hz hk hl hi hj hc)))
  · exact Or.inr (Or.inr (Or.inr (sideB_ok v w z k l i j hw hz hk hl hi hj hd)))

private theorem slot_lt {i : ℕ} (hi : i < 36) (a : Fin 3) : slot i a < 108 := by
  unfold slot
  have ha := a.isLt
  omega

theorem Model.upChoices (m : Model) (i j : ℕ) (a b c : Fin 3)
    (hi : i < 36) (hj : j < 36) (hne : i ≠ j) (habc : Axes a b c)
    (hu : Up (label i)) (hv : Up (label j))
    (ea : label i a = label j a+1) (eb : label j b = label i b+1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    EitherDirection m.x 4 1 (slot i a) (slot j a) (slot j b) (slot i b) ∧
    EitherDirection m.x 15 4 (slot i a) (slot j a) (slot j b) (slot i b) := by
  have h := m.fourWay i j a b c hi hj hne habc ea eb ec li lj
  rw [m.axisDiff i j a hi hj ea li lj hu hv,
    m.axisDiff j i b hj hi eb lj li hv hu] at h
  exact ⟨fourRows m.valid 4 1 _ _ _ _ (by decide) (by decide)
      (slot_lt hi a) (slot_lt hj a) (slot_lt hj b) (slot_lt hi b) h.1,
    fourRows m.valid 15 4 _ _ _ _ (by decide) (by decide)
      (slot_lt hi a) (slot_lt hj a) (slot_lt hj b) (slot_lt hi b) h.2⟩

theorem Model.downChoices (m : Model) (i j : ℕ) (a b c : Fin 3)
    (hi : i < 36) (hj : j < 36) (hne : i ≠ j) (habc : Axes a b c)
    (hu : Down (label i)) (hv : Down (label j))
    (ea : label i a = label j a+1) (eb : label j b = label i b+1) (ec : label i c = label j c)
    (li : i ∉ m.absent) (lj : j ∉ m.absent) :
    EitherDirection m.x 4 1 (slot j a) (slot i a) (slot i b) (slot j b) ∧
    EitherDirection m.x 15 4 (slot j a) (slot i a) (slot i b) (slot j b) := by
  have h := m.fourWay i j a b c hi hj hne habc ea eb ec li lj
  rw [m.axisDiffDown i j a hi hj ea li lj hu hv,
    m.axisDiffDown j i b hj hi eb lj li hv hu] at h
  exact ⟨fourRows m.valid 4 1 _ _ _ _ (by decide) (by decide)
      (slot_lt hj a) (slot_lt hi a) (slot_lt hi b) (slot_lt hj b) h.1,
    fourRows m.valid 15 4 _ _ _ _ (by decide) (by decide)
      (slot_lt hj a) (slot_lt hi a) (slot_lt hi b) (slot_lt hj b) h.2⟩

end K27
