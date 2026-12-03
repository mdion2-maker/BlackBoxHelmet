# generated from rosidl_generator_py/resource/_idl.py.em
# with input from helmet_msgs:msg/ImpactSeverity.idl
# generated code does not contain a copyright notice

# This is being done at the module level and not on the instance level to avoid looking
# for the same variable multiple times on each instance. This variable is not supposed to
# change during runtime so it makes sense to only look for it once.
from os import getenv

ros_python_check_fields = getenv('ROS_PYTHON_CHECK_FIELDS', default='')


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ImpactSeverity(type):
    """Metaclass of message 'ImpactSeverity'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
        'SEVERITY_NONE': 0,
        'SEVERITY_MINOR': 1,
        'SEVERITY_MODERATE': 2,
        'SEVERITY_SEVERE': 3,
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('helmet_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'helmet_msgs.msg.ImpactSeverity')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__impact_severity
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__impact_severity
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__impact_severity
            cls._TYPE_SUPPORT = module.type_support_msg__msg__impact_severity
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__impact_severity

            from std_msgs.msg import Header
            if Header.__class__._TYPE_SUPPORT is None:
                Header.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
            'SEVERITY_NONE': cls.__constants['SEVERITY_NONE'],
            'SEVERITY_MINOR': cls.__constants['SEVERITY_MINOR'],
            'SEVERITY_MODERATE': cls.__constants['SEVERITY_MODERATE'],
            'SEVERITY_SEVERE': cls.__constants['SEVERITY_SEVERE'],
        }

    @property
    def SEVERITY_NONE(self):
        """Message constant 'SEVERITY_NONE'."""
        return Metaclass_ImpactSeverity.__constants['SEVERITY_NONE']

    @property
    def SEVERITY_MINOR(self):
        """Message constant 'SEVERITY_MINOR'."""
        return Metaclass_ImpactSeverity.__constants['SEVERITY_MINOR']

    @property
    def SEVERITY_MODERATE(self):
        """Message constant 'SEVERITY_MODERATE'."""
        return Metaclass_ImpactSeverity.__constants['SEVERITY_MODERATE']

    @property
    def SEVERITY_SEVERE(self):
        """Message constant 'SEVERITY_SEVERE'."""
        return Metaclass_ImpactSeverity.__constants['SEVERITY_SEVERE']


class ImpactSeverity(metaclass=Metaclass_ImpactSeverity):
    """
    Message class 'ImpactSeverity'.

    Constants:
      SEVERITY_NONE
      SEVERITY_MINOR
      SEVERITY_MODERATE
      SEVERITY_SEVERE
    """

    __slots__ = [
        '_header',
        '_num_impacts',
        '_peak_linear_g',
        '_peak_rot_accel_rad_s2',
        '_hic15',
        '_severity_index',
        '_bric',
        '_icp_coup_kpa',
        '_severity_class',
        '_check_fields',
    ]

    _fields_and_field_types = {
        'header': 'std_msgs/Header',
        'num_impacts': 'uint8',
        'peak_linear_g': 'float',
        'peak_rot_accel_rad_s2': 'float',
        'hic15': 'float',
        'severity_index': 'float',
        'bric': 'float',
        'icp_coup_kpa': 'float',
        'severity_class': 'uint8',
    }

    # This attribute is used to store an rosidl_parser.definition variable
    # related to the data type of each of the components the message.
    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['std_msgs', 'msg'], 'Header'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        if 'check_fields' in kwargs:
            self._check_fields = kwargs['check_fields']
        else:
            self._check_fields = ros_python_check_fields == '1'
        if self._check_fields:
            assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
                'Invalid arguments passed to constructor: %s' % \
                ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from std_msgs.msg import Header
        self.header = kwargs.get('header', Header())
        self.num_impacts = kwargs.get('num_impacts', int())
        self.peak_linear_g = kwargs.get('peak_linear_g', float())
        self.peak_rot_accel_rad_s2 = kwargs.get('peak_rot_accel_rad_s2', float())
        self.hic15 = kwargs.get('hic15', float())
        self.severity_index = kwargs.get('severity_index', float())
        self.bric = kwargs.get('bric', float())
        self.icp_coup_kpa = kwargs.get('icp_coup_kpa', float())
        self.severity_class = kwargs.get('severity_class', int())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.get_fields_and_field_types().keys(), self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    if self._check_fields:
                        assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.header != other.header:
            return False
        if self.num_impacts != other.num_impacts:
            return False
        if self.peak_linear_g != other.peak_linear_g:
            return False
        if self.peak_rot_accel_rad_s2 != other.peak_rot_accel_rad_s2:
            return False
        if self.hic15 != other.hic15:
            return False
        if self.severity_index != other.severity_index:
            return False
        if self.bric != other.bric:
            return False
        if self.icp_coup_kpa != other.icp_coup_kpa:
            return False
        if self.severity_class != other.severity_class:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def header(self):
        """Message field 'header'."""
        return self._header

    @header.setter
    def header(self, value):
        if self._check_fields:
            from std_msgs.msg import Header
            assert \
                isinstance(value, Header), \
                "The 'header' field must be a sub message of type 'Header'"
        self._header = value

    @builtins.property
    def num_impacts(self):
        """Message field 'num_impacts'."""
        return self._num_impacts

    @num_impacts.setter
    def num_impacts(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'num_impacts' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'num_impacts' field must be an unsigned integer in [0, 255]"
        self._num_impacts = value

    @builtins.property
    def peak_linear_g(self):
        """Message field 'peak_linear_g'."""
        return self._peak_linear_g

    @peak_linear_g.setter
    def peak_linear_g(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'peak_linear_g' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'peak_linear_g' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._peak_linear_g = value

    @builtins.property
    def peak_rot_accel_rad_s2(self):
        """Message field 'peak_rot_accel_rad_s2'."""
        return self._peak_rot_accel_rad_s2

    @peak_rot_accel_rad_s2.setter
    def peak_rot_accel_rad_s2(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'peak_rot_accel_rad_s2' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'peak_rot_accel_rad_s2' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._peak_rot_accel_rad_s2 = value

    @builtins.property
    def hic15(self):
        """Message field 'hic15'."""
        return self._hic15

    @hic15.setter
    def hic15(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'hic15' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'hic15' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._hic15 = value

    @builtins.property
    def severity_index(self):
        """Message field 'severity_index'."""
        return self._severity_index

    @severity_index.setter
    def severity_index(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'severity_index' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'severity_index' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._severity_index = value

    @builtins.property
    def bric(self):
        """Message field 'bric'."""
        return self._bric

    @bric.setter
    def bric(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'bric' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'bric' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._bric = value

    @builtins.property
    def icp_coup_kpa(self):
        """Message field 'icp_coup_kpa'."""
        return self._icp_coup_kpa

    @icp_coup_kpa.setter
    def icp_coup_kpa(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'icp_coup_kpa' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'icp_coup_kpa' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._icp_coup_kpa = value

    @builtins.property
    def severity_class(self):
        """Message field 'severity_class'."""
        return self._severity_class

    @severity_class.setter
    def severity_class(self, value):
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'severity_class' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'severity_class' field must be an unsigned integer in [0, 255]"
        self._severity_class = value
