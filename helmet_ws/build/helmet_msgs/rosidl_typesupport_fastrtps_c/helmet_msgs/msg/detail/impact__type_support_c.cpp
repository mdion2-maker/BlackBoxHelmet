// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice
#include "helmet_msgs/msg/detail/impact__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <cstddef>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "helmet_msgs/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "helmet_msgs/msg/detail/impact__struct.h"
#include "helmet_msgs/msg/detail/impact__functions.h"
#include "fastcdr/Cdr.h"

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

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif

#include "geometry_msgs/msg/detail/point__functions.h"  // location
#include "geometry_msgs/msg/detail/vector3__functions.h"  // direction
#include "rosidl_runtime_c/primitives_sequence.h"  // sensor_ids
#include "rosidl_runtime_c/primitives_sequence_functions.h"  // sensor_ids

// forward declare type support functions

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_serialize_geometry_msgs__msg__Point(
  const geometry_msgs__msg__Point * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_deserialize_geometry_msgs__msg__Point(
  eprosima::fastcdr::Cdr & cdr,
  geometry_msgs__msg__Point * ros_message);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t get_serialized_size_geometry_msgs__msg__Point(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t max_serialized_size_geometry_msgs__msg__Point(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_serialize_key_geometry_msgs__msg__Point(
  const geometry_msgs__msg__Point * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t get_serialized_size_key_geometry_msgs__msg__Point(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t max_serialized_size_key_geometry_msgs__msg__Point(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
const rosidl_message_type_support_t *
  ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, geometry_msgs, msg, Point)();

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_serialize_geometry_msgs__msg__Vector3(
  const geometry_msgs__msg__Vector3 * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_deserialize_geometry_msgs__msg__Vector3(
  eprosima::fastcdr::Cdr & cdr,
  geometry_msgs__msg__Vector3 * ros_message);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t get_serialized_size_geometry_msgs__msg__Vector3(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t max_serialized_size_geometry_msgs__msg__Vector3(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
bool cdr_serialize_key_geometry_msgs__msg__Vector3(
  const geometry_msgs__msg__Vector3 * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t get_serialized_size_key_geometry_msgs__msg__Vector3(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
size_t max_serialized_size_key_geometry_msgs__msg__Vector3(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_IMPORT_helmet_msgs
const rosidl_message_type_support_t *
  ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, geometry_msgs, msg, Vector3)();


using _Impact__ros_msg_type = helmet_msgs__msg__Impact;


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_serialize_helmet_msgs__msg__Impact(
  const helmet_msgs__msg__Impact * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: id
  {
    cdr << ros_message->id;
  }

  // Field name: location
  {
    cdr_serialize_geometry_msgs__msg__Point(
      &ros_message->location, cdr);
  }

  // Field name: direction
  {
    cdr_serialize_geometry_msgs__msg__Vector3(
      &ros_message->direction, cdr);
  }

  // Field name: magnitude_n
  {
    cdr << ros_message->magnitude_n;
  }

  // Field name: normal_n
  {
    cdr << ros_message->normal_n;
  }

  // Field name: tangential_n
  {
    cdr << ros_message->tangential_n;
  }

  // Field name: peak_pressure_kpa
  {
    cdr << ros_message->peak_pressure_kpa;
  }

  // Field name: sensor_ids
  {
    size_t size = ros_message->sensor_ids.size;
    auto array_ptr = ros_message->sensor_ids.data;
    cdr << static_cast<uint32_t>(size);
    cdr.serialize_array(array_ptr, size);
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_deserialize_helmet_msgs__msg__Impact(
  eprosima::fastcdr::Cdr & cdr,
  helmet_msgs__msg__Impact * ros_message)
{
  // Field name: id
  {
    cdr >> ros_message->id;
  }

  // Field name: location
  {
    cdr_deserialize_geometry_msgs__msg__Point(cdr, &ros_message->location);
  }

  // Field name: direction
  {
    cdr_deserialize_geometry_msgs__msg__Vector3(cdr, &ros_message->direction);
  }

  // Field name: magnitude_n
  {
    cdr >> ros_message->magnitude_n;
  }

  // Field name: normal_n
  {
    cdr >> ros_message->normal_n;
  }

  // Field name: tangential_n
  {
    cdr >> ros_message->tangential_n;
  }

  // Field name: peak_pressure_kpa
  {
    cdr >> ros_message->peak_pressure_kpa;
  }

  // Field name: sensor_ids
  {
    uint32_t cdrSize;
    cdr >> cdrSize;
    size_t size = static_cast<size_t>(cdrSize);

    // Check there are at least 'size' remaining bytes in the CDR stream before resizing
    auto old_state = cdr.get_state();
    bool correct_size = cdr.jump(size);
    cdr.set_state(old_state);
    if (!correct_size) {
      fprintf(stderr, "sequence size exceeds remaining buffer\n");
      return false;
    }

    if (ros_message->sensor_ids.data) {
      rosidl_runtime_c__uint8__Sequence__fini(&ros_message->sensor_ids);
    }
    if (!rosidl_runtime_c__uint8__Sequence__init(&ros_message->sensor_ids, size)) {
      fprintf(stderr, "failed to create array for field 'sensor_ids'");
      return false;
    }
    auto array_ptr = ros_message->sensor_ids.data;
    cdr.deserialize_array(array_ptr, size);
  }

  return true;
}  // NOLINT(readability/fn_size)


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t get_serialized_size_helmet_msgs__msg__Impact(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _Impact__ros_msg_type * ros_message = static_cast<const _Impact__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: id
  {
    size_t item_size = sizeof(ros_message->id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: location
  current_alignment += get_serialized_size_geometry_msgs__msg__Point(
    &(ros_message->location), current_alignment);

  // Field name: direction
  current_alignment += get_serialized_size_geometry_msgs__msg__Vector3(
    &(ros_message->direction), current_alignment);

  // Field name: magnitude_n
  {
    size_t item_size = sizeof(ros_message->magnitude_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: normal_n
  {
    size_t item_size = sizeof(ros_message->normal_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: tangential_n
  {
    size_t item_size = sizeof(ros_message->tangential_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: peak_pressure_kpa
  {
    size_t item_size = sizeof(ros_message->peak_pressure_kpa);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: sensor_ids
  {
    size_t array_size = ros_message->sensor_ids.size;
    auto array_ptr = ros_message->sensor_ids.data;
    current_alignment += padding +
      eprosima::fastcdr::Cdr::alignment(current_alignment, padding);
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t max_serialized_size_helmet_msgs__msg__Impact(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;

  // Field name: id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: location
  {
    size_t array_size = 1;
    last_member_size = 0;
    for (size_t index = 0; index < array_size; ++index) {
      bool inner_full_bounded;
      bool inner_is_plain;
      size_t inner_size;
      inner_size =
        max_serialized_size_geometry_msgs__msg__Point(
        inner_full_bounded, inner_is_plain, current_alignment);
      last_member_size += inner_size;
      current_alignment += inner_size;
      full_bounded &= inner_full_bounded;
      is_plain &= inner_is_plain;
    }
  }

  // Field name: direction
  {
    size_t array_size = 1;
    last_member_size = 0;
    for (size_t index = 0; index < array_size; ++index) {
      bool inner_full_bounded;
      bool inner_is_plain;
      size_t inner_size;
      inner_size =
        max_serialized_size_geometry_msgs__msg__Vector3(
        inner_full_bounded, inner_is_plain, current_alignment);
      last_member_size += inner_size;
      current_alignment += inner_size;
      full_bounded &= inner_full_bounded;
      is_plain &= inner_is_plain;
    }
  }

  // Field name: magnitude_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: normal_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: tangential_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: peak_pressure_kpa
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: sensor_ids
  {
    size_t array_size = 0;
    full_bounded = false;
    is_plain = false;
    current_alignment += padding +
      eprosima::fastcdr::Cdr::alignment(current_alignment, padding);
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }


  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = helmet_msgs__msg__Impact;
    is_plain =
      (
      offsetof(DataType, sensor_ids) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
bool cdr_serialize_key_helmet_msgs__msg__Impact(
  const helmet_msgs__msg__Impact * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: id
  {
    cdr << ros_message->id;
  }

  // Field name: location
  {
    cdr_serialize_key_geometry_msgs__msg__Point(
      &ros_message->location, cdr);
  }

  // Field name: direction
  {
    cdr_serialize_key_geometry_msgs__msg__Vector3(
      &ros_message->direction, cdr);
  }

  // Field name: magnitude_n
  {
    cdr << ros_message->magnitude_n;
  }

  // Field name: normal_n
  {
    cdr << ros_message->normal_n;
  }

  // Field name: tangential_n
  {
    cdr << ros_message->tangential_n;
  }

  // Field name: peak_pressure_kpa
  {
    cdr << ros_message->peak_pressure_kpa;
  }

  // Field name: sensor_ids
  {
    size_t size = ros_message->sensor_ids.size;
    auto array_ptr = ros_message->sensor_ids.data;
    cdr << static_cast<uint32_t>(size);
    cdr.serialize_array(array_ptr, size);
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t get_serialized_size_key_helmet_msgs__msg__Impact(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _Impact__ros_msg_type * ros_message = static_cast<const _Impact__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;

  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: id
  {
    size_t item_size = sizeof(ros_message->id);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: location
  current_alignment += get_serialized_size_key_geometry_msgs__msg__Point(
    &(ros_message->location), current_alignment);

  // Field name: direction
  current_alignment += get_serialized_size_key_geometry_msgs__msg__Vector3(
    &(ros_message->direction), current_alignment);

  // Field name: magnitude_n
  {
    size_t item_size = sizeof(ros_message->magnitude_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: normal_n
  {
    size_t item_size = sizeof(ros_message->normal_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: tangential_n
  {
    size_t item_size = sizeof(ros_message->tangential_n);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: peak_pressure_kpa
  {
    size_t item_size = sizeof(ros_message->peak_pressure_kpa);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  // Field name: sensor_ids
  {
    size_t array_size = ros_message->sensor_ids.size;
    auto array_ptr = ros_message->sensor_ids.data;
    current_alignment += padding +
      eprosima::fastcdr::Cdr::alignment(current_alignment, padding);
    (void)array_ptr;
    size_t item_size = sizeof(array_ptr[0]);
    current_alignment += array_size * item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_helmet_msgs
size_t max_serialized_size_key_helmet_msgs__msg__Impact(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;
  // Field name: id
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  // Field name: location
  {
    size_t array_size = 1;
    last_member_size = 0;
    for (size_t index = 0; index < array_size; ++index) {
      bool inner_full_bounded;
      bool inner_is_plain;
      size_t inner_size;
      inner_size =
        max_serialized_size_key_geometry_msgs__msg__Point(
        inner_full_bounded, inner_is_plain, current_alignment);
      last_member_size += inner_size;
      current_alignment += inner_size;
      full_bounded &= inner_full_bounded;
      is_plain &= inner_is_plain;
    }
  }

  // Field name: direction
  {
    size_t array_size = 1;
    last_member_size = 0;
    for (size_t index = 0; index < array_size; ++index) {
      bool inner_full_bounded;
      bool inner_is_plain;
      size_t inner_size;
      inner_size =
        max_serialized_size_key_geometry_msgs__msg__Vector3(
        inner_full_bounded, inner_is_plain, current_alignment);
      last_member_size += inner_size;
      current_alignment += inner_size;
      full_bounded &= inner_full_bounded;
      is_plain &= inner_is_plain;
    }
  }

  // Field name: magnitude_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: normal_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: tangential_n
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  // Field name: peak_pressure_kpa
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint32_t);
    current_alignment += array_size * sizeof(uint32_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint32_t));
  }

  // Field name: sensor_ids
  {
    size_t array_size = 0;
    full_bounded = false;
    is_plain = false;
    current_alignment += padding +
      eprosima::fastcdr::Cdr::alignment(current_alignment, padding);
    last_member_size = array_size * sizeof(uint8_t);
    current_alignment += array_size * sizeof(uint8_t);
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = helmet_msgs__msg__Impact;
    is_plain =
      (
      offsetof(DataType, sensor_ids) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}


static bool _Impact__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const helmet_msgs__msg__Impact * ros_message = static_cast<const helmet_msgs__msg__Impact *>(untyped_ros_message);
  (void)ros_message;
  return cdr_serialize_helmet_msgs__msg__Impact(ros_message, cdr);
}

static bool _Impact__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  helmet_msgs__msg__Impact * ros_message = static_cast<helmet_msgs__msg__Impact *>(untyped_ros_message);
  (void)ros_message;
  return cdr_deserialize_helmet_msgs__msg__Impact(cdr, ros_message);
}

static uint32_t _Impact__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_helmet_msgs__msg__Impact(
      untyped_ros_message, 0));
}

static size_t _Impact__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_helmet_msgs__msg__Impact(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_Impact = {
  "helmet_msgs::msg",
  "Impact",
  _Impact__cdr_serialize,
  _Impact__cdr_deserialize,
  _Impact__get_serialized_size,
  _Impact__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _Impact__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_Impact,
  get_message_typesupport_handle_function,
  &helmet_msgs__msg__Impact__get_type_hash,
  &helmet_msgs__msg__Impact__get_type_description,
  &helmet_msgs__msg__Impact__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, helmet_msgs, msg, Impact)() {
  return &_Impact__type_support;
}

#if defined(__cplusplus)
}
#endif
