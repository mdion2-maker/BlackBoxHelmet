// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from helmet_msgs:msg/PressureArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/pressure_array.h"


#ifndef HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_H_
#define HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.h"
// Member 'pressure_kpa'
#include "rosidl_runtime_c/primitives_sequence.h"

/// Struct defined in msg/PressureArray in the package helmet_msgs.
/**
  * One sample of every pressure sensor on the helmet shell.
  * pressure_kpa is the reading from sensor ID i, as defined in
  * helmet_impact/config/sensor_layout.yaml.
 */
typedef struct helmet_msgs__msg__PressureArray
{
  std_msgs__msg__Header header;
  rosidl_runtime_c__float__Sequence pressure_kpa;
} helmet_msgs__msg__PressureArray;

// Struct for a sequence of helmet_msgs__msg__PressureArray.
typedef struct helmet_msgs__msg__PressureArray__Sequence
{
  helmet_msgs__msg__PressureArray * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} helmet_msgs__msg__PressureArray__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_H_
