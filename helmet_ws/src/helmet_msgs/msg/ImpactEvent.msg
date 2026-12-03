# Detected impact event (/impact/trigger = preliminary, /impact/event = final).
uint8 STAGE_PRELIMINARY=0
uint8 STAGE_FINAL=1
uint8 SEVERITY_NONE=0
uint8 SEVERITY_LOW=1
uint8 SEVERITY_MODERATE=2
uint8 SEVERITY_SEVERE=3
uint8 WORN_UNKNOWN=0
uint8 WORN_YES=1
uint8 WORN_NO=2

std_msgs/Header header              # stamp = trigger time, frame_id = head
uint32 event_id
uint8 stage
builtin_interfaces/Time onset       # first-hit onset (10 % of peak crossing)
builtin_interfaces/Time peak        # worst hit peak
builtin_interfaces/Time end         # last hit end
builtin_interfaces/Time window_start  # onset - pre (2 s)
builtin_interfaces/Time window_end    # last hit end + post (2 s)
float64 detection_latency_s         # trigger - onset
uint16 n_hits
float64[] hit_onsets_s              # relative to onset
float64[] hit_peaks_g

# metrics (a in g, w in rad/s) -- worst over all hits
float64 peak_linear_accel_g
float64 peak_angular_velocity
float64 peak_angular_accel
float64 duration_s                  # half-sine-equivalent duration of the worst hit
float64 hic15
float64 hic15_t1_s                  # absolute times of the HIC window
float64 hic15_t2_s
float64 gsi
float64 bric
geometry_msgs/Vector3 omega_peaks   # per-axis peak |w| used by BrIC
geometry_msgs/Vector3 direction     # unit linear-accel direction at peak, head frame
geometry_msgs/Vector3 location_estimate  # IMU-based contact point estimate (= -direction)
float64 risk_ais2                   # HIC15 injury-risk curves (approximate)
float64 risk_ais3
float64 risk_ais4

uint8 severity
string severity_label
string[] severity_reasons

# sensor status
bool used_high_g
bool lowg_saturated
bool highg_saturated
bool gyro_saturated
float64 lowg_peak_g
float64 highg_peak_g

# false-impact rejection
uint8 worn
float64 fsr_baseline_n
float64 fsr_peak_n
bool fsr_contact
bool free_fall
float64 free_fall_s
bool rejected
string[] rejection_reasons
string classification     # head_impact | dropped_helmet | unworn_impact | sensor_glitch | ...

float64 trigger_threshold_g
