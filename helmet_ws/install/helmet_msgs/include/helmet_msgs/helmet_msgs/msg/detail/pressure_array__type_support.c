// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from helmet_msgs:msg/PressureArray.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "helmet_msgs/msg/detail/pressure_array__rosidl_typesupport_introspection_c.h"
#include "helmet_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "helmet_msgs/msg/detail/pressure_array__functions.h"
#include "helmet_msgs/msg/detail/pressure_array__struct.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/header.h"
// Member `header`
#include "std_msgs/msg/detail/header__rosidl_typesupport_introspection_c.h"
// Member `pressure_kpa`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

#ifdef __cplusplus
extern "C"
{
#endif

void helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  helmet_msgs__msg__PressureArray__init(message_memory);
}

void helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_fini_function(void * message_memory)
{
  helmet_msgs__msg__PressureArray__fini(message_memory);
}

size_t helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__size_function__PressureArray__pressure_kpa(
  const void * untyped_member)
{
  const rosidl_runtime_c__float__Sequence * member =
    (const rosidl_runtime_c__float__Sequence *)(untyped_member);
  return member->size;
}

const void * helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_const_function__PressureArray__pressure_kpa(
  const void * untyped_member, size_t index)
{
  const rosidl_runtime_c__float__Sequence * member =
    (const rosidl_runtime_c__float__Sequence *)(untyped_member);
  return &member->data[index];
}

void * helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_function__PressureArray__pressure_kpa(
  void * untyped_member, size_t index)
{
  rosidl_runtime_c__float__Sequence * member =
    (rosidl_runtime_c__float__Sequence *)(untyped_member);
  return &member->data[index];
}

void helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__fetch_function__PressureArray__pressure_kpa(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const float * item =
    ((const float *)
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_const_function__PressureArray__pressure_kpa(untyped_member, index));
  float * value =
    (float *)(untyped_value);
  *value = *item;
}

void helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__assign_function__PressureArray__pressure_kpa(
  void * untyped_member, size_t index, const void * untyped_value)
{
  float * item =
    ((float *)
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_function__PressureArray__pressure_kpa(untyped_member, index));
  const float * value =
    (const float *)(untyped_value);
  *item = *value;
}

bool helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__resize_function__PressureArray__pressure_kpa(
  void * untyped_member, size_t size)
{
  rosidl_runtime_c__float__Sequence * member =
    (rosidl_runtime_c__float__Sequence *)(untyped_member);
  rosidl_runtime_c__float__Sequence__fini(member);
  return rosidl_runtime_c__float__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_member_array[2] = {
  {
    "header",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__PressureArray, header),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "pressure_kpa",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_FLOAT,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__PressureArray, pressure_kpa),  // bytes offset in struct
    NULL,  // default value
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__size_function__PressureArray__pressure_kpa,  // size() function pointer
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_const_function__PressureArray__pressure_kpa,  // get_const(index) function pointer
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__get_function__PressureArray__pressure_kpa,  // get(index) function pointer
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__fetch_function__PressureArray__pressure_kpa,  // fetch(index, &value) function pointer
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__assign_function__PressureArray__pressure_kpa,  // assign(index, value) function pointer
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__resize_function__PressureArray__pressure_kpa  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_members = {
  "helmet_msgs__msg",  // message namespace
  "PressureArray",  // message name
  2,  // number of fields
  sizeof(helmet_msgs__msg__PressureArray),
  false,  // has_any_key_member_
  helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_member_array,  // message members
  helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_init_function,  // function to initialize message memory (memory has to be allocated)
  helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_type_support_handle = {
  0,
  &helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_members,
  get_message_typesupport_handle_function,
  &helmet_msgs__msg__PressureArray__get_type_hash,
  &helmet_msgs__msg__PressureArray__get_type_description,
  &helmet_msgs__msg__PressureArray__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_helmet_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, helmet_msgs, msg, PressureArray)() {
  helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Header)();
  if (!helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_type_support_handle.typesupport_identifier) {
    helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &helmet_msgs__msg__PressureArray__rosidl_typesupport_introspection_c__PressureArray_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
