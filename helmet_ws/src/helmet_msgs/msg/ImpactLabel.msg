# True impact (or glitch) injected by the simulator, for scoring detection.
uint32 id
string kind                 # head_impact | drop_impact | tap | road_bump | glitch
bool should_detect          # worn head impact with true peak >= label floor (10 g)
bool dont_care              # worn head impact just under the floor: neither TP nor FN
bool worn
bool contact
builtin_interfaces/Time onset
builtin_interfaces/Time peak
float64 duration_s
float64 peak_linear_accel_g
float64 peak_angular_velocity     # rad/s
float64 peak_angular_accel        # rad/s^2
float64 hic15
float64 gsi
float64 bric
uint8 severity                    # 0 none, 1 low, 2 moderate, 3 severe
string severity_label
geometry_msgs/Vector3 direction   # head-frame unit vector of linear accel at peak
geometry_msgs/Point location      # head-frame unit vector of the contact point
float64 azimuth_deg
float64 elevation_deg
float64 contact_force_n
float64 contact_normal_force_n      # part pushing into the shell (along -location), N
float64 contact_tangential_force_n  # sliding / friction part along the shell, N
float64 delta_v_mps
