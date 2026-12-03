// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from helmet_msgs:msg/PressureArray.idl
// generated code does not contain a copyright notice
#include "helmet_msgs/msg/detail/pressure_array__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"
// Member `pressure_kpa`
#include "rosidl_runtime_c/primitives_sequence_functions.h"

bool
helmet_msgs__msg__PressureArray__init(helmet_msgs__msg__PressureArray * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    helmet_msgs__msg__PressureArray__fini(msg);
    return false;
  }
  // pressure_kpa
  if (!rosidl_runtime_c__float__Sequence__init(&msg->pressure_kpa, 0)) {
    helmet_msgs__msg__PressureArray__fini(msg);
    return false;
  }
  return true;
}

void
helmet_msgs__msg__PressureArray__fini(helmet_msgs__msg__PressureArray * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // pressure_kpa
  rosidl_runtime_c__float__Sequence__fini(&msg->pressure_kpa);
}

bool
helmet_msgs__msg__PressureArray__are_equal(const helmet_msgs__msg__PressureArray * lhs, const helmet_msgs__msg__PressureArray * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__are_equal(
      &(lhs->header), &(rhs->header)))
  {
    return false;
  }
  // pressure_kpa
  if (!rosidl_runtime_c__float__Sequence__are_equal(
      &(lhs->pressure_kpa), &(rhs->pressure_kpa)))
  {
    return false;
  }
  return true;
}

bool
helmet_msgs__msg__PressureArray__copy(
  const helmet_msgs__msg__PressureArray * input,
  helmet_msgs__msg__PressureArray * output)
{
  if (!input || !output) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__copy(
      &(input->header), &(output->header)))
  {
    return false;
  }
  // pressure_kpa
  if (!rosidl_runtime_c__float__Sequence__copy(
      &(input->pressure_kpa), &(output->pressure_kpa)))
  {
    return false;
  }
  return true;
}

helmet_msgs__msg__PressureArray *
helmet_msgs__msg__PressureArray__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__PressureArray * msg = (helmet_msgs__msg__PressureArray *)allocator.allocate(sizeof(helmet_msgs__msg__PressureArray), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(helmet_msgs__msg__PressureArray));
  bool success = helmet_msgs__msg__PressureArray__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
helmet_msgs__msg__PressureArray__destroy(helmet_msgs__msg__PressureArray * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    helmet_msgs__msg__PressureArray__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
helmet_msgs__msg__PressureArray__Sequence__init(helmet_msgs__msg__PressureArray__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__PressureArray * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(helmet_msgs__msg__PressureArray)) {
      return false;
    }
    data = (helmet_msgs__msg__PressureArray *)allocator.zero_allocate(size, sizeof(helmet_msgs__msg__PressureArray), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = helmet_msgs__msg__PressureArray__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        helmet_msgs__msg__PressureArray__fini(&data[i - 1]);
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
helmet_msgs__msg__PressureArray__Sequence__fini(helmet_msgs__msg__PressureArray__Sequence * array)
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
      helmet_msgs__msg__PressureArray__fini(&array->data[i]);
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

helmet_msgs__msg__PressureArray__Sequence *
helmet_msgs__msg__PressureArray__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__PressureArray__Sequence * array = (helmet_msgs__msg__PressureArray__Sequence *)allocator.allocate(sizeof(helmet_msgs__msg__PressureArray__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = helmet_msgs__msg__PressureArray__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
helmet_msgs__msg__PressureArray__Sequence__destroy(helmet_msgs__msg__PressureArray__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    helmet_msgs__msg__PressureArray__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
helmet_msgs__msg__PressureArray__Sequence__are_equal(const helmet_msgs__msg__PressureArray__Sequence * lhs, const helmet_msgs__msg__PressureArray__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!helmet_msgs__msg__PressureArray__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
helmet_msgs__msg__PressureArray__Sequence__copy(
  const helmet_msgs__msg__PressureArray__Sequence * input,
  helmet_msgs__msg__PressureArray__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(helmet_msgs__msg__PressureArray)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(helmet_msgs__msg__PressureArray);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    helmet_msgs__msg__PressureArray * data =
      (helmet_msgs__msg__PressureArray *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!helmet_msgs__msg__PressureArray__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          helmet_msgs__msg__PressureArray__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!helmet_msgs__msg__PressureArray__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
