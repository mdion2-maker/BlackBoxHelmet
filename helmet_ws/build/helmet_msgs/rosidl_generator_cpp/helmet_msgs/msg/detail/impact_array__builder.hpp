// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_array.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__BUILDER_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "helmet_msgs/msg/detail/impact_array__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace helmet_msgs
{

namespace msg
{

namespace builder
{

class Init_ImpactArray_impacts
{
public:
  explicit Init_ImpactArray_impacts(::helmet_msgs::msg::ImpactArray & msg)
  : msg_(msg)
  {}
  ::helmet_msgs::msg::ImpactArray impacts(::helmet_msgs::msg::ImpactArray::_impacts_type arg)
  {
    msg_.impacts = std::move(arg);
    return std::move(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactArray msg_;
};

class Init_ImpactArray_header
{
public:
  Init_ImpactArray_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ImpactArray_impacts header(::helmet_msgs::msg::ImpactArray::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_ImpactArray_impacts(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactArray msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::helmet_msgs::msg::ImpactArray>()
{
  return helmet_msgs::msg::builder::Init_ImpactArray_header();
}

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__BUILDER_HPP_
