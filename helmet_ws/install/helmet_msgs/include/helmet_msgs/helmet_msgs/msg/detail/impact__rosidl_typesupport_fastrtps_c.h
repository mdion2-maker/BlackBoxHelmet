// generated from rosidl_typesupport_fastrtps_c/resource/idl__rosidl_typesupport_fastrtps_c.h.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice
#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_
#define HELMET_MSGS__MSG__DETAIL__IMPACT__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_


#include <stddef.h>
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_interface/macros.h"
#include "helmet_msgs/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "helmet_msgs/msg/detail/impact__struct.h"
#include "fastcdr/Cdr.h"

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_serialize_helmet_msgs__msg__Impact(
  const helmet_msgs__msg__Impact * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_deserialize_helmet_msgs__msg__Impact(
  eprosima::fastcdr::Cdr &,
  helmet_msgs__msg__Impact * ros_message);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t get_serialized_size_helmet_msgs__msg__Impact(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t max_serialized_size_helmet_msgs__msg__Impact(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_serialize_key_helmet_msgs__msg__Impact(
  const helmet_msgs__msg__Impact * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t get_serialized_size_key_helmet_msgs__msg__Impact(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t max_serialized_size_key_helmet_msgs__msg__Impact(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, helmet_msgs, msg, Impact)();

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_
