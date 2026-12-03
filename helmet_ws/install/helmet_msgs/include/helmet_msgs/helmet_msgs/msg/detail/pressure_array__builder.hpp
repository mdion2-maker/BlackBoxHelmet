// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from helmet_msgs:msg/PressureArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/pressure_array.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__BUILDER_HPP_
#define HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "helmet_msgs/msg/detail/pressure_array__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace helmet_msgs
{

namespace msg
{

namespace builder
{

class Init_PressureArray_pressure_kpa
{
public:
  explicit Init_PressureArray_pressure_kpa(::helmet_msgs::msg::PressureArray & msg)
  : msg_(msg)
  {}
  ::helmet_msgs::msg::PressureArray pressure_kpa(::helmet_msgs::msg::PressureArray::_pressure_kpa_type arg)
  {
    msg_.pressure_kpa = std::move(arg);
    return std::move(msg_);
  }

private:
  ::helmet_msgs::msg::PressureArray msg_;
};

class Init_PressureArray_header
{
public:
  Init_PressureArray_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_PressureArray_pressure_kpa header(::helmet_msgs::msg::PressureArray::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_PressureArray_pressure_kpa(msg_);
  }

private:
  ::helmet_msgs::msg::PressureArray msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::helmet_msgs::msg::PressureArray>()
{
  return helmet_msgs::msg::builder::Init_PressureArray_header();
}

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__PRESSURE_ARRAY__BUILDER_HPP_
