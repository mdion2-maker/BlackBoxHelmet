# EMS alert stub (/alert/ems). Nothing is ever actually sent.
std_msgs/Header header
uint32 event_id
string status          # PENDING | CANCELLED | DISPATCHED
string severity_label
float64 countdown_s    # seconds left to cancel (PENDING)
string[] reasons
string posture         # from gravity at rest, e.g. "lying on left side"
float64 hic15
float64 bric
float64 peak_linear_accel_g
builtin_interfaces/Time impact_time
float64 latitude       # NaN: no GPS in the simulation
float64 longitude
string message
