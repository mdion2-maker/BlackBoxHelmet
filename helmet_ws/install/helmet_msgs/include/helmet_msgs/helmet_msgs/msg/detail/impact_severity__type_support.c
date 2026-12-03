// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "helmet_msgs/msg/detail/impact_severity__rosidl_typesupport_introspection_c.h"
#include "helmet_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "helmet_msgs/msg/detail/impact_severity__functions.h"
#include "helmet_msgs/msg/detail/impact_severity__struct.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/header.h"
// Member `header`
#include "std_msgs/msg/detail/header__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  helmet_msgs__msg__ImpactSeverity__init(message_memory);
}

void helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_fini_function(void * message_memory)
{
  helmet_msgs__msg__ImpactSeverity__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_member_array[9] = {
  {
    "header",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, header),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "num_impacts",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, num_impacts),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "peak_linear_g",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, peak_linear_g),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "peak_rot_accel_rad_s2",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, peak_rot_accel_rad_s2),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "hic15",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, hic15),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "severity_index",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, severity_index),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "bric",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, bric),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "icp_coup_kpa",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, icp_coup_kpa),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "severity_class",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactSeverity, severity_class),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_members = {
  "helmet_msgs__msg",  // message namespace
  "ImpactSeverity",  // message name
  9,  // number of fields
  sizeof(helmet_msgs__msg__ImpactSeverity),
  false,  // has_any_key_member_
  helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_member_array,  // message members
  helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_init_function,  // function to initialize message memory (memory has to be allocated)
  helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_type_support_handle = {
  0,
  &helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_members,
  get_message_typesupport_handle_function,
  &helmet_msgs__msg__ImpactSeverity__get_type_hash,
  &helmet_msgs__msg__ImpactSeverity__get_type_description,
  &helmet_msgs__msg__ImpactSeverity__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_helmet_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, helmet_msgs, msg, ImpactSeverity)() {
  helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Header)();
  if (!helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_type_support_handle.typesupport_identifier) {
    helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &helmet_msgs__msg__ImpactSeverity__rosidl_typesupport_introspection_c__ImpactSeverity_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
