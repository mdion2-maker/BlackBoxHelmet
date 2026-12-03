// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "helmet_msgs/msg/detail/impact__rosidl_typesupport_introspection_c.h"
#include "helmet_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "helmet_msgs/msg/detail/impact__functions.h"
#include "helmet_msgs/msg/detail/impact__struct.h"


// Include directives for member types
// Member `location`
#include "geometry_msgs/msg/point.h"
// Member `location`
#include "geometry_msgs/msg/detail/point__rosidl_typesupport_introspection_c.h"
// Member `direction`
#include "geometry_msgs/msg/vector3.h"
// Member `direction`
#include "geometry_msgs/msg/detail/vector3__rosidl_typesupport_introspection_c.h"
// Member `sensor_ids`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

#ifdef __cplusplus
extern "C"
{
#endif

void helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  helmet_msgs__msg__Impact__init(message_memory);
}

void helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_fini_function(void * message_memory)
{
  helmet_msgs__msg__Impact__fini(message_memory);
}

size_t helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__size_function__Impact__sensor_ids(
  const void * untyped_member)
{
  const rosidl_runtime_c__uint8__Sequence * member =
    (const rosidl_runtime_c__uint8__Sequence *)(untyped_member);
  return member->size;
}

const void * helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_const_function__Impact__sensor_ids(
  const void * untyped_member, size_t index)
{
  const rosidl_runtime_c__uint8__Sequence * member =
    (const rosidl_runtime_c__uint8__Sequence *)(untyped_member);
  return &member->data[index];
}

void * helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_function__Impact__sensor_ids(
  void * untyped_member, size_t index)
{
  rosidl_runtime_c__uint8__Sequence * member =
    (rosidl_runtime_c__uint8__Sequence *)(untyped_member);
  return &member->data[index];
}

void helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__fetch_function__Impact__sensor_ids(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const uint8_t * item =
    ((const uint8_t *)
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_const_function__Impact__sensor_ids(untyped_member, index));
  uint8_t * value =
    (uint8_t *)(untyped_value);
  *value = *item;
}

void helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__assign_function__Impact__sensor_ids(
  void * untyped_member, size_t index, const void * untyped_value)
{
  uint8_t * item =
    ((uint8_t *)
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_function__Impact__sensor_ids(untyped_member, index));
  const uint8_t * value =
    (const uint8_t *)(untyped_value);
  *item = *value;
}

bool helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__resize_function__Impact__sensor_ids(
  void * untyped_member, size_t size)
{
  rosidl_runtime_c__uint8__Sequence * member =
    (rosidl_runtime_c__uint8__Sequence *)(untyped_member);
  rosidl_runtime_c__uint8__Sequence__fini(member);
  return rosidl_runtime_c__uint8__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_member_array[8] = {
  {
    "id",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, id),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "location",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, location),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "direction",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, direction),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "magnitude_n",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, magnitude_n),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "normal_n",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, normal_n),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "tangential_n",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, tangential_n),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "peak_pressure_kpa",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, peak_pressure_kpa),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "sensor_ids",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_UINT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__Impact, sensor_ids),  // bytes offset in struct
    NULL,  // default value
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__size_function__Impact__sensor_ids,  // size() function pointer
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_const_function__Impact__sensor_ids,  // get_const(index) function pointer
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__get_function__Impact__sensor_ids,  // get(index) function pointer
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__fetch_function__Impact__sensor_ids,  // fetch(index, &value) function pointer
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__assign_function__Impact__sensor_ids,  // assign(index, value) function pointer
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__resize_function__Impact__sensor_ids  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_members = {
  "helmet_msgs__msg",  // message namespace
  "Impact",  // message name
  8,  // number of fields
  sizeof(helmet_msgs__msg__Impact),
  false,  // has_any_key_member_
  helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_member_array,  // message members
  helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_init_function,  // function to initialize message memory (memory has to be allocated)
  helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_type_support_handle = {
  0,
  &helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_members,
  get_message_typesupport_handle_function,
  &helmet_msgs__msg__Impact__get_type_hash,
  &helmet_msgs__msg__Impact__get_type_description,
  &helmet_msgs__msg__Impact__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_helmet_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, helmet_msgs, msg, Impact)() {
  helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_member_array[1].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, geometry_msgs, msg, Point)();
  helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_member_array[2].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, geometry_msgs, msg, Vector3)();
  if (!helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_type_support_handle.typesupport_identifier) {
    helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &helmet_msgs__msg__Impact__rosidl_typesupport_introspection_c__Impact_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
