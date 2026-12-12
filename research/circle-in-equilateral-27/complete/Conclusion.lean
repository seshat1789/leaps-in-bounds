import LeapsInBounds.Proofs.Packing27.Cover007

set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192

namespace K27
open LeapsInBounds.CircleInTriangle

/-- No equilateral triangle with side below 12 + 2√3 contains 27
closed unit disks with pairwise disjoint interiors. -/
theorem lower_twenty_seven : RadicalLowerBound 27 [(12,1),(2,3)] 1 :=
  byPartition lost_466279

end K27
#print axioms K27.lower_twenty_seven
#print axioms Disk27.upper_twenty_seven
