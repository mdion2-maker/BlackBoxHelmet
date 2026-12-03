// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_array.h"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_H_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_H_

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
// Member 'impacts'
#include "helmet_msgs/msg/detail/impact__struct.h"

/// Struct defined in msg/ImpactArray in the package helmet_msgs.
/**
  * All impacts found in one PressureArray sample (empty when nothing is hitting the helmet).
 */
typedef struct helmet_msgs__msg__ImpactArray
{
  std_msgs__msg__Header header;
  helmet_msgs__msg__Impact__Sequence impacts;
} helmet_msgs__msg__ImpactArray;

// Struct for a sequence of helmet_msgs__msg__ImpactArray.
typedef struct helmet_msgs__msg__ImpactArray__Sequence
{
  helmet_msgs__msg__ImpactArray * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} helmet_msgs__msg__ImpactArray__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_H_
