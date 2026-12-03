// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice
#include "helmet_msgs/msg/detail/impact_array__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"
// Member `impacts`
#include "helmet_msgs/msg/detail/impact__functions.h"

bool
helmet_msgs__msg__ImpactArray__init(helmet_msgs__msg__ImpactArray * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    helmet_msgs__msg__ImpactArray__fini(msg);
    return false;
  }
  // impacts
  if (!helmet_msgs__msg__Impact__Sequence__init(&msg->impacts, 0)) {
    helmet_msgs__msg__ImpactArray__fini(msg);
    return false;
  }
  return true;
}

void
helmet_msgs__msg__ImpactArray__fini(helmet_msgs__msg__ImpactArray * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // impacts
  helmet_msgs__msg__Impact__Sequence__fini(&msg->impacts);
}

bool
helmet_msgs__msg__ImpactArray__are_equal(const helmet_msgs__msg__ImpactArray * lhs, const helmet_msgs__msg__ImpactArray * rhs)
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
  // impacts
  if (!helmet_msgs__msg__Impact__Sequence__are_equal(
      &(lhs->impacts), &(rhs->impacts)))
  {
    return false;
  }
  return true;
}

bool
helmet_msgs__msg__ImpactArray__copy(
  const helmet_msgs__msg__ImpactArray * input,
  helmet_msgs__msg__ImpactArray * output)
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
  // impacts
  if (!helmet_msgs__msg__Impact__Sequence__copy(
      &(input->impacts), &(output->impacts)))
  {
    return false;
  }
  return true;
}

helmet_msgs__msg__ImpactArray *
helmet_msgs__msg__ImpactArray__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactArray * msg = (helmet_msgs__msg__ImpactArray *)allocator.allocate(sizeof(helmet_msgs__msg__ImpactArray), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(helmet_msgs__msg__ImpactArray));
  bool success = helmet_msgs__msg__ImpactArray__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
helmet_msgs__msg__ImpactArray__destroy(helmet_msgs__msg__ImpactArray * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    helmet_msgs__msg__ImpactArray__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
helmet_msgs__msg__ImpactArray__Sequence__init(helmet_msgs__msg__ImpactArray__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactArray * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(helmet_msgs__msg__ImpactArray)) {
      return false;
    }
    data = (helmet_msgs__msg__ImpactArray *)allocator.zero_allocate(size, sizeof(helmet_msgs__msg__ImpactArray), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = helmet_msgs__msg__ImpactArray__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        helmet_msgs__msg__ImpactArray__fini(&data[i - 1]);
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
helmet_msgs__msg__ImpactArray__Sequence__fini(helmet_msgs__msg__ImpactArray__Sequence * array)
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
      helmet_msgs__msg__ImpactArray__fini(&array->data[i]);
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

helmet_msgs__msg__ImpactArray__Sequence *
helmet_msgs__msg__ImpactArray__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactArray__Sequence * array = (helmet_msgs__msg__ImpactArray__Sequence *)allocator.allocate(sizeof(helmet_msgs__msg__ImpactArray__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = helmet_msgs__msg__ImpactArray__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
helmet_msgs__msg__ImpactArray__Sequence__destroy(helmet_msgs__msg__ImpactArray__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    helmet_msgs__msg__ImpactArray__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
helmet_msgs__msg__ImpactArray__Sequence__are_equal(const helmet_msgs__msg__ImpactArray__Sequence * lhs, const helmet_msgs__msg__ImpactArray__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!helmet_msgs__msg__ImpactArray__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
helmet_msgs__msg__ImpactArray__Sequence__copy(
  const helmet_msgs__msg__ImpactArray__Sequence * input,
  helmet_msgs__msg__ImpactArray__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(helmet_msgs__msg__ImpactArray)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(helmet_msgs__msg__ImpactArray);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    helmet_msgs__msg__ImpactArray * data =
      (helmet_msgs__msg__ImpactArray *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!helmet_msgs__msg__ImpactArray__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          helmet_msgs__msg__ImpactArray__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!helmet_msgs__msg__ImpactArray__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
