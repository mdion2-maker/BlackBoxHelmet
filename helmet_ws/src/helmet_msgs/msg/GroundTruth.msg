# Simulator ground truth at the sensor rate (/ground_truth/state).
std_msgs/Header header                    # frame_id = world (ENU)
geometry_msgs/Quaternion orientation      # head -> world
geometry_msgs/Vector3 position            # world, m (head CG)
geometry_msgs/Vector3 velocity            # world, m/s
geometry_msgs/Vector3 linear_accel_world  # world, m/s^2, kinematic (gravity NOT included)
geometry_msgs/Vector3 linear_accel_body   # head frame, m/s^2, kinematic
geometry_msgs/Vector3 angular_velocity    # head frame, rad/s
geometry_msgs/Vector3 angular_accel       # head frame, rad/s^2
geometry_msgs/Vector3 gyro_bias           # true gyro bias, rad/s (for EKF evaluation)
bool worn
string phase
int32 active_impact_id                    # -1 if no pulse is active
