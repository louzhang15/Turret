partdown 2
assembly "Printed stand-in rings" {
  use pan_ring = part("pan_ring.part")
  use tilt_ring = part("tilt_ring.part")
  joint both = fixed(pan_ring.o, tilt_ring.o, same_way: true)
}
