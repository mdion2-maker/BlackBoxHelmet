# Static FSR placement on the shell (published latched on /fsr/layout).
# Head frame: x forward, y left, z up, origin at head CG.
std_msgs/Header header
string[] name
float32[] azimuth_deg            # atan2(y, x)
float32[] elevation_deg          # above the x-y plane
geometry_msgs/Point[] position   # unit direction; multiply by shell_radius_m for metres
float32 shell_radius_m
float32 spread_sigma_deg         # simulator only: Gaussian spread of contact force
