# Head-injury summary computed from the IMU over a recent window.
std_msgs/Header header
uint8 num_impacts       # impacts in the latest ImpactArray
float32 peak_linear_g   # peak linear acceleration magnitude (gravity removed), g
float32 peak_rot_accel_rad_s2  # peak angular acceleration magnitude, rad/s^2
float32 hic15           # Head Injury Criterion with a 15 ms maximum window
float32 severity_index  # Gadd Severity Index, integral of a^2.5 dt
float32 bric            # Brain Injury Criterion from angular velocity (rotation)
float32 icp_coup_kpa    # estimated coup intracranial (hydrostatic) pressure, kPa
                        # (at the head point under the strongest impact)
uint8 severity_class    # 0 none, 1 minor, 2 moderate, 3 severe (worst of all metrics)

uint8 SEVERITY_NONE=0
uint8 SEVERITY_MINOR=1
uint8 SEVERITY_MODERATE=2
uint8 SEVERITY_SEVERE=3
