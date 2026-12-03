// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "helmet_msgs/msg/detail/impact_array__rosidl_typesupport_introspection_c.h"
#include "helmet_msgs/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "helmet_msgs/msg/detail/impact_array__functions.h"
#include "helmet_msgs/msg/detail/impact_array__struct.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/header.h"
// Member `header`
#include "std_msgs/msg/detail/header__rosidl_typesupport_introspection_c.h"
// Member `impacts`
#include "helmet_msgs/msg/impact.h"
// Member `impacts`
#include "helmet_msgs/msg/detail/impact__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  helmet_msgs__msg__ImpactArray__init(message_memory);
}

void helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_fini_function(void * message_memory)
{
  helmet_msgs__msg__ImpactArray__fini(message_memory);
}

size_t helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__size_function__ImpactArray__impacts(
  const void * untyped_member)
{
  const helmet_msgs__msg__Impact__Sequence * member =
    (const helmet_msgs__msg__Impact__Sequence *)(untyped_member);
  return member->size;
}

const void * helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_const_function__ImpactArray__impacts(
  const void * untyped_member, size_t index)
{
  const helmet_msgs__msg__Impact__Sequence * member =
    (const helmet_msgs__msg__Impact__Sequence *)(untyped_member);
  return &member->data[index];
}

void * helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_function__ImpactArray__impacts(
  void * untyped_member, size_t index)
{
  helmet_msgs__msg__Impact__Sequence * member =
    (helmet_msgs__msg__Impact__Sequence *)(untyped_member);
  return &member->data[index];
}

void helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__fetch_function__ImpactArray__impacts(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const helmet_msgs__msg__Impact * item =
    ((const helmet_msgs__msg__Impact *)
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_const_function__ImpactArray__impacts(untyped_member, index));
  helmet_msgs__msg__Impact * value =
    (helmet_msgs__msg__Impact *)(untyped_value);
  *value = *item;
}

void helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__assign_function__ImpactArray__impacts(
  void * untyped_member, size_t index, const void * untyped_value)
{
  helmet_msgs__msg__Impact * item =
    ((helmet_msgs__msg__Impact *)
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_function__ImpactArray__impacts(untyped_member, index));
  const helmet_msgs__msg__Impact * value =
    (const helmet_msgs__msg__Impact *)(untyped_value);
  *item = *value;
}

bool helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__resize_function__ImpactArray__impacts(
  void * untyped_member, size_t size)
{
  helmet_msgs__msg__Impact__Sequence * member =
    (helmet_msgs__msg__Impact__Sequence *)(untyped_member);
  helmet_msgs__msg__Impact__Sequence__fini(member);
  return helmet_msgs__msg__Impact__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_member_array[2] = {
  {
    "header",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactArray, header),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "impacts",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(helmet_msgs__msg__ImpactArray, impacts),  // bytes offset in struct
    NULL,  // default value
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__size_function__ImpactArray__impacts,  // size() function pointer
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_const_function__ImpactArray__impacts,  // get_const(index) function pointer
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__get_function__ImpactArray__impacts,  // get(index) function pointer
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__fetch_function__ImpactArray__impacts,  // fetch(index, &value) function pointer
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__assign_function__ImpactArray__impacts,  // assign(index, value) function pointer
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__resize_function__ImpactArray__impacts  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_members = {
  "helmet_msgs__msg",  // message namespace
  "ImpactArray",  // message name
  2,  // number of fields
  sizeof(helmet_msgs__msg__ImpactArray),
  false,  // has_any_key_member_
  helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_member_array,  // message members
  helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_init_function,  // function to initialize message memory (memory has to be allocated)
  helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_type_support_handle = {
  0,
  &helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_members,
  get_message_typesupport_handle_function,
  &helmet_msgs__msg__ImpactArray__get_type_hash,
  &helmet_msgs__msg__ImpactArray__get_type_description,
  &helmet_msgs__msg__ImpactArray__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_helmet_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, helmet_msgs, msg, ImpactArray)() {
  helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Header)();
  helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_member_array[1].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, helmet_msgs, msg, Impact)();
  if (!helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_type_support_handle.typesupport_identifier) {
    helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &helmet_msgs__msg__ImpactArray__rosidl_typesupport_introspection_c__ImpactArray_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif
