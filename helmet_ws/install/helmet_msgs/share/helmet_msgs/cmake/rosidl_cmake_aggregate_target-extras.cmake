# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target helmet_msgs::helmet_msgs
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${helmet_msgs_TARGETS}.
if(helmet_msgs_TARGETS AND NOT TARGET helmet_msgs::helmet_msgs)
  add_library(helmet_msgs::helmet_msgs INTERFACE IMPORTED)
  set_target_properties(helmet_msgs::helmet_msgs PROPERTIES
    INTERFACE_LINK_LIBRARIES "${helmet_msgs_TARGETS}")
endif()
