// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT__BUILDER_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "helmet_msgs/msg/detail/impact__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace helmet_msgs
{

namespace msg
{

namespace builder
{

class Init_Impact_sensor_ids
{
public:
  explicit Init_Impact_sensor_ids(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  ::helmet_msgs::msg::Impact sensor_ids(::helmet_msgs::msg::Impact::_sensor_ids_type arg)
  {
    msg_.sensor_ids = std::move(arg);
    return std::move(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_peak_pressure_kpa
{
public:
  explicit Init_Impact_peak_pressure_kpa(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_sensor_ids peak_pressure_kpa(::helmet_msgs::msg::Impact::_peak_pressure_kpa_type arg)
  {
    msg_.peak_pressure_kpa = std::move(arg);
    return Init_Impact_sensor_ids(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_tangential_n
{
public:
  explicit Init_Impact_tangential_n(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_peak_pressure_kpa tangential_n(::helmet_msgs::msg::Impact::_tangential_n_type arg)
  {
    msg_.tangential_n = std::move(arg);
    return Init_Impact_peak_pressure_kpa(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_normal_n
{
public:
  explicit Init_Impact_normal_n(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_tangential_n normal_n(::helmet_msgs::msg::Impact::_normal_n_type arg)
  {
    msg_.normal_n = std::move(arg);
    return Init_Impact_tangential_n(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_magnitude_n
{
public:
  explicit Init_Impact_magnitude_n(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_normal_n magnitude_n(::helmet_msgs::msg::Impact::_magnitude_n_type arg)
  {
    msg_.magnitude_n = std::move(arg);
    return Init_Impact_normal_n(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_direction
{
public:
  explicit Init_Impact_direction(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_magnitude_n direction(::helmet_msgs::msg::Impact::_direction_type arg)
  {
    msg_.direction = std::move(arg);
    return Init_Impact_magnitude_n(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_location
{
public:
  explicit Init_Impact_location(::helmet_msgs::msg::Impact & msg)
  : msg_(msg)
  {}
  Init_Impact_direction location(::helmet_msgs::msg::Impact::_location_type arg)
  {
    msg_.location = std::move(arg);
    return Init_Impact_direction(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

class Init_Impact_id
{
public:
  Init_Impact_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_Impact_location id(::helmet_msgs::msg::Impact::_id_type arg)
  {
    msg_.id = std::move(arg);
    return Init_Impact_location(msg_);
  }

private:
  ::helmet_msgs::msg::Impact msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::helmet_msgs::msg::Impact>()
{
  return helmet_msgs::msg::builder::Init_Impact_id();
}

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT__BUILDER_HPP_
