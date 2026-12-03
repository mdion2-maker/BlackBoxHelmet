// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact.h"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_H_
#define HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

// Include directives for member types
// Member 'location'
#include "geometry_msgs/msg/detail/point__struct.h"
// Member 'direction'
#include "geometry_msgs/msg/detail/vector3__struct.h"
// Member 'sensor_ids'
#include "rosidl_runtime_c/primitives_sequence.h"

/// Struct defined in msg/Impact in the package helmet_msgs.
/**
  * A single impact found by clustering neighbouring active pressure sensors.
 */
typedef struct helmet_msgs__msg__Impact
{
  /// stays the same across frames while the impact lasts
  uint8_t id;
  /// pressure-weighted centroid, helmet frame (origin = head center), m
  geometry_msgs__msg__Point location;
  /// unit vector of the total applied force, world frame
  geometry_msgs__msg__Vector3 direction;
  /// total force, N = |normal + tangential|
  double magnitude_n;
  /// normal force from the pressure array, N (sum of pressure * area)
  double normal_n;
  /// tangential (friction) force from gyro torque, N (Fuss et al. 2024);
  /// 0 when more than one impact is active
  double tangential_n;
  /// highest single-sensor reading in the cluster
  float peak_pressure_kpa;
  /// sensors that make up this impact
  rosidl_runtime_c__uint8__Sequence sensor_ids;
} helmet_msgs__msg__Impact;

// Struct for a sequence of helmet_msgs__msg__Impact.
typedef struct helmet_msgs__msg__Impact__Sequence
{
  helmet_msgs__msg__Impact * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} helmet_msgs__msg__Impact__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_H_
