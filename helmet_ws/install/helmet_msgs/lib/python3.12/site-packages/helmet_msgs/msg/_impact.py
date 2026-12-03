# generated from rosidl_generator_py/resource/_idl.py.em
# with input from helmet_msgs:msg/Impact.idl
# generated code does not contain a copyright notice

# This is being done at the module level and not on the instance level to avoid looking
# for the same variable multiple times on each instance. This variable is not supposed to
# change during runtime so it makes sense to only look for it once.
from os import getenv

ros_python_check_fields = getenv('ROS_PYTHON_CHECK_FIELDS', default='')


# Import statements for member types

# Member 'sensor_ids'
import array  # noqa: E402, I100

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_Impact(type):
    """Metaclass of message 'Impact'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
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
                'helmet_msgs.msg.Impact')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__impact
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__impact
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__impact
            cls._TYPE_SUPPORT = module.type_support_msg__msg__impact
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__impact

            from geometry_msgs.msg import Point
            if Point.__class__._TYPE_SUPPORT is None:
                Point.__class__.__import_type_support__()

            from geometry_msgs.msg import Vector3
            if Vector3.__class__._TYPE_SUPPORT is None:
                Vector3.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class Impact(metaclass=Metaclass_Impact):
    """Message class 'Impact'."""

    __slots__ = [
        '_id',
        '_location',
        '_direction',
        '_magnitude_n',
        '_normal_n',
        '_tangential_n',
        '_peak_pressure_kpa',
        '_sensor_ids',
        '_check_fields',
    ]

    _fields_and_field_types = {
        'id': 'uint8',
        'location': 'geometry_msgs/Point',
        'direction': 'geometry_msgs/Vector3',
        'magnitude_n': 'double',
        'normal_n': 'double',
        'tangential_n': 'double',
        'peak_pressure_kpa': 'float',
        'sensor_ids': 'sequence<uint8>',
    }

    # This attribute is used to store an rosidl_parser.definition variable
    # related to the data type of each of the components the message.
    SLOT_TYPES = (
        rosidl_parser.definition.BasicType('uint8'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['geometry_msgs', 'msg'], 'Point'),  # noqa: E501
        rosidl_parser.definition.NamespacedType(['geometry_msgs', 'msg'], 'Vector3'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('float'),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('uint8')),  # noqa: E501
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
        self.id = kwargs.get('id', int())
        from geometry_msgs.msg import Point
        self.location = kwargs.get('location', Point())
        from geometry_msgs.msg import Vector3
        self.direction = kwargs.get('direction', Vector3())
        self.magnitude_n = kwargs.get('magnitude_n', float())
        self.normal_n = kwargs.get('normal_n', float())
        self.tangential_n = kwargs.get('tangential_n', float())
        self.peak_pressure_kpa = kwargs.get('peak_pressure_kpa', float())
        self.sensor_ids = array.array('B', kwargs.get('sensor_ids', []))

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
        if self.id != other.id:
            return False
        if self.location != other.location:
            return False
        if self.direction != other.direction:
            return False
        if self.magnitude_n != other.magnitude_n:
            return False
        if self.normal_n != other.normal_n:
            return False
        if self.tangential_n != other.tangential_n:
            return False
        if self.peak_pressure_kpa != other.peak_pressure_kpa:
            return False
        if self.sensor_ids != other.sensor_ids:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property  # noqa: A003
    def id(self):  # noqa: A003
        """Message field 'id'."""
        return self._id

    @id.setter  # noqa: A003
    def id(self, value):  # noqa: A003
        if self._check_fields:
            assert \
                isinstance(value, int), \
                "The 'id' field must be of type 'int'"
            assert value >= 0 and value < 256, \
                "The 'id' field must be an unsigned integer in [0, 255]"
        self._id = value

    @builtins.property
    def location(self):
        """Message field 'location'."""
        return self._location

    @location.setter
    def location(self, value):
        if self._check_fields:
            from geometry_msgs.msg import Point
            assert \
                isinstance(value, Point), \
                "The 'location' field must be a sub message of type 'Point'"
        self._location = value

    @builtins.property
    def direction(self):
        """Message field 'direction'."""
        return self._direction

    @direction.setter
    def direction(self, value):
        if self._check_fields:
            from geometry_msgs.msg import Vector3
            assert \
                isinstance(value, Vector3), \
                "The 'direction' field must be a sub message of type 'Vector3'"
        self._direction = value

    @builtins.property
    def magnitude_n(self):
        """Message field 'magnitude_n'."""
        return self._magnitude_n

    @magnitude_n.setter
    def magnitude_n(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'magnitude_n' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'magnitude_n' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._magnitude_n = value

    @builtins.property
    def normal_n(self):
        """Message field 'normal_n'."""
        return self._normal_n

    @normal_n.setter
    def normal_n(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'normal_n' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'normal_n' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._normal_n = value

    @builtins.property
    def tangential_n(self):
        """Message field 'tangential_n'."""
        return self._tangential_n

    @tangential_n.setter
    def tangential_n(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'tangential_n' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'tangential_n' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._tangential_n = value

    @builtins.property
    def peak_pressure_kpa(self):
        """Message field 'peak_pressure_kpa'."""
        return self._peak_pressure_kpa

    @peak_pressure_kpa.setter
    def peak_pressure_kpa(self, value):
        if self._check_fields:
            assert \
                isinstance(value, float), \
                "The 'peak_pressure_kpa' field must be of type 'float'"
            assert not (value < -3.402823466e+38 or value > 3.402823466e+38) or math.isinf(value), \
                "The 'peak_pressure_kpa' field must be a float in [-3.402823466e+38, 3.402823466e+38]"
        self._peak_pressure_kpa = value

    @builtins.property
    def sensor_ids(self):
        """Message field 'sensor_ids'."""
        return self._sensor_ids

    @sensor_ids.setter
    def sensor_ids(self, value):
        if self._check_fields:
            if isinstance(value, array.array):
                assert value.typecode == 'B', \
                    "The 'sensor_ids' array.array() must have the type code of 'B'"
                self._sensor_ids = value
                return
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= 0 and val < 256 for val in value)), \
                "The 'sensor_ids' field must be a set or sequence and each value of type 'int' and each unsigned integer in [0, 255]"
        self._sensor_ids = array.array('B', value)
