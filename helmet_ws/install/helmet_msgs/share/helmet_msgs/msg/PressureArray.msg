# One sample of every pressure sensor on the helmet shell.
# pressure_kpa[i] is the reading from sensor ID i, as defined in
# helmet_impact/config/sensor_layout.yaml.
std_msgs/Header header
float32[] pressure_kpa
