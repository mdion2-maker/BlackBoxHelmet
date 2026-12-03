# A single impact found by clustering neighbouring active pressure sensors.
uint8 id                         # stays the same across frames while the impact lasts
geometry_msgs/Point location     # pressure-weighted centroid, helmet frame (origin = head center), m
geometry_msgs/Vector3 direction  # unit vector of the total applied force, world frame
float64 magnitude_n              # total force, N = |normal + tangential|
float64 normal_n                 # normal force from the pressure array, N (sum of pressure * area)
float64 tangential_n             # tangential (friction) force from gyro torque, N (Fuss et al. 2024);
                                 # 0 when more than one impact is active
float32 peak_pressure_kpa        # highest single-sensor reading in the cluster
uint8[] sensor_ids               # sensors that make up this impact
