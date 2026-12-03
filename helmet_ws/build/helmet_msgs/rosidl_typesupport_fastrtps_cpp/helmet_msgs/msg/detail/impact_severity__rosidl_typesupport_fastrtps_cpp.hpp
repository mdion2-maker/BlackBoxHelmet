// generated from rosidl_typesupport_fastrtps_cpp/resource/idl__rosidl_typesupport_fastrtps_cpp.hpp.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__ROSIDL_TYPESUPPORT_FASTRTPS_CPP_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__ROSIDL_TYPESUPPORT_FASTRTPS_CPP_HPP_

#include <cstddef>
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_interface/macros.h"
#include "helmet_msgs/msg/rosidl_typesupport_fastrtps_cpp__visibility_control.h"
#include "helmet_msgs/msg/detail/impact_severity__struct.hpp"

#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-parameter"
# ifdef __clang__
#  pragma clang diagnostic ignored "-Wdeprecated-register"
#  pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
# endif
#endif
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif

#include "fastcdr/Cdr.h"

namespace helmet_msgs
{

namespace msg
{

namespace typesupport_fastrtps_cpp
{

bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
cdr_serialize(
  const helmet_msgs::msg::ImpactSeverity & ros_message,
  eprosima::fastcdr::Cdr & cdr);

bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  helmet_msgs::msg::ImpactSeverity & ros_message);

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
get_serialized_size(
  const helmet_msgs::msg::ImpactSeverity & ros_message,
  size_t current_alignment);

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
max_serialized_size_ImpactSeverity(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

bool
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
cdr_serialize_key(
  const helmet_msgs::msg::ImpactSeverity & ros_message,
  eprosima::fastcdr::Cdr &);

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
get_serialized_size_key(
  const helmet_msgs::msg::ImpactSeverity & ros_message,
  size_t current_alignment);

size_t
ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
max_serialized_size_key_ImpactSeverity(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

}  // namespace typesupport_fastrtps_cpp

}  // namespace msg

}  // namespace helmet_msgs

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_FASTRTPS_CPP_PUBLIC_helmet_msgs
const rosidl_message_type_support_t *
  ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_cpp, helmet_msgs, msg, ImpactSeverity)();

#ifdef __cplusplus
}
#endif

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__ROSIDL_TYPESUPPORT_FASTRTPS_CPP_HPP_
