// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_severity.h"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_H_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Constant 'SEVERITY_NONE'.
enum
{
  helmet_msgs__msg__ImpactSeverity__SEVERITY_NONE = 0
};

/// Constant 'SEVERITY_MINOR'.
enum
{
  helmet_msgs__msg__ImpactSeverity__SEVERITY_MINOR = 1
};

/// Constant 'SEVERITY_MODERATE'.
enum
{
  helmet_msgs__msg__ImpactSeverity__SEVERITY_MODERATE = 2
};

/// Constant 'SEVERITY_SEVERE'.
enum
{
  helmet_msgs__msg__ImpactSeverity__SEVERITY_SEVERE = 3
};

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"

/// Struct defined in msg/ImpactSeverity in the package helmet_msgs.
/**
  * Head-injury summary computed from the IMU over a recent window.
 */
typedef struct helmet_msgs__msg__ImpactSeverity
{
  std_msgs__msg__Header header;
  /// impacts in the latest ImpactArray
  uint8_t num_impacts;
  /// peak linear acceleration magnitude (gravity removed), g
  float peak_linear_g;
  /// peak angular acceleration magnitude, rad/s^2
  float peak_rot_accel_rad_s2;
  /// Head Injury Criterion with a 15 ms maximum window
  float hic15;
  /// Gadd Severity Index, integral of a^2.5 dt
  float severity_index;
  /// Brain Injury Criterion from angular velocity (rotation)
  float bric;
  /// estimated coup intracranial (hydrostatic) pressure, kPa
  /// (at the head point under the strongest impact)
  float icp_coup_kpa;
  /// 0 none, 1 minor, 2 moderate, 3 severe (worst of all metrics)
  uint8_t severity_class;
} helmet_msgs__msg__ImpactSeverity;

// Struct for a sequence of helmet_msgs__msg__ImpactSeverity.
typedef struct helmet_msgs__msg__ImpactSeverity__Sequence
{
  helmet_msgs__msg__ImpactSeverity * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} helmet_msgs__msg__ImpactSeverity__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_H_
