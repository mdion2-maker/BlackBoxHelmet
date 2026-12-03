// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


// Include directives for member types
// Member 'location'
#include "geometry_msgs/msg/detail/point__struct.hpp"
// Member 'direction'
#include "geometry_msgs/msg/detail/vector3__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__helmet_msgs__msg__Impact __attribute__((deprecated))
#else
# define DEPRECATED__helmet_msgs__msg__Impact __declspec(deprecated)
#endif

namespace helmet_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct Impact_
{
  using Type = Impact_<ContainerAllocator>;

  explicit Impact_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : location(_init),
    direction(_init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->id = 0;
      this->magnitude_n = 0.0;
      this->normal_n = 0.0;
      this->tangential_n = 0.0;
      this->peak_pressure_kpa = 0.0f;
    }
  }

  explicit Impact_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : location(_alloc, _init),
    direction(_alloc, _init)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->id = 0;
      this->magnitude_n = 0.0;
      this->normal_n = 0.0;
      this->tangential_n = 0.0;
      this->peak_pressure_kpa = 0.0f;
    }
  }

  // field types and members
  using _id_type =
    uint8_t;
  _id_type id;
  using _location_type =
    geometry_msgs::msg::Point_<ContainerAllocator>;
  _location_type location;
  using _direction_type =
    geometry_msgs::msg::Vector3_<ContainerAllocator>;
  _direction_type direction;
  using _magnitude_n_type =
    double;
  _magnitude_n_type magnitude_n;
  using _normal_n_type =
    double;
  _normal_n_type normal_n;
  using _tangential_n_type =
    double;
  _tangential_n_type tangential_n;
  using _peak_pressure_kpa_type =
    float;
  _peak_pressure_kpa_type peak_pressure_kpa;
  using _sensor_ids_type =
    std::vector<uint8_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<uint8_t>>;
  _sensor_ids_type sensor_ids;

  // setters for named parameter idiom
  Type & set__id(
    const uint8_t & _arg)
  {
    this->id = _arg;
    return *this;
  }
  Type & set__location(
    const geometry_msgs::msg::Point_<ContainerAllocator> & _arg)
  {
    this->location = _arg;
    return *this;
  }
  Type & set__direction(
    const geometry_msgs::msg::Vector3_<ContainerAllocator> & _arg)
  {
    this->direction = _arg;
    return *this;
  }
  Type & set__magnitude_n(
    const double & _arg)
  {
    this->magnitude_n = _arg;
    return *this;
  }
  Type & set__normal_n(
    const double & _arg)
  {
    this->normal_n = _arg;
    return *this;
  }
  Type & set__tangential_n(
    const double & _arg)
  {
    this->tangential_n = _arg;
    return *this;
  }
  Type & set__peak_pressure_kpa(
    const float & _arg)
  {
    this->peak_pressure_kpa = _arg;
    return *this;
  }
  Type & set__sensor_ids(
    const std::vector<uint8_t, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<uint8_t>> & _arg)
  {
    this->sensor_ids = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    helmet_msgs::msg::Impact_<ContainerAllocator> *;
  using ConstRawPtr =
    const helmet_msgs::msg::Impact_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<helmet_msgs::msg::Impact_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<helmet_msgs::msg::Impact_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::Impact_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::Impact_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      helmet_msgs::msg::Impact_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<helmet_msgs::msg::Impact_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<helmet_msgs::msg::Impact_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<helmet_msgs::msg::Impact_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__helmet_msgs__msg__Impact
    std::shared_ptr<helmet_msgs::msg::Impact_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__helmet_msgs__msg__Impact
    std::shared_ptr<helmet_msgs::msg::Impact_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const Impact_ & other) const
  {
    if (this->id != other.id) {
      return false;
    }
    if (this->location != other.location) {
      return false;
    }
    if (this->direction != other.direction) {
      return false;
    }
    if (this->magnitude_n != other.magnitude_n) {
      return false;
    }
    if (this->normal_n != other.normal_n) {
      return false;
    }
    if (this->tangential_n != other.tangential_n) {
      return false;
    }
    if (this->peak_pressure_kpa != other.peak_pressure_kpa) {
      return false;
    }
    if (this->sensor_ids != other.sensor_ids) {
      return false;
    }
    return true;
  }
  bool operator!=(const Impact_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct Impact_

// alias to use template instance with default allocator
using Impact =
  helmet_msgs::msg::Impact_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT__STRUCT_HPP_
