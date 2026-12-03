// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice
#include "helmet_msgs/msg/detail/impact__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `location`
#include "geometry_msgs/msg/detail/point__functions.h"
// Member `direction`
#include "geometry_msgs/msg/detail/vector3__functions.h"
// Member `sensor_ids`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

bool
helmet_msgs__msg__Impact__init(helmet_msgs__msg__Impact * msg)
{
  if (!msg) {
    return false;
  }
  // id
  // location
  if (!geometry_msgs__msg__Point__init(&msg->location)) {
    helmet_msgs__msg__Impact__fini(msg);
    return false;
  }
  // direction
  if (!geometry_msgs__msg__Vector3__init(&msg->direction)) {
    helmet_msgs__msg__Impact__fini(msg);
    return false;
  }
  // magnitude_n
  // normal_n
  // tangential_n
  // peak_pressure_kpa
  // sensor_ids
  if (!rosidl_runtime_c__uint8__Sequence__init(&msg->sensor_ids, 0)) {
    helmet_msgs__msg__Impact__fini(msg);
    return false;
  }
  return true;
}

void
helmet_msgs__msg__Impact__fini(helmet_msgs__msg__Impact * msg)
{
  if (!msg) {
    return;
  }
  // id
  // location
  geometry_msgs__msg__Point__fini(&msg->location);
  // direction
  geometry_msgs__msg__Vector3__fini(&msg->direction);
  // magnitude_n
  // normal_n
  // tangential_n
  // peak_pressure_kpa
  // sensor_ids
  rosidl_runtime_c__uint8__Sequence__fini(&msg->sensor_ids);
}

bool
helmet_msgs__msg__Impact__are_equal(const helmet_msgs__msg__Impact * lhs, const helmet_msgs__msg__Impact * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // id
  if (lhs->id != rhs->id) {
    return false;
  }
  // location
  if (!geometry_msgs__msg__Point__are_equal(
      &(lhs->location), &(rhs->location)))
  {
    return false;
  }
  // direction
  if (!geometry_msgs__msg__Vector3__are_equal(
      &(lhs->direction), &(rhs->direction)))
  {
    return false;
  }
  // magnitude_n
  if (lhs->magnitude_n != rhs->magnitude_n) {
    return false;
  }
  // normal_n
  if (lhs->normal_n != rhs->normal_n) {
    return false;
  }
  // tangential_n
  if (lhs->tangential_n != rhs->tangential_n) {
    return false;
  }
  // peak_pressure_kpa
  if (lhs->peak_pressure_kpa != rhs->peak_pressure_kpa) {
    return false;
  }
  // sensor_ids
  if (!rosidl_runtime_c__uint8__Sequence__are_equal(
      &(lhs->sensor_ids), &(rhs->sensor_ids)))
  {
    return false;
  }
  return true;
}

bool
helmet_msgs__msg__Impact__copy(
  const helmet_msgs__msg__Impact * input,
  helmet_msgs__msg__Impact * output)
{
  if (!input || !output) {
    return false;
  }
  // id
  output->id = input->id;
  // location
  if (!geometry_msgs__msg__Point__copy(
      &(input->location), &(output->location)))
  {
    return false;
  }
  // direction
  if (!geometry_msgs__msg__Vector3__copy(
      &(input->direction), &(output->direction)))
  {
    return false;
  }
  // magnitude_n
  output->magnitude_n = input->magnitude_n;
  // normal_n
  output->normal_n = input->normal_n;
  // tangential_n
  output->tangential_n = input->tangential_n;
  // peak_pressure_kpa
  output->peak_pressure_kpa = input->peak_pressure_kpa;
  // sensor_ids
  if (!rosidl_runtime_c__uint8__Sequence__copy(
      &(input->sensor_ids), &(output->sensor_ids)))
  {
    return false;
  }
  return true;
}

helmet_msgs__msg__Impact *
helmet_msgs__msg__Impact__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__Impact * msg = (helmet_msgs__msg__Impact *)allocator.allocate(sizeof(helmet_msgs__msg__Impact), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(helmet_msgs__msg__Impact));
  bool success = helmet_msgs__msg__Impact__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
helmet_msgs__msg__Impact__destroy(helmet_msgs__msg__Impact * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    helmet_msgs__msg__Impact__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
helmet_msgs__msg__Impact__Sequence__init(helmet_msgs__msg__Impact__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__Impact * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(helmet_msgs__msg__Impact)) {
      return false;
    }
    data = (helmet_msgs__msg__Impact *)allocator.zero_allocate(size, sizeof(helmet_msgs__msg__Impact), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = helmet_msgs__msg__Impact__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        helmet_msgs__msg__Impact__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
helmet_msgs__msg__Impact__Sequence__fini(helmet_msgs__msg__Impact__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      helmet_msgs__msg__Impact__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

helmet_msgs__msg__Impact__Sequence *
helmet_msgs__msg__Impact__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__Impact__Sequence * array = (helmet_msgs__msg__Impact__Sequence *)allocator.allocate(sizeof(helmet_msgs__msg__Impact__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = helmet_msgs__msg__Impact__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
helmet_msgs__msg__Impact__Sequence__destroy(helmet_msgs__msg__Impact__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    helmet_msgs__msg__Impact__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
helmet_msgs__msg__Impact__Sequence__are_equal(const helmet_msgs__msg__Impact__Sequence * lhs, const helmet_msgs__msg__Impact__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!helmet_msgs__msg__Impact__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
helmet_msgs__msg__Impact__Sequence__copy(
  const helmet_msgs__msg__Impact__Sequence * input,
  helmet_msgs__msg__Impact__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(helmet_msgs__msg__Impact)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(helmet_msgs__msg__Impact);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    helmet_msgs__msg__Impact * data =
      (helmet_msgs__msg__Impact *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!helmet_msgs__msg__Impact__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          helmet_msgs__msg__Impact__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!helmet_msgs__msg__Impact__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
