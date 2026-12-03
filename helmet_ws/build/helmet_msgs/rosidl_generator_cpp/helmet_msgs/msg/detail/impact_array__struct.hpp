// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_array.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_HPP_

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
// Member 'impacts'
#include "helmet_msgs/msg/detail/impact__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__helmet_msgs__msg__ImpactArray __attribute__((deprecated))
#else
# define DEPRECATED__helmet_msgs__msg__ImpactArray __declspec(deprecated)
#endif

namespace helmet_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ImpactArray_
{
  using Type = ImpactArray_<ContainerAllocator>;

  explicit ImpactArray_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    (void)_init;
  }

  explicit ImpactArray_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _impacts_type =
    std::vector<helmet_msgs::msg::Impact_<ContainerAllocator>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<helmet_msgs::msg::Impact_<ContainerAllocator>>>;
  _impacts_type impacts;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__impacts(
    const std::vector<helmet_msgs::msg::Impact_<ContainerAllocator>, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<helmet_msgs::msg::Impact_<ContainerAllocator>>> & _arg)
  {
    this->impacts = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    helmet_msgs::msg::ImpactArray_<ContainerAllocator> *;
  using ConstRawPtr =
    const helmet_msgs::msg::ImpactArray_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::ImpactArray_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::ImpactArray_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__helmet_msgs__msg__ImpactArray
    std::shared_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__helmet_msgs__msg__ImpactArray
    std::shared_ptr<helmet_msgs::msg::ImpactArray_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ImpactArray_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->impacts != other.impacts) {
      return false;
    }
    return true;
  }
  bool operator!=(const ImpactArray_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ImpactArray_

// alias to use template instance with default allocator
using ImpactArray =
  helmet_msgs::msg::ImpactArray_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__STRUCT_HPP_
