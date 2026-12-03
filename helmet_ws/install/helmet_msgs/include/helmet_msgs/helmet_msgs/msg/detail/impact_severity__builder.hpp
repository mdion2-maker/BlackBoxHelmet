// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_severity.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__BUILDER_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "helmet_msgs/msg/detail/impact_severity__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace helmet_msgs
{

namespace msg
{

namespace builder
{

class Init_ImpactSeverity_severity_class
{
public:
  explicit Init_ImpactSeverity_severity_class(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  ::helmet_msgs::msg::ImpactSeverity severity_class(::helmet_msgs::msg::ImpactSeverity::_severity_class_type arg)
  {
    msg_.severity_class = std::move(arg);
    return std::move(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_icp_coup_kpa
{
public:
  explicit Init_ImpactSeverity_icp_coup_kpa(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_severity_class icp_coup_kpa(::helmet_msgs::msg::ImpactSeverity::_icp_coup_kpa_type arg)
  {
    msg_.icp_coup_kpa = std::move(arg);
    return Init_ImpactSeverity_severity_class(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_bric
{
public:
  explicit Init_ImpactSeverity_bric(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_icp_coup_kpa bric(::helmet_msgs::msg::ImpactSeverity::_bric_type arg)
  {
    msg_.bric = std::move(arg);
    return Init_ImpactSeverity_icp_coup_kpa(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_severity_index
{
public:
  explicit Init_ImpactSeverity_severity_index(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_bric severity_index(::helmet_msgs::msg::ImpactSeverity::_severity_index_type arg)
  {
    msg_.severity_index = std::move(arg);
    return Init_ImpactSeverity_bric(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_hic15
{
public:
  explicit Init_ImpactSeverity_hic15(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_severity_index hic15(::helmet_msgs::msg::ImpactSeverity::_hic15_type arg)
  {
    msg_.hic15 = std::move(arg);
    return Init_ImpactSeverity_severity_index(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_peak_rot_accel_rad_s2
{
public:
  explicit Init_ImpactSeverity_peak_rot_accel_rad_s2(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_hic15 peak_rot_accel_rad_s2(::helmet_msgs::msg::ImpactSeverity::_peak_rot_accel_rad_s2_type arg)
  {
    msg_.peak_rot_accel_rad_s2 = std::move(arg);
    return Init_ImpactSeverity_hic15(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_peak_linear_g
{
public:
  explicit Init_ImpactSeverity_peak_linear_g(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_peak_rot_accel_rad_s2 peak_linear_g(::helmet_msgs::msg::ImpactSeverity::_peak_linear_g_type arg)
  {
    msg_.peak_linear_g = std::move(arg);
    return Init_ImpactSeverity_peak_rot_accel_rad_s2(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_num_impacts
{
public:
  explicit Init_ImpactSeverity_num_impacts(::helmet_msgs::msg::ImpactSeverity & msg)
  : msg_(msg)
  {}
  Init_ImpactSeverity_peak_linear_g num_impacts(::helmet_msgs::msg::ImpactSeverity::_num_impacts_type arg)
  {
    msg_.num_impacts = std::move(arg);
    return Init_ImpactSeverity_peak_linear_g(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

class Init_ImpactSeverity_header
{
public:
  Init_ImpactSeverity_header()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ImpactSeverity_num_impacts header(::helmet_msgs::msg::ImpactSeverity::_header_type arg)
  {
    msg_.header = std::move(arg);
    return Init_ImpactSeverity_num_impacts(msg_);
  }

private:
  ::helmet_msgs::msg::ImpactSeverity msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::helmet_msgs::msg::ImpactSeverity>()
{
  return helmet_msgs::msg::builder::Init_ImpactSeverity_header();
}

}  // namespace helmet_msgs

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__BUILDER_HPP_
