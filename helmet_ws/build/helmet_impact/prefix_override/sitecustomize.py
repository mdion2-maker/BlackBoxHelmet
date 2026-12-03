import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/maggied/eece5554/BBH/helmet_ws/install/helmet_impact'
