// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice
#include "helmet_msgs/msg/detail/impact_severity__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"

bool
helmet_msgs__msg__ImpactSeverity__init(helmet_msgs__msg__ImpactSeverity * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    helmet_msgs__msg__ImpactSeverity__fini(msg);
    return false;
  }
  // num_impacts
  // peak_linear_g
  // peak_rot_accel_rad_s2
  // hic15
  // severity_index
  // bric
  // icp_coup_kpa
  // severity_class
  return true;
}

void
helmet_msgs__msg__ImpactSeverity__fini(helmet_msgs__msg__ImpactSeverity * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // num_impacts
  // peak_linear_g
  // peak_rot_accel_rad_s2
  // hic15
  // severity_index
  // bric
  // icp_coup_kpa
  // severity_class
}

bool
helmet_msgs__msg__ImpactSeverity__are_equal(const helmet_msgs__msg__ImpactSeverity * lhs, const helmet_msgs__msg__ImpactSeverity * rhs)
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
  // num_impacts
  if (lhs->num_impacts != rhs->num_impacts) {
    return false;
  }
  // peak_linear_g
  if (lhs->peak_linear_g != rhs->peak_linear_g) {
    return false;
  }
  // peak_rot_accel_rad_s2
  if (lhs->peak_rot_accel_rad_s2 != rhs->peak_rot_accel_rad_s2) {
    return false;
  }
  // hic15
  if (lhs->hic15 != rhs->hic15) {
    return false;
  }
  // severity_index
  if (lhs->severity_index != rhs->severity_index) {
    return false;
  }
  // bric
  if (lhs->bric != rhs->bric) {
    return false;
  }
  // icp_coup_kpa
  if (lhs->icp_coup_kpa != rhs->icp_coup_kpa) {
    return false;
  }
  // severity_class
  if (lhs->severity_class != rhs->severity_class) {
    return false;
  }
  return true;
}

bool
helmet_msgs__msg__ImpactSeverity__copy(
  const helmet_msgs__msg__ImpactSeverity * input,
  helmet_msgs__msg__ImpactSeverity * output)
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
  // num_impacts
  output->num_impacts = input->num_impacts;
  // peak_linear_g
  output->peak_linear_g = input->peak_linear_g;
  // peak_rot_accel_rad_s2
  output->peak_rot_accel_rad_s2 = input->peak_rot_accel_rad_s2;
  // hic15
  output->hic15 = input->hic15;
  // severity_index
  output->severity_index = input->severity_index;
  // bric
  output->bric = input->bric;
  // icp_coup_kpa
  output->icp_coup_kpa = input->icp_coup_kpa;
  // severity_class
  output->severity_class = input->severity_class;
  return true;
}

helmet_msgs__msg__ImpactSeverity *
helmet_msgs__msg__ImpactSeverity__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactSeverity * msg = (helmet_msgs__msg__ImpactSeverity *)allocator.allocate(sizeof(helmet_msgs__msg__ImpactSeverity), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(helmet_msgs__msg__ImpactSeverity));
  bool success = helmet_msgs__msg__ImpactSeverity__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
helmet_msgs__msg__ImpactSeverity__destroy(helmet_msgs__msg__ImpactSeverity * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    helmet_msgs__msg__ImpactSeverity__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
helmet_msgs__msg__ImpactSeverity__Sequence__init(helmet_msgs__msg__ImpactSeverity__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactSeverity * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(helmet_msgs__msg__ImpactSeverity)) {
      return false;
    }
    data = (helmet_msgs__msg__ImpactSeverity *)allocator.zero_allocate(size, sizeof(helmet_msgs__msg__ImpactSeverity), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = helmet_msgs__msg__ImpactSeverity__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        helmet_msgs__msg__ImpactSeverity__fini(&data[i - 1]);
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
helmet_msgs__msg__ImpactSeverity__Sequence__fini(helmet_msgs__msg__ImpactSeverity__Sequence * array)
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
      helmet_msgs__msg__ImpactSeverity__fini(&array->data[i]);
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

helmet_msgs__msg__ImpactSeverity__Sequence *
helmet_msgs__msg__ImpactSeverity__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  helmet_msgs__msg__ImpactSeverity__Sequence * array = (helmet_msgs__msg__ImpactSeverity__Sequence *)allocator.allocate(sizeof(helmet_msgs__msg__ImpactSeverity__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = helmet_msgs__msg__ImpactSeverity__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
helmet_msgs__msg__ImpactSeverity__Sequence__destroy(helmet_msgs__msg__ImpactSeverity__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    helmet_msgs__msg__ImpactSeverity__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
helmet_msgs__msg__ImpactSeverity__Sequence__are_equal(const helmet_msgs__msg__ImpactSeverity__Sequence * lhs, const helmet_msgs__msg__ImpactSeverity__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!helmet_msgs__msg__ImpactSeverity__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
helmet_msgs__msg__ImpactSeverity__Sequence__copy(
  const helmet_msgs__msg__ImpactSeverity__Sequence * input,
  helmet_msgs__msg__ImpactSeverity__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(helmet_msgs__msg__ImpactSeverity)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(helmet_msgs__msg__ImpactSeverity);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    helmet_msgs__msg__ImpactSeverity * data =
      (helmet_msgs__msg__ImpactSeverity *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!helmet_msgs__msg__ImpactSeverity__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          helmet_msgs__msg__ImpactSeverity__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!helmet_msgs__msg__ImpactSeverity__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
