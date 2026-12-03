// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from helmet_msgs:msg/PressureArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/pressure_array.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_HPP_
#define HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__helmet_msgs__msg__PressureArray __attribute__((deprecated))
#else
# define DEPRECATED__helmet_msgs__msg__PressureArray __declspec(deprecated)
#endif

namespace helmet_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct PressureArray_
{
  using Type = PressureArray_<ContainerAllocator>;

  explicit PressureArray_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    (void)_init;
  }

  explicit PressureArray_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _pressure_kpa_type =
    std::vector<float, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<float>>;
  _pressure_kpa_type pressure_kpa;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__pressure_kpa(
    const std::vector<float, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<float>> & _arg)
  {
    this->pressure_kpa = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    helmet_msgs::msg::PressureArray_<ContainerAllocator> *;
  using ConstRawPtr =
    const helmet_msgs::msg::PressureArray_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::PressureArray_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::PressureArray_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__helmet_msgs__msg__PressureArray
    std::shared_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__helmet_msgs__msg__PressureArray
    std::shared_ptr<helmet_msgs::msg::PressureArray_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const PressureArray_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->pressure_kpa != other.pressure_kpa) {
      return false;
    }
    return true;
  }
  bool operator!=(const PressureArray_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct PressureArray_

// alias to use template instance with default allocator
using PressureArray =
  helmet_msgs::msg::PressureArray_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__STRUCT_HPP_
