// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_severity.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_HPP_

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
# define DEPRECATED__helmet_msgs__msg__ImpactSeverity __attribute__((deprecated))
#else
# define DEPRECATED__helmet_msgs__msg__ImpactSeverity __declspec(deprecated)
#endif

namespace helmet_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct ImpactSeverity_
{
  using Type = ImpactSeverity_<ContainerAllocator>;

  explicit ImpactSeverity_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->num_impacts = 0;
      this->peak_linear_g = 0.0f;
      this->peak_rot_accel_rad_s2 = 0.0f;
      this->hic15 = 0.0f;
      this->severity_index = 0.0f;
      this->bric = 0.0f;
      this->icp_coup_kpa = 0.0f;
      this->severity_class = 0;
    }
  }

  explicit ImpactSeverity_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : header(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->num_impacts = 0;
      this->peak_linear_g = 0.0f;
      this->peak_rot_accel_rad_s2 = 0.0f;
      this->hic15 = 0.0f;
      this->severity_index = 0.0f;
      this->bric = 0.0f;
      this->icp_coup_kpa = 0.0f;
      this->severity_class = 0;
    }
  }

  // field types and members
  using _header_type =
    std_msgs::msg::Header_<ContainerAllocator>;
  _header_type header;
  using _num_impacts_type =
    uint8_t;
  _num_impacts_type num_impacts;
  using _peak_linear_g_type =
    float;
  _peak_linear_g_type peak_linear_g;
  using _peak_rot_accel_rad_s2_type =
    float;
  _peak_rot_accel_rad_s2_type peak_rot_accel_rad_s2;
  using _hic15_type =
    float;
  _hic15_type hic15;
  using _severity_index_type =
    float;
  _severity_index_type severity_index;
  using _bric_type =
    float;
  _bric_type bric;
  using _icp_coup_kpa_type =
    float;
  _icp_coup_kpa_type icp_coup_kpa;
  using _severity_class_type =
    uint8_t;
  _severity_class_type severity_class;

  // setters for named parameter idiom
  Type & set__header(
    const std_msgs::msg::Header_<ContainerAllocator> & _arg)
  {
    this->header = _arg;
    return *this;
  }
  Type & set__num_impacts(
    const uint8_t & _arg)
  {
    this->num_impacts = _arg;
    return *this;
  }
  Type & set__peak_linear_g(
    const float & _arg)
  {
    this->peak_linear_g = _arg;
    return *this;
  }
  Type & set__peak_rot_accel_rad_s2(
    const float & _arg)
  {
    this->peak_rot_accel_rad_s2 = _arg;
    return *this;
  }
  Type & set__hic15(
    const float & _arg)
  {
    this->hic15 = _arg;
    return *this;
  }
  Type & set__severity_index(
    const float & _arg)
  {
    this->severity_index = _arg;
    return *this;
  }
  Type & set__bric(
    const float & _arg)
  {
    this->bric = _arg;
    return *this;
  }
  Type & set__icp_coup_kpa(
    const float & _arg)
  {
    this->icp_coup_kpa = _arg;
    return *this;
  }
  Type & set__severity_class(
    const uint8_t & _arg)
  {
    this->severity_class = _arg;
    return *this;
  }

  // constant declarations
  static constexpr uint8_t SEVERITY_NONE =
    0u;
  static constexpr uint8_t SEVERITY_MINOR =
    1u;
  static constexpr uint8_t SEVERITY_MODERATE =
    2u;
  static constexpr uint8_t SEVERITY_SEVERE =
    3u;

  // pointer types
  using RawPtr =
    helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> *;
  using ConstRawPtr =
    const helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__helmet_msgs__msg__ImpactSeverity
    std::shared_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__helmet_msgs__msg__ImpactSeverity
    std::shared_ptr<helmet_msgs::msg::ImpactSeverity_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ImpactSeverity_ & other) const
  {
    if (this->header != other.header) {
      return false;
    }
    if (this->num_impacts != other.num_impacts) {
      return false;
    }
    if (this->peak_linear_g != other.peak_linear_g) {
      return false;
    }
    if (this->peak_rot_accel_rad_s2 != other.peak_rot_accel_rad_s2) {
      return false;
    }
    if (this->hic15 != other.hic15) {
      return false;
    }
    if (this->severity_index != other.severity_index) {
      return false;
    }
    if (this->bric != other.bric) {
      return false;
    }
    if (this->icp_coup_kpa != other.icp_coup_kpa) {
      return false;
    }
    if (this->severity_class != other.severity_class) {
      return false;
    }
    return true;
  }
  bool operator!=(const ImpactSeverity_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ImpactSeverity_

// alias to use template instance with default allocator
using ImpactSeverity =
  helmet_msgs::msg::ImpactSeverity_<std::allocator<void>>;

// constant definitions
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ImpactSeverity_<ContainerAllocator>::SEVERITY_NONE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ImpactSeverity_<ContainerAllocator>::SEVERITY_MINOR;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ImpactSeverity_<ContainerAllocator>::SEVERITY_MODERATE;
#endif  // __cplusplus < 201703L
#if __cplusplus < 201703L
// static constexpr member variable definitions are only needed in C++14 and below, deprecated in C++17
template<typename ContainerAllocator>
constexpr uint8_t ImpactSeverity_<ContainerAllocator>::SEVERITY_SEVERE;
#endif  // __cplusplus < 201703L

}  // namespace msg

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__STRUCT_HPP_
