# -*- coding: utf-8 -*-
"""
Tekla Structures 2026 (DB v9.66) -> Tekla Structures v19.0 (DB v7.82)
Binary Database Downgrade Engine
"""

import os
import re
import sys
import gzip
import zlib
import time
import uuid
import shutil
import struct
import traceback

from .v19_components import V19_SUPPORTED_COMPONENT_IDS, V19_SUPPORTED_PLUGIN_NAMES

DB1_SCHEMA = [(40, 11, b''), (112, 9, b''), (40, 11, b''), (20, 6, b''), (28, 8, b''), (108, 18, b''), (1576, 201, b''), (28, 8, b''), (28, 8, b''), (332, 31, b''), (92, 24, b''), (64, 12, b''), (32, 9, b''), (72, 19, b''), (72, 17, b''), (544, 18, b''), (20, 6, b''), (20, 6, b''), (20, 6, b''), (20, 6, b''), (12, 4, b''), (992, 15, b''), (108, 8, b''), (24, 7, b''), (12, 4, b''), (24, 7, b''), (852, 19, b''), (592, 66, b'\x85\x96\x98\x00'), (92, 24, b'Oa\xbc\x00\x8b\x96\x98\x00'), (80, 16, b'Oa\xbc\x00\x93\x96\x98\x00'), (64, 13, b'Oa\xbc\x00\xd5\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\x9e\x96\x98\x00'), (40, 6, b'Oa\xbc\x00\x9f\x96\x98\x00'), (117, 6, b'Oa\xbc\x00\x95\x96\x98\x00'), (80, 16, b'Oa\xbc\x00(\x00\x00\x00'), (48, 6, b'Oa\xbc\x00\xa1\x96\x98\x00'), (252, 64, b'Oa\xbc\x00\x88\x96\x98\x00'), (189, 19, b'Oa\xbc\x00`>\x0f\x00'), (2072, 107, b'Oa\xbc\x00\x9b\x96\x98\x00'), (80, 11, b'Oa\xbc\x00\x96\x96\x98\x00'), (216, 25, b'Oa\xbc\x00\x91\x96\x98\x00'), (356, 32, b'Oa\xbc\x00\x94\x96\x98\x00'), (96, 20, b'Oa\xbc\x00\x92\x96\x98\x00'), (116, 10, b'Oa\xbc\x00)\x00\x00\x00'), (292, 15, b'Oa\xbc\x00\x99\x96\x98\x00'), (48, 9, b'Oa\xbc\x00\x0e\x00\x00\x00'), (112, 19, b'Oa\xbc\x00\xa9\x96\x98\x00'), (124, 17, b'Oa\xbc\x00\xa2\x96\x98\x00'), (584, 18, b'Oa\xbc\x00\x97\x96\x98\x00'), (388, 35, b'Oa\xbc\x00\xa0\x96\x98\x00'), (144, 12, b'Oa\xbc\x00\x98\x96\x98\x00'), (72, 15, b'Oa\xbc\x00\x9a\x96\x98\x00'), (108, 23, b'Oa\xbc\x00\xea\x96\x98\x00'), (332, 84, b'Oa\xbc\x00\xa3\x96\x98\x00'), (106, 18, b'Oa\xbc\x00\xfb\x96\x98\x00'), (228, 28, b'Oa\xbc\x00o>\x0f\x00'), (3332, 122, b'Oa\xbc\x00\xb4\x96\x98\x00'), (116, 16, b'Oa\xbc\x00\xa7\x96\x98\x00'), (314, 28, b'Oa\xbc\x00\xac\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xb1\x96\x98\x00'), (20, 6, b'Oa\xbc\x00\r\x00\x00\x00'), (32, 6, b'Oa\xbc\x00\xeb\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xc9\x96\x98\x00'), (102, 22, b'Oa\xbc\x00\x03\x00\x00\x00'), (40, 7, b'Oa\xbc\x00/\x00\x00\x00'), (52, 8, b'Oa\xbc\x00\xee\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\xed\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\xb8\x96\x98\x00'), (33, 5, b'Oa\xbc\x00\xaf\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xb9\x96\x98\x00'), (110, 5, b'Oa\xbc\x00\xb0\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xc3\x96\x98\x00'), (138, 12, b'Oa\xbc\x00\xbe\x96\x98\x00'), (252, 64, b'Oa\xbc\x00\x1a\x00\x00\x00'), (6232, 18, b'Oa\xbc\x002\x00\x00\x00'), (45, 6, b'Oa\xbc\x00\xf6\x96\x98\x00'), (56, 15, b'Oa\xbc\x00\xf7\x96\x98\x00'), (112, 17, b'Oa\xbc\x00\xd1\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xa4\x96\x98\x00'), (44, 12, b'Oa\xbc\x007\x00\x00\x00'), (401, 13, b'Oa\xbc\x00s>\x0f\x00'), (3664, 127, b'Oa\xbc\x00t>\x0f\x00'), (3668, 128, b'Oa\xbc\x00\xcb\x96\x98\x00'), (24, 7, b'Oa\xbc\x009\x00\x00\x00'), (36, 10, b'Oa\xbc\x00\xa5\x96\x98\x00'), (268, 5, b'Oa\xbc\x00\xd2>\x0f\x00'), (4384, 136, b'Oa\xbc\x00\xbc\x96\x98\x00'), (56, 15, b'Oa\xbc\x00\xd2\x96\x98\x00'), (118, 21, b'Oa\xbc\x00:\x00\x00\x00'), (276, 7, b'Oa\xbc\x00\xb2\x96\x98\x00'), (364, 28, b'Oa\xbc\x00\xad\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xb3\x96\x98\x00'), (144, 23, b'Oa\xbc\x00\xf9\x96\x98\x00'), (144, 17, b'Oa\xbc\x00=\x00\x00\x00'), (76, 6, b'Oa\xbc\x00\xb7\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xfc\x96\x98\x00'), (67, 9, b'Oa\xbc\x00>\x00\x00\x00'), (164, 4, b'Oa\xbc\x00;\x00\x00\x00'), (8, 3, b'Oa\xbc\x00\xf4\x96\x98\x00'), (28, 8, b'Oa\xbc\x00@\x00\x00\x00'), (12, 4, b'Oa\xbc\x00A\x00\x00\x00'), (47, 4, b'Oa\xbc\x00\x19\x00\x00\x00'), (145, 11, b'Oa\xbc\x00B\x00\x00\x00'), (100, 8, b'Oa\xbc\x00\xba\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xc0\x96\x98\x00'), (63, 8, b'Oa\xbc\x00\xc1\x96\x98\x00'), (63, 8, b'Oa\xbc\x00\xc2\x96\x98\x00'), (372, 30, b'Oa\xbc\x00\xb5\x96\x98\x00'), (56, 9, b'Oa\xbc\x00\xe6\x96\x98\x00'), (120, 17, b'Oa\xbc\x00\xca\x96\x98\x00'), (36, 10, b'Oa\xbc\x00\xb6\x96\x98\x00'), (44, 9, b'Oa\xbc\x00\xef\x96\x98\x00'), (88, 13, b'Oa\xbc\x00\xe4\x96\x98\x00'), (56, 12, b'Oa\xbc\x00-\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\xbf\x96\x98\x00'), (40, 6, b'Oa\xbc\x001\x00\x00\x00'), (116, 6, b'Oa\xbc\x00C\x00\x00\x00'), (44, 5, b'Oa\xbc\x00\xe1\x96\x98\x00'), (856, 20, b'Oa\xbc\x00\xbd\x96\x98\x00'), (120, 28, b'Oa\xbc\x00\xdc\x96\x98\x00'), (52, 14, b'Oa\xbc\x00$\x00\x00\x00'), (332, 84, b'Oa\xbc\x000\x00\x00\x00'), (44, 6, b'Oa\xbc\x00\xd7\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xd8\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xc6\x96\x98\x00'), (400, 32, b'Oa\xbc\x00\xc7\x96\x98\x00'), (168, 15, b'Oa\xbc\x00F\x00\x00\x00'), (47, 4, b'Oa\xbc\x00\t\x00\x00\x00'), (28, 8, b'Oa\xbc\x00\xfa\x96\x98\x00'), (372, 30, b'Oa\xbc\x00\xce\x96\x98\x00'), (146, 14, b'Oa\xbc\x00\xec\x96\x98\x00'), (112, 24, b'Oa\xbc\x008\x00\x00\x00'), (28, 8, b'Oa\xbc\x00\xcc\x96\x98\x00'), (40, 11, b'Oa\xbc\x00G\x00\x00\x00'), (16, 5, b'Oa\xbc\x00H\x00\x00\x00'), (12, 4, b'Oa\xbc\x00I\x00\x00\x00'), (16, 5, b'Oa\xbc\x00J\x00\x00\x00'), (20, 5, b'Oa\xbc\x00\xcf\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xe7\x96\x98\x00'), (152, 15, b'Oa\xbc\x00\xf0\x96\x98\x00'), (44, 12, b'Oa\xbc\x00\xd0\x96\x98\x00'), (12, 4, b'Oa\xbc\x00K\x00\x00\x00'), (140, 5, b'Oa\xbc\x00\xdf>\x0f\x00'), (4388, 137, b'Oa\xbc\x00\xd3\x96\x98\x00'), (36, 9, b'Oa\xbc\x00O\x00\x00\x00'), (78, 12, b'Oa\xbc\x00P\x00\x00\x00'), (292, 29, b'Oa\xbc\x00\xdd\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xe5\x96\x98\x00'), (76, 8, b'Oa\xbc\x00R\x00\x00\x00'), (24, 6, b'Oa\xbc\x00S\x00\x00\x00'), (24, 5, b'Oa\xbc\x00\xd4\x96\x98\x00'), (178, 21, b'Oa\xbc\x00N\x00\x00\x00'), (52, 11, b'Oa\xbc\x00%\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\x06\x00\x00\x00'), (104, 22, b'Oa\xbc\x00\xd6\x96\x98\x00'), (24, 5, b'Oa\xbc\x00\xde\x96\x98\x00'), (32, 6, b'Oa\xbc\x00\xd9\x96\x98\x00'), (104, 12, b'Oa\xbc\x00\xdb\x96\x98\x00'), (32, 9, b'Oa\xbc\x00\xda\x96\x98\x00'), (140, 6, b'Oa\xbc\x00&\x00\x00\x00'), (24, 7, b"Oa\xbc\x00'\x00\x00\x00"), (24, 7, b'Oa\xbc\x00\xe0\x96\x98\x00'), (312, 16, b'Oa\xbc\x00X\x00\x00\x00'), (36, 10, b'Oa\xbc\x00Y\x00\x00\x00'), (280, 8, b'Oa\xbc\x00Z\x00\x00\x00'), (276, 7, b'Oa\xbc\x00\xe9\x96\x98\x00'), (40, 11, b'Oa\xbc\x00\xe8\x96\x98\x00'), (56, 13, b'Oa\xbc\x00\xdf\x96\x98\x00'), (36, 7, b'Oa\xbc\x00T\x00\x00\x00'), (136, 10, b'Oa\xbc\x00\xe2\x96\x98\x00'), (332, 18, b'Oa\xbc\x00"\x00\x00\x00'), (860, 21, b'Oa\xbc\x00[\x00\x00\x00'), (224, 10, b'Oa\xbc\x00\\\x00\x00\x00'), (96, 6, b'Oa\xbc\x00\xe3\x96\x98\x00'), (340, 20, b'Oa\xbc\x00W\x00\x00\x00'), (332, 18, b'Oa\xbc\x00E\x00\x00\x00'), (64, 14, b'Oa\xbc\x00Q\x00\x00\x00'), (108, 13, b'Oa\xbc\x00\xf1\x96\x98\x00'), (60, 12, b'Oa\xbc\x00\xfe\x96\x98\x00'), (60, 7, b'Oa\xbc\x00\xfb\x00\x00\x00'), (1364, 100, b'Oa\xbc\x00\x02\x00\x00\x00'), (88, 8, b'Oa\xbc\x00\x00\x97\x98\x00'), (68, 9, b'Oa\xbc\x006\x00\x00\x00'), (32, 9, b'Oa\xbc\x005\x00\x00\x00'), (56, 12, b'Oa\xbc\x00\x01\x97\x98\x00'), (34, 5, b'Oa\xbc\x00a\x00\x00\x00'), (97, 6, b'Oa\xbc\x00\x07\x97\x98\x00'), (132, 34, b'Oa\xbc\x00\x06\x97\x98\x00'), (60, 16, b'Oa\xbc\x00\x0c\x97\x98\x00'), (108, 28, b'Oa\xbc\x00\x14\x00\x00\x00'), (24, 7, b'Oa\xbc\x00\x10\x00\x00\x00'), (60, 7, b'Oa\xbc\x00 \x00\x00\x00'), (60, 7, b'Oa\xbc\x00\n\x00\x00\x00'), (56, 11, b'Oa\xbc\x00\xf3\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xf2\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\x05\x97\x98\x00'), (28, 8, b'Oa\xbc\x00\x04\x97\x98\x00'), (20, 6, b'Oa\xbc\x00?\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\xf5\x96\x98\x00'), (392, 8, b'Oa\xbc\x00e\x00\x00\x00'), (400, 9, b'Oa\xbc\x00\xf8\x96\x98\x00'), (56, 15, b'Oa\xbc\x00g\x00\x00\x00'), (24, 7, b'Oa\xbc\x00h\x00\x00\x00'), (40, 6, b'Oa\xbc\x00f\x00\x00\x00'), (60, 16, b'Oa\xbc\x004\x00\x00\x00'), (120, 18, b'Oa\xbc\x003\x00\x00\x00'), (60, 16, b'Oa\xbc\x00,\x00\x00\x00'), (380, 31, b'Oa\xbc\x00\x1b\x00\x00\x00'), (256, 28, b'Oa\xbc\x00\x01\x00\x00\x00'), (63, 8, b'Oa\xbc\x00\xfd\x96\x98\x00'), (8, 3, b'Oa\xbc\x00i\x00\x00\x00'), (12, 4, b'Oa\xbc\x00\x02\x97\x98\x00'), (60, 7, b'Oa\xbc\x00\x03\x97\x98\x00'), (68, 9, b'Oa\xbc\x00`\x00\x00\x00'), (40, 6, b'Oa\xbc\x00^\x00\x00\x00'), (64, 8, b'Oa\xbc\x00_\x00\x00\x00'), (72, 10, b'Oa\xbc\x00\r\x97\x98\x00'), (96, 15, b'Oa\xbc\x00\x08\x97\x98\x00'), (8, 3, b'Oa\xbc\x00\t\x97\x98\x00'), (12, 4, b'Oa\xbc\x00\x0b\x97\x98\x00'), (56, 15, b'Oa\xbc\x00\n\x97\x98\x00'), (256, 34, b'Oa\xbc\x00c\x00\x00\x00'), (8, 3, b'Oa\xbc\x00j\x00\x00\x00'), (16, 5, b'Oa\xbc\x00+\x00\x00\x00'), (256, 35, b'Oa\xbc\x00b\x00\x00\x00'), (116, 30, b'Oa\xbc\x00.\x00\x00\x00'), (60, 16, b'Oa\xbc\x00d\x00\x00\x00'), (100, 16, b'Oa\xbc\x00')]
XSLIB_SCHEMA = [(40, 11, b''), (112, 9, b''), (40, 11, b''), (1576, 201, b''), (332, 31, b''), (92, 24, b''), (64, 12, b''), (32, 9, b''), (20, 6, b''), (20, 6, b''), (20, 6, b''), (20, 6, b''), (12, 4, b''), (992, 15, b''), (24, 7, b''), (24, 7, b'\x85\x96\x98\x00'), (92, 24, b'Oa\xbc\x00\x8b\x96\x98\x00'), (80, 16, b'Oa\xbc\x00\x93\x96\x98\x00'), (64, 13, b'Oa\xbc\x00\xd5\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\x9e\x96\x98\x00'), (40, 6, b'Oa\xbc\x00\x9f\x96\x98\x00'), (117, 6, b'Oa\xbc\x00\x95\x96\x98\x00'), (80, 16, b'Oa\xbc\x00(\x00\x00\x00'), (48, 6, b'Oa\xbc\x00\xa1\x96\x98\x00'), (252, 64, b'Oa\xbc\x00\x9b\x96\x98\x00'), (80, 11, b'Oa\xbc\x00\x91\x96\x98\x00'), (356, 32, b'Oa\xbc\x00\x94\x96\x98\x00'), (96, 20, b'Oa\xbc\x00\x92\x96\x98\x00'), (116, 10, b'Oa\xbc\x00\x99\x96\x98\x00'), (48, 9, b'Oa\xbc\x00\x97\x96\x98\x00'), (388, 35, b'Oa\xbc\x00\xa0\x96\x98\x00'), (144, 12, b'Oa\xbc\x00\x98\x96\x98\x00'), (72, 15, b'Oa\xbc\x00\x9a\x96\x98\x00'), (108, 23, b'Oa\xbc\x00\xea\x96\x98\x00'), (332, 84, b'Oa\xbc\x00\xa3\x96\x98\x00'), (106, 18, b'Oa\xbc\x00\xb4\x96\x98\x00'), (116, 16, b'Oa\xbc\x00\xa7\x96\x98\x00'), (314, 28, b'Oa\xbc\x00\xac\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xb1\x96\x98\x00'), (20, 6, b'Oa\xbc\x00\r\x00\x00\x00'), (32, 6, b'Oa\xbc\x00\xeb\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xc9\x96\x98\x00'), (102, 22, b'Oa\xbc\x00\x03\x00\x00\x00'), (40, 7, b'Oa\xbc\x00/\x00\x00\x00'), (52, 8, b'Oa\xbc\x00\xee\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\xed\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\xb8\x96\x98\x00'), (33, 5, b'Oa\xbc\x00\xaf\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xb9\x96\x98\x00'), (110, 5, b'Oa\xbc\x00\xb0\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xc3\x96\x98\x00'), (138, 12, b'Oa\xbc\x00\xbe\x96\x98\x00'), (252, 64, b'Oa\xbc\x002\x00\x00\x00'), (45, 6, b'Oa\xbc\x00\xf6\x96\x98\x00'), (56, 15, b'Oa\xbc\x00\xf7\x96\x98\x00'), (112, 17, b'Oa\xbc\x00\xd1\x96\x98\x00'), (12, 4, b'Oa\xbc\x00\xa4\x96\x98\x00'), (44, 12, b'Oa\xbc\x007\x00\x00\x00'), (401, 13, b'Oa\xbc\x00\xcb\x96\x98\x00'), (24, 7, b'Oa\xbc\x009\x00\x00\x00'), (36, 10, b'Oa\xbc\x00\xa5\x96\x98\x00'), (268, 5, b'Oa\xbc\x00\xbc\x96\x98\x00'), (56, 15, b'Oa\xbc\x00\xd2\x96\x98\x00'), (118, 21, b'Oa\xbc\x00:\x00\x00\x00'), (276, 7, b'Oa\xbc\x00\xb2\x96\x98\x00'), (364, 28, b'Oa\xbc\x00\xad\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xb3\x96\x98\x00'), (144, 23, b'Oa\xbc\x00=\x00\x00\x00'), (76, 6, b'Oa\xbc\x00\xb7\x96\x98\x00'), (28, 8, b'Oa\xbc\x00\xfc\x96\x98\x00'), (67, 9, b'Oa\xbc\x00>\x00\x00\x00'), (164, 4, b'Oa\xbc\x00;\x00\x00\x00'), (8, 3, b'Oa\xbc\x00\xf4\x96\x98\x00'), (28, 8, b'Oa\xbc\x00@\x00\x00\x00'), (12, 4, b'Oa\xbc\x00A\x00\x00\x00'), (47, 4, b'Oa\xbc\x00\x19\x00\x00\x00'), (145, 11, b'Oa\xbc\x00B\x00\x00\x00'), (100, 8, b'Oa\xbc\x00\xba\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xc0\x96\x98\x00'), (63, 8, b'Oa\xbc\x00\xc1\x96\x98\x00'), (63, 8, b'Oa\xbc\x00\xc2\x96\x98\x00'), (372, 30, b'Oa\xbc\x00\xb5\x96\x98\x00'), (56, 9, b'Oa\xbc\x00\xe6\x96\x98\x00'), (120, 17, b'Oa\xbc\x00\xca\x96\x98\x00'), (36, 10, b'Oa\xbc\x00\xb6\x96\x98\x00'), (44, 9, b'Oa\xbc\x00\xef\x96\x98\x00'), (88, 13, b'Oa\xbc\x00\xe4\x96\x98\x00'), (56, 12, b'Oa\xbc\x00-\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\xbf\x96\x98\x00'), (40, 6, b'Oa\xbc\x001\x00\x00\x00'), (116, 6, b'Oa\xbc\x00C\x00\x00\x00'), (44, 5, b'Oa\xbc\x00\xbd\x96\x98\x00'), (120, 28, b'Oa\xbc\x00\xdc\x96\x98\x00'), (52, 14, b'Oa\xbc\x00$\x00\x00\x00'), (332, 84, b'Oa\xbc\x000\x00\x00\x00'), (44, 6, b'Oa\xbc\x00\xd7\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xd8\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xc6\x96\x98\x00'), (400, 32, b'Oa\xbc\x00\xc7\x96\x98\x00'), (168, 15, b'Oa\xbc\x00F\x00\x00\x00'), (47, 4, b'Oa\xbc\x00\t\x00\x00\x00'), (28, 8, b'Oa\xbc\x00\xfa\x96\x98\x00'), (372, 30, b'Oa\xbc\x00\xce\x96\x98\x00'), (146, 14, b'Oa\xbc\x00\xec\x96\x98\x00'), (112, 24, b'Oa\xbc\x008\x00\x00\x00'), (28, 8, b'Oa\xbc\x00\xcc\x96\x98\x00'), (40, 11, b'Oa\xbc\x00G\x00\x00\x00'), (16, 5, b'Oa\xbc\x00H\x00\x00\x00'), (12, 4, b'Oa\xbc\x00I\x00\x00\x00'), (16, 5, b'Oa\xbc\x00J\x00\x00\x00'), (20, 5, b'Oa\xbc\x00\xcf\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xe7\x96\x98\x00'), (152, 15, b'Oa\xbc\x00\xf0\x96\x98\x00'), (44, 12, b'Oa\xbc\x00\xd0\x96\x98\x00'), (12, 4, b'Oa\xbc\x00K\x00\x00\x00'), (140, 5, b'Oa\xbc\x00\xd3\x96\x98\x00'), (36, 9, b'Oa\xbc\x00O\x00\x00\x00'), (78, 12, b'Oa\xbc\x00P\x00\x00\x00'), (292, 29, b'Oa\xbc\x00\xdd\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xe5\x96\x98\x00'), (76, 8, b'Oa\xbc\x00R\x00\x00\x00'), (24, 6, b'Oa\xbc\x00S\x00\x00\x00'), (24, 5, b'Oa\xbc\x00\xd4\x96\x98\x00'), (178, 21, b'Oa\xbc\x00N\x00\x00\x00'), (52, 11, b'Oa\xbc\x00%\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\x06\x00\x00\x00'), (104, 22, b'Oa\xbc\x00\xd6\x96\x98\x00'), (24, 5, b'Oa\xbc\x00\xde\x96\x98\x00'), (32, 6, b'Oa\xbc\x00\xd9\x96\x98\x00'), (104, 12, b'Oa\xbc\x00\xdb\x96\x98\x00'), (32, 9, b'Oa\xbc\x00\xda\x96\x98\x00'), (140, 6, b'Oa\xbc\x00&\x00\x00\x00'), (24, 7, b"Oa\xbc\x00'\x00\x00\x00"), (24, 7, b'Oa\xbc\x00\xe0\x96\x98\x00'), (312, 16, b'Oa\xbc\x00X\x00\x00\x00'), (36, 10, b'Oa\xbc\x00Y\x00\x00\x00'), (280, 8, b'Oa\xbc\x00Z\x00\x00\x00'), (276, 7, b'Oa\xbc\x00\xe9\x96\x98\x00'), (40, 11, b'Oa\xbc\x00\xe8\x96\x98\x00'), (56, 13, b'Oa\xbc\x00\xdf\x96\x98\x00'), (36, 7, b'Oa\xbc\x00T\x00\x00\x00'), (136, 10, b'Oa\xbc\x00\xe2\x96\x98\x00'), (332, 18, b'Oa\xbc\x00[\x00\x00\x00'), (224, 10, b'Oa\xbc\x00\\\x00\x00\x00'), (96, 6, b'Oa\xbc\x00\xe3\x96\x98\x00'), (340, 20, b'Oa\xbc\x00W\x00\x00\x00'), (332, 18, b'Oa\xbc\x00E\x00\x00\x00'), (64, 14, b'Oa\xbc\x00Q\x00\x00\x00'), (108, 13, b'Oa\xbc\x00\xf1\x96\x98\x00'), (60, 12, b'Oa\xbc\x00\xfe\x96\x98\x00'), (60, 7, b'Oa\xbc\x00\x02\x00\x00\x00'), (88, 8, b'Oa\xbc\x00\x00\x97\x98\x00'), (68, 9, b'Oa\xbc\x006\x00\x00\x00'), (32, 9, b'Oa\xbc\x005\x00\x00\x00'), (56, 12, b'Oa\xbc\x00\x01\x97\x98\x00'), (34, 5, b'Oa\xbc\x00a\x00\x00\x00'), (97, 6, b'Oa\xbc\x00\x07\x97\x98\x00'), (132, 34, b'Oa\xbc\x00\x06\x97\x98\x00'), (60, 16, b'Oa\xbc\x00\x0c\x97\x98\x00'), (108, 28, b'Oa\xbc\x00\x14\x00\x00\x00'), (24, 7, b'Oa\xbc\x00\x10\x00\x00\x00'), (60, 7, b'Oa\xbc\x00 \x00\x00\x00'), (60, 7, b'Oa\xbc\x00\n\x00\x00\x00'), (56, 11, b'Oa\xbc\x00\xf3\x96\x98\x00'), (24, 7, b'Oa\xbc\x00\xf2\x96\x98\x00'), (16, 5, b'Oa\xbc\x00\x05\x97\x98\x00'), (28, 8, b'Oa\xbc\x00\x04\x97\x98\x00'), (20, 6, b'Oa\xbc\x00?\x00\x00\x00'), (32, 9, b'Oa\xbc\x00\xf5\x96\x98\x00'), (392, 8, b'Oa\xbc\x00e\x00\x00\x00'), (400, 9, b'Oa\xbc\x00\xf8\x96\x98\x00'), (56, 15, b'Oa\xbc\x00g\x00\x00\x00'), (24, 7, b'Oa\xbc\x00h\x00\x00\x00'), (40, 6, b'Oa\xbc\x00f\x00\x00\x00'), (60, 16, b'Oa\xbc\x004\x00\x00\x00'), (120, 18, b'Oa\xbc\x003\x00\x00\x00'), (60, 16, b'Oa\xbc\x00,\x00\x00\x00'), (380, 31, b'Oa\xbc\x00\x1b\x00\x00\x00'), (256, 28, b'Oa\xbc\x00\x01\x00\x00\x00'), (63, 8, b'Oa\xbc\x00\xfd\x96\x98\x00'), (8, 3, b'Oa\xbc\x00i\x00\x00\x00'), (12, 4, b'Oa\xbc\x00\x02\x97\x98\x00'), (60, 7, b'Oa\xbc\x00\x03\x97\x98\x00'), (68, 9, b'Oa\xbc\x00`\x00\x00\x00'), (40, 6, b'Oa\xbc\x00^\x00\x00\x00'), (64, 8, b'Oa\xbc\x00_\x00\x00\x00'), (72, 10, b'Oa\xbc\x00\r\x97\x98\x00'), (96, 15, b'Oa\xbc\x00\x08\x97\x98\x00'), (8, 3, b'Oa\xbc\x00\t\x97\x98\x00'), (12, 4, b'Oa\xbc\x00\x0b\x97\x98\x00'), (56, 15, b'Oa\xbc\x00\n\x97\x98\x00'), (256, 34, b'Oa\xbc\x00c\x00\x00\x00'), (8, 3, b'Oa\xbc\x00j\x00\x00\x00'), (16, 5, b'Oa\xbc\x00+\x00\x00\x00'), (256, 35, b'Oa\xbc\x00b\x00\x00\x00'), (116, 30, b'Oa\xbc\x00.\x00\x00\x00'), (60, 16, b'Oa\xbc\x00d\x00\x00\x00'), (100, 16, b'Oa\xbc\x00')]

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def _resolve_log_file():
    primary = os.path.join(get_app_dir(), "downgrader.log")
    try:
        with open(primary, "a", encoding="utf-8"):
            pass
        return primary
    except Exception:
        fallback_dir = os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
            "TeklaDowngrader",
        )
        try:
            os.makedirs(fallback_dir, exist_ok=True)
            return os.path.join(fallback_dir, "downgrader.log")
        except Exception:
            return primary


LOG_FILE = _resolve_log_file()


_LOG_SINK = None


def _classify_log(msg):
    up = msg.upper()
    if 'EXCEPTION' in up or 'HATA' in up:
        return 'error'
    if 'UYARI' in up or 'EXPLODE' in up:
        return 'warn'
    if 'TAMAMLANDI' in up or 'BASARIYLA' in up:
        return 'success'
    return 'normal'


def _find_primary_db1(src_dir):
    """Pick the main model .db1: <folder>.db1 if present, else the largest .db1 (excluding xslib.db1)."""
    cands = [
        fn for fn in os.listdir(src_dir)
        if fn.lower().endswith('.db1') and fn.lower() != 'xslib.db1'
    ]
    if not cands:
        return None
    folder = os.path.basename(os.path.normpath(src_dir)).lower()
    for fn in cands:
        if fn[:-4].lower() == folder:
            return fn
    return max(cands, key=lambda fn: os.path.getsize(os.path.join(src_dir, fn)))


def write_log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    sink = _LOG_SINK
    if sink is not None:
        try:
            sink(_classify_log(msg), msg)
        except Exception:
            pass
    if sys.stdout is not None:
        try:
            print(line, flush=True)
        except Exception:
            pass
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def read_gzip_or_raw(path):
    with open(path, 'rb') as f:
        raw = f.read()
    if raw[:2] == b'\x1f\x8b':
        return gzip.decompress(raw)
    return raw


def write_gzip(path, data):
    with open(path, 'wb') as raw_f:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw_f, mtime=0) as gz:
            gz.write(data)


def parse_db_tables(data):
    first_t = data.find(b'\x66\xc0\xce\xdb')
    if first_t == -1:
        raise ValueError("Tablo basligi (0xdbc0ce66) bulunamadi!")
    header = data[:first_t]
    pos = first_t
    tables = []
    while True:
        idx = data.find(b'\x66\xc0\xce\xdb', pos)
        if idx == -1:
            break
        v1, v2 = struct.unpack_from('<2I', data, idx + 4)
        arr = struct.unpack_from(f'<{v2}I', data, idx + 12)
        p = idx + 12 + 4 * v2
        rows = []
        while data[p] != 0:
            flag = data[p]
            payload = data[p + 1 : p + 1 + v1]
            ev = data[p + 1 + v1 : p + 1 + v1 + 8]
            rows.append((flag, payload, ev))
            p += 1 + v1 + 8
        p += 1
        nxt = data.find(b'\x66\xc0\xce\xdb', p)
        trailer = data[p:nxt] if nxt != -1 else data[p:]
        tables.append({
            'v1': v1,
            'v2': v2,
            'arr': arr,
            'rows': rows,
            'trailer': trailer,
        })
        pos = p
    return header, tables


def _active_rows(rows):
    # In Tekla DB files, flag == 4 (0x04) is an active row; flag == 12 (0x0c) is a deleted session row.
    return [(f, p, ev) for f, p, ev in rows if f == 4]


def serialize_db_tables(header, tables, schema_list=None, force_std_arr=True):
    chunks = [header]
    n_tables = len(schema_list) if schema_list is not None else len(tables)
    for i in range(n_tables):
        t = tables[i]
        if schema_list is not None:
            v1, v2, trailer = schema_list[i]
        else:
            v1, v2, trailer = t['v1'], t['v2'], t['trailer']
        if force_std_arr:
            arr = (1,) + (0,) * (v2 - 1)
        else:
            arr = t['arr']
        chunks.append(b'\x66\xc0\xce\xdb' + struct.pack('<2I', v1, v2) + struct.pack(f'<{v2}I', *arr))
        for flag, payload, ev in t['rows']:
            if len(payload) != v1:
                raise ValueError(f"Tablo {i} satir boyutu hatali: beklenen {v1}, gelen {len(payload)}")
            chunks.append(bytes([flag]) + payload + ev)
        chunks.append(b'\x00' + trailer)
    return b''.join(chunks)


def _parse_grid_coords(coord_bytes, is_absolute=False):
    s = coord_bytes.split(b'\x00')[0].decode('latin1', errors='ignore').strip()
    if not s:
        return (0.0, 0.0, 0)
    vals = []
    cur = 0.0
    for token in s.split():
        token = token.replace(',', '.')
        if '*' in token:
            parts = token.split('*', 1)
            try:
                cnt = int(parts[0])
                step = float(parts[1])
                if is_absolute:
                    base = vals[-1] if vals else 0.0
                    for k in range(1, cnt + 1):
                        vals.append(base + k * step)
                else:
                    if not vals:
                        vals.append(0.0)
                        cur = 0.0
                    for _ in range(cnt):
                        cur += step
                        vals.append(cur)
            except ValueError:
                pass
        else:
            try:
                v = float(token)
                if is_absolute:
                    vals.append(v)
                else:
                    if not vals:
                        cur = v
                        vals.append(cur)
                    else:
                        cur += v
                        vals.append(cur)
            except ValueError:
                pass
    if not vals:
        return (0.0, 0.0, 0)
    return (min(vals), max(vals), len(vals))


def _normalize_grid_coord_slot(slot_bytes):
    # Replace comma decimal separators with dot inside a 1025-byte null-terminated grid coordinate slot
    raw_s = slot_bytes.split(b'\x00')[0]
    if b',' in raw_s:
        fixed_s = raw_s.replace(b',', b'.')
        return (fixed_s + b'\x00').ljust(len(slot_bytes), b'\x00')[:len(slot_bytes)]
    return slot_bytes


def _upgrade_guid_to_v19(raw_guid_slice):
    s = raw_guid_slice.split(b'\x00')[0].decode('ascii', errors='ignore').strip()
    if s.startswith('ID'):
        b = s.upper().encode('ascii') + b'\x00'
    elif len(s) == 36 and '-' in s:
        b = b'ID' + s.upper().encode('ascii') + b'\x00'
    else:
        return raw_guid_slice
    return b.ljust(len(raw_guid_slice), b'\x00')


def update_idrm_maxid(idrm_path, max_id, domain_guid=None):
    if max_id <= 0 or max_id >= 0x10000000:
        max_id = 500000
    new_max = max(max_id + 10000, 100000)
    cur_guid = domain_guid if (domain_guid and len(domain_guid) == 16) else None

    if os.path.exists(idrm_path) and not cur_guid:
        try:
            raw = read_gzip_or_raw(idrm_path)
            if raw.startswith(b'IdRangeMapper') and len(raw) >= 45:
                cur_guid = bytes(raw[29:45])
        except Exception:
            pass

    if not cur_guid or len(cur_guid) != 16:
        cur_guid = b'\x01' + b'\x00' * 15

    idrm_bytes = (
        b'IdRangeMapper'
        + struct.pack('<IIII', new_max, 0xdbcec0e1, 1, 1)
        + cur_guid
        + struct.pack('<II', 0, new_max)
    )
    write_gzip(idrm_path, idrm_bytes)


def _find_chunk_table(u):
    """Index of the (5, cnt) pair that starts the chunk table in the domain header ints, or None.

    The active domain list in front of it can itself contain a 5, so prefer the position where
    first_id + 32 * cnt matches the end ID stored behind the table.
    """
    end_dom = 5 + (u[4] - 1) * 6
    fallback = None
    for idx in range(max(end_dom, 5), len(u) - 1):
        cnt = u[idx + 1]
        if u[idx] != 5 or cnt <= 0 or idx + 2 + 2 * cnt > len(u):
            continue
        end_pos = idx + 3 + 2 * cnt
        if idx > end_dom and end_pos < len(u) and u[idx - 1] + 32 * cnt == u[end_pos] & 0x3FFFFFFF:
            return idx
        if fallback is None and idx < end_dom + 20:
            fallback = idx
    return fallback


def _chunk_id_range(dom_bytes):
    """(first_id, end_id) covered by the chunk table; IDs outside it belong to no domain."""
    u = struct.unpack_from(f'<{len(dom_bytes) // 4}i', dom_bytes)
    idx = _find_chunk_table(u) if len(u) > 5 else None
    if idx is None:
        return None
    return u[idx - 1], u[idx - 1] + 32 * u[idx + 1]


def _free_ids(id_range, used):
    """Yield unused IDs, first inside the chunk table and only then from 1000 up."""
    for rid in range(*id_range):
        if rid > 0 and rid not in used:
            yield rid
    rid = 1000
    while True:
        if rid not in used and not id_range[0] <= rid < id_range[1]:
            yield rid
        rid += 1


def _normalize_domain_header(dom_bytes):
    # Tekla 2026 writes u[3] = 269..285 (0x10d..0x11d) and adds active domain list / alignment integers before the chunk table.
    # Tekla v19.0 requires u[3] == 13 (0x0d), exactly (n_dom - 1) domain entries (6 ints each, starting at index 5),
    # the first ID of the chunk table at end_dom (4096 in new models, higher once IDs have moved on), followed by (5, cnt) at end_dom + 1 (domain.c, line 3746 & 1602).
    if len(dom_bytes) < 24:
        return dom_bytes
    n_ints = len(dom_bytes) // 4
    rem_bytes = dom_bytes[n_ints * 4:]
    u = list(struct.unpack(f'<{n_ints}i', dom_bytes[:n_ints * 4]))
    u[3] = 13
    n_dom = u[4]

    # 1. Her domain tablosu kaydının d_id > 0 olmasını garanti et (kayıtlar index 5'te başlar, her biri 6 int)
    # Kayit yapisi: (X, idx, guid*4); idx alani 6 + i*6 konumunda. Tekla 2026'da idx hep 0, v19'da 1..n_dom-1 olmali.
    for i in range(n_dom - 1):
        pos = 6 + i * 6
        if pos < len(u):
            u[pos] = i + 1

    # 2. Domain kayıtları bittikten (end_dom) sonra chunk tablosunun (5, cnt) başlangıcını bul
    # Tekla 19 formatında end_dom noktasında tek bir int (chunk tablosunun ilk ID'si) ve ardından (5, cnt) gelmelidir.
    end_dom = 5 + (n_dom - 1) * 6
    actual_5_idx = _find_chunk_table(u)

    if actual_5_idx is not None and actual_5_idx > end_dom + 1:
        # Aktif domain listesini at, (5, cnt) öncesindeki ilk ID'yi koru: her chunk 32 ID'dir, ilk ID kayarsa
        # nesneler yanlış domain'e düşer ve Tekla 19 "Model on disk is corrupted" verir.
        u[end_dom : actual_5_idx] = [u[actual_5_idx - 1]]

    # 3. Chunk tablosundaki d_id == 0 olan boş blokları düzelt (domain.c assertion line 1602)
    idx_5 = end_dom + 1
    if idx_5 + 2 <= len(u) and u[idx_5] == 5:
        cnt = u[idx_5 + 1]
        if idx_5 + 2 + 2 * cnt <= len(u):
            d_start = idx_5 + 2
            s_start = d_start + cnt
            # d_id==0 olanlari 1 yap; size (delta) degerlerine DOKUNMA: toplam delta 0 kalmali (calisan v19 modellerde sum==0)
            for i in range(cnt):
                if u[d_start + i] == 0:
                    u[d_start + i] = 1
            # Opsiyonel varyant: chunk sonrasi bolumde 0x40000000 bayragi (TD_SEGFLAG=1)
            if os.environ.get('TD_SEGFLAG') == '1':
                end_c = s_start + cnt
                if end_c + 6 <= len(u) and u[end_c] == n_dom and u[end_c + 2] == 0 and u[end_c + 3] == 0:
                    u[end_c + 1] |= 0x40000000
                    u[end_c + 4] |= 0x40000000

    return struct.pack(f'<{len(u)}i', *u) + rem_bytes


def _build_rid_lookup(rows):
    # Build lookup map {rid: (f, p, ev)} preferring active rows (f == 4) over deleted rows (f == 12)
    m = {}
    for f, p, ev in rows:
        rid = struct.unpack_from('<I', p, 0)[0]
        if rid not in m or f == 4:
            m[rid] = (f, p, ev)
    return m


def _resolve_string_chain(str_lookup, sid):
    if not sid or sid not in str_lookup:
        return b''
    out = b''
    cur = sid
    seen = set()
    while cur != 0 and cur in str_lookup and cur not in seen:
        seen.add(cur)
        nxt, ch = str_lookup[cur]
        out += ch
        cur = nxt
    return out


def extract_xslib_custom_component_names(xslib_path):
    """Extract raw-byte custom component names from xslib.db1 dynamically by table_type_id."""
    names = set()
    if not xslib_path or not os.path.isfile(xslib_path):
        return names
    try:
        raw = read_gzip_or_raw(xslib_path)
        _, txs = parse_db_tables(raw)
        smap, _, _ = resolve_source_tables(txs, is_xslib=True)
        str_i = smap.get('string')
        comp_i = smap.get('component')
        if str_i is None or comp_i is None:
            return names
        str_lk = {}
        for f, p, _ in txs[str_i]['rows']:
            if f == 4 and len(p) >= 45:
                u4 = struct.unpack_from('<4I', p, 0)
                str_lk[u4[0]] = (u4[1], p[16:45].split(b'\x00', 1)[0])
        for f, p, _ in txs[comp_i]['rows']:
            if f == 4 and len(p) >= 16:
                sid = struct.unpack_from('<I', p, 12)[0]
                nm = _resolve_string_chain(str_lk, sid)
                if nm:
                    names.add(nm)
    except Exception as exc:
        write_log(f"[UYARI] xslib.db1 ozel bilesen adlari okunamadi: {exc}")
    return names


def is_component_supported_v19(comp_num, comp_name_bytes, xslib_custom_names):
    """Return True if a component instance in t[154] is supported natively in Tekla Structures v19.0."""
    if comp_num == 0xFFFFFFFF:
        if xslib_custom_names and comp_name_bytes in xslib_custom_names:
            return True
        cname_str = comp_name_bytes.decode('cp1254', errors='ignore').strip().lower()
        return cname_str in V19_SUPPORTED_PLUGIN_NAMES
    return comp_num in V19_SUPPORTED_COMPONENT_IDS


TABLE_TYPE_IDS = {
    'coordsys': (b'\x03\x00\x00\x00',),
    'string': (b'\x32\x00\x00\x00',),
    'foreign_object': (b'\x37\x00\x00\x00',),
    'user': (b'\x3e\x00\x00\x00',),
    'guid_t1': (b'\x19\x00\x00\x00',),
    'object_attr': (b'\x66\x97\x98\x00', b'\x2d\x00\x00\x00'),
    'strattr_attr': (b'\x31\x00\x00\x00',),
    'partpolygon': (b'\x24\x00\x00\x00',),
    'dblattr_attr': (b'\x30\x00\x00\x00',),
    'line': (b'\x09\x00\x00\x00',),
    'empty_142': (b'\x4b\x00\x00\x00',),
    'detail_component': (b'\x45\x97\x98\x00', b'\x25\x00\x00\x00'),
    'component': (b'\x06\x00\x00\x00',),
    'dblattr': (b'\x26\x00\x00\x00',),
    'strattr': (b'\x27\x00\x00\x00',),
    'projattr': (b'\x22\x00\x00\x00',),
    'guid_t2': (b'\x5b\x00\x00\x00',),
    'hierarchic_obj': (b'\x5c\x00\x00\x00',),
    'view': (b'\xfb\x00\x00\x00',),
    'assembly': (b'\x02\x00\x00\x00',),
    'relation': (b'\x10\x00\x00\x00',),
    'guid_t4': (b'\x20\x00\x00\x00',),
    'part': (b'\x0a\x00\x00\x00',),
    'bolt': (b'\x6b\x00\x00\x00',),
    'part_attr': (b'\x2c\x00\x00\x00',),
    'bolt_attr': (b'\x6c\x00\x00\x00',),
    'bolt_hole': (b'\x98\x00\x00\x00',),
    'positioning': (b'\x77\x00\x00\x00',),
    'poly_wrap': (b'\x7f\x00\x00\x00',),
    'drawing': (b'\x2d\x97\x98\x00', b'\x1b\x00\x00\x00'),
    'object': (b'\x01\x00\x00\x00',),
    'obj_phase': (b'\x8d\x00\x00\x00',),
    'abm_rel': (b'\x84\x00\x00\x00',),
    'obj_id_tbl': (b'\x69\x00\x00\x00',),
    'part_num': (b'\x5e\x00\x00\x00',),
    'asm_num': (b'\x5f\x00\x00\x00',),
    'welding_attr': (b'\x2e\x00\x00\x00',),
    'grid': (b'\x0e\x00\x00\x00',),
    'rastattr': (b'\x1a\x00\x00\x00',),
    'plane': (b'\x8a\x00\x00\x00',),
    'grid_plane': (b'\x8b\x00\x00\x00',),
    'vflt': (b'\x89\x00\x00\x00',),
    'comp_attr_202': (b'\x67\x00\x00\x00',),
}


def parse_db_version(raw):
    """Parse (ver_str, (major, minor)) from a Tekla .db1/.db2 header."""
    head = raw[:32].split(b'\x00', 1)[0].decode('latin1', errors='replace').strip()
    m = re.search(r'(\d+)\.(\d+)', head)
    if not m:
        return (head or 'unknown', None)
    return (f"{m.group(1)}.{m.group(2)}", (int(m.group(1)), int(m.group(2))))


def guess_tekla_version(ver_str, ver_tuple, n_tables=0):
    """Return a clean human-readable Tekla version label from DB version."""
    if not ver_tuple:
        return f"Tekla (v{ver_str})"
    if ver_tuple == (7, 82):
        return "Tekla 19.0"
    if ver_tuple > (9, 66):
        return f"Tekla 2027+ (v{ver_str})"
    if ver_tuple == (9, 66) or n_tables >= 372:
        return "Tekla 2026"
    if ver_tuple == (9, 60):
        return "Tekla 2025"
    return f"Tekla (DB v{ver_str})"


def index_tables_by_type_id(tables):
    """Map permanent 4-byte preceding-trailer table_type_id -> table index."""
    tid_map = {}
    for i in range(1, len(tables)):
        tr = tables[i - 1]['trailer']
        if len(tr) >= 4:
            tid_map[tr[-4:]] = i
    return tid_map


def resolve_source_tables(tables, is_xslib=False):
    """Dynamically resolve logical Tekla table names to source indices using permanent table_type_ids."""
    tid_map = index_tables_by_type_id(tables)
    resolved = {}
    for name, candidates in TABLE_TYPE_IDS.items():
        found = None
        for cid in candidates:
            if cid in tid_map:
                found = tid_map[cid]
                break
        resolved[name] = found
    # Resolve v19 target indices from DB1_SCHEMA / XSLIB_SCHEMA
    schema = XSLIB_SCHEMA if is_xslib else DB1_SCHEMA
    v19_tids = {}
    for i in range(1, len(schema)):
        tr = schema[i - 1][2]
        if len(tr) >= 4:
            v19_tids[tr[-4:]] = i
    target_v19 = {}
    for name, candidates in TABLE_TYPE_IDS.items():
        found = None
        for cid in reversed(candidates):
            if cid in v19_tids:
                found = v19_tids[cid]
                break
        target_v19[name] = found
    return resolved, target_v19, tid_map


def inspect_model_folder(src_dir):
    """Quickly inspect a Tekla model folder before conversion and classify macros."""
    src_dir = os.path.abspath(src_dir)
    if not os.path.isdir(src_dir):
        return {'supported': False, 'reason': 'Seçilen klasör bulunamadı.'}

    primary = _find_primary_db1(src_dir)
    if not primary:
        return {'supported': False, 'reason': 'Klasörde Tekla model veritabanı (.db1) bulunamadı.'}
    is_locked = os.path.exists(os.path.join(src_dir, '.locked'))

    db1_path = os.path.join(src_dir, primary)
    model_name = primary[:-4]
    raw = read_gzip_or_raw(db1_path)
    db_ver, ver_tuple = parse_db_version(raw)

    if ver_tuple is not None and ver_tuple == (7, 82):
        return {
            'supported': False,
            'reason': 'Bu model zaten Tekla Structures v19.0 (DB v7.82) sürümündedir.',
            'db_version': db_ver,
            'model_name': model_name,
        }
    if ver_tuple is not None and ver_tuple < (7, 82):
        return {
            'supported': False,
            'reason': f'Bu model v19.0\'dan daha eski bir sürümdür (DB v{db_ver}).',
            'db_version': db_ver,
            'model_name': model_name,
        }

    try:
        h, t = parse_db_tables(raw)
    except Exception as exc:
        return {
            'supported': False,
            'reason': f'Veritabanı okunamadı (DB v{db_ver}): {exc}',
            'db_version': db_ver,
            'model_name': model_name,
        }

    if len(t) == len(DB1_SCHEMA):
        return {
            'supported': False,
            'reason': 'Bu model zaten Tekla Structures v19.0 (DB v7.82) sürümündedir.',
            'db_version': db_ver,
            'table_count': len(t),
            'model_name': model_name,
        }

    if h.find(b'\xbc\xc0\xce\xdb') == -1:
        return {
            'supported': False,
            'reason': f'Domain başlığı bulunamadı (DB v{db_ver}).',
            'db_version': db_ver,
            'table_count': len(t),
            'model_name': model_name,
        }

    src_map, _, _ = resolve_source_tables(t, is_xslib=False)
    for req in ('object', 'part', 'part_attr', 'string'):
        if src_map.get(req) is None:
            return {
                'supported': False,
                'reason': f'Gerekli veritabanı tablosu bulunamadı ({req}, DB v{db_ver}).',
                'db_version': db_ver,
                'table_count': len(t),
                'model_name': model_name,
            }

    xs_names = extract_xslib_custom_component_names(os.path.join(src_dir, 'xslib.db1'))
    str_lk = {}
    str_i = src_map['string']
    for f, p, _ in t[str_i]['rows']:
        if f == 4 and len(p) >= 45:
            u4 = struct.unpack_from('<4I', p, 0)
            str_lk[u4[0]] = (u4[1], p[16:45].split(b'\x00', 1)[0])

    parts_cnt = sum(1 for f, _, _ in t[src_map['part']]['rows'] if f == 4)
    bolts_cnt = sum(1 for f, _, _ in t[src_map['bolt']]['rows'] if f == 4) if src_map['bolt'] is not None else 0
    grids_cnt = sum(1 for f, _, _ in t[src_map['grid']]['rows'] if f == 4) if src_map['grid'] is not None else 0
    view_i = src_map['view']
    if view_i is not None:
        if t[view_i]['v1'] == 1376:
            views_cnt = sum(1 for f, p, _ in t[view_i]['rows'] if f == 4 and p[640:724].split(b'\x00', 1)[0].strip())
        else:
            views_cnt = sum(1 for f, _, _ in t[view_i]['rows'] if f == 4)
    else:
        views_cnt = 0

    macros_supported = 0
    macros_unsupported = 0
    unsup_counts = {}
    comp_i = src_map['component']
    if comp_i is not None:
        for f, p, _ in t[comp_i]['rows']:
            if f != 4 or len(p) < 16:
                continue
            _, _, comp_num, name_sid = struct.unpack_from('<4I', p, 0)
            cname_b = _resolve_string_chain(str_lk, name_sid)
            if is_component_supported_v19(comp_num, cname_b, xs_names):
                macros_supported += 1
            else:
                macros_unsupported += 1
                cname_s = cname_b.decode('cp1254', errors='replace').strip() or f'#{comp_num}'
                key = (-1 if comp_num == 0xFFFFFFFF else comp_num, cname_s)
                unsup_counts[key] = unsup_counts.get(key, 0) + 1

    unsup_list = [(k[0], k[1], cnt) for k, cnt in sorted(unsup_counts.items(), key=lambda x: -x[1])]
    tekla_hint = guess_tekla_version(db_ver, ver_tuple, len(t))
    return {
        'supported': True,
        'reason': '',
        'db_version': db_ver,
        'tekla_hint': tekla_hint,
        'table_count': len(t),
        'model_name': model_name,
        'parts': parts_cnt,
        'bolts': bolts_cnt,
        'grids': grids_cnt,
        'views': views_cnt,
        'macros_total': macros_supported + macros_unsupported,
        'macros_supported': macros_supported,
        'macros_unsupported': macros_unsupported,
        'unsupported_list': unsup_list,
        'custom_components': len(xs_names),
        'is_locked': is_locked,
        'drawings': count_drawings(src_dir),
    }


def convert_db1_or_xslib(in_path, out_path, is_xslib=False, options=None, xslib_custom_names=None):
    opt = options or {}
    explode_unsupported = opt.get('explode_unsupported_macros', True)
    explode_all = opt.get('explode_all_macros', False)
    migrate_views = opt.get('migrate_views', True)
    fix_bl_to_pl = opt.get('fix_bl_to_pl', True)
    xs_custom_names = xslib_custom_names if xslib_custom_names is not None else set()

    tag = "xslib.db1" if is_xslib else os.path.basename(in_path)
    write_log(f"[convert_db1_or_xslib] Basliyor: {in_path} -> {out_path} (is_xslib={is_xslib})")
    data26 = read_gzip_or_raw(in_path)
    db_version, ver_tuple = parse_db_version(data26)
    h26, t26 = parse_db_tables(data26)
    schema = XSLIB_SCHEMA if is_xslib else DB1_SCHEMA
    n_v19 = len(schema)
    write_log(f"[{tag}] DB v{db_version}, tablo sayisi: {len(t26)} -> Hedef v19 tablo sayisi: {n_v19}")

    if not is_xslib:
        if len(t26) == n_v19 or ver_tuple == (7, 82):
            raise ValueError("Bu model zaten Tekla Structures v19.0 (DB v7.82) sürümündedir!")
        if ver_tuple is not None and ver_tuple < (7, 82):
            raise ValueError(f"Bu model Tekla v19.0'dan daha eski bir sürümdür (DB v{db_version}).")
    else:
        if len(t26) == n_v19 or ver_tuple == (7, 82):
            write_log(f"[{tag}] xslib.db1 zaten v19 formatinda, dogrudan kopyalaniyor.")
            write_gzip(out_path, data26)
            return {
                'parts': 0, 'bolts': 0, 'assemblies': 0, 'macros': 0,
                'macros_kept': 0, 'macros_exploded': 0, 'exploded_details': [],
                'exploded_children_preserved': 0, 'grids': 0, 'views': 0,
                'view_guid_to_id': {}, 'default_view_id': 0, 'objects': 0,
                'max_id': 0, 'domain_guid': b'\x00' * 16, 'db_version': db_version,
            }

    # Dynamic table resolution by permanent 4-byte table_type_id (version-independent & forward-compatible)
    src_map, v19_map, src_tid_map = resolve_source_tables(t26, is_xslib=is_xslib)
    for req in ('object', 'part', 'part_attr', 'string', 'coordsys'):
        if src_map.get(req) is None:
            raise ValueError(f"[{tag}] Gerekli tablo '{req}' bulunamadi (DB v{db_version}, {len(t26)} tablo).")

    def _sidx(name):
        i = src_map.get(name)
        return i if (i is not None and i < len(t26)) else None

    def _tidx(name, fallback=None):
        i = v19_map.get(name)
        return i if i is not None else fallback

    # Validate core table row sizes for safety on unknown intermediate/future Tekla versions
    obj_s = _sidx('object')
    part_s = _sidx('part')
    pa_s = _sidx('part_attr')
    if t26[obj_s]['v1'] not in (63,) and t26[obj_s]['v1'] < 72:
        raise ValueError(f"[{tag}] Desteklenmeyen 'object' satir boyutu: v1={t26[obj_s]['v1']}")
    if t26[part_s]['v1'] not in (56,) and t26[part_s]['v1'] < 64:
        raise ValueError(f"[{tag}] Desteklenmeyen 'part' satir boyutu: v1={t26[part_s]['v1']}")
    if t26[pa_s]['v1'] not in (380,) and t26[pa_s]['v1'] < 372:
        raise ValueError(f"[{tag}] Desteklenmeyen 'part_attr' satir boyutu: v1={t26[pa_s]['v1']}")

    # Build reference lookup maps BEFORE filtering out deleted rows (so active objects referencing
    # shared attribute rows never hit a KeyError), preferring flag == 4
    pa_19_idx = _tidx('part_attr', 177 if is_xslib else 207)
    pa_26_idx = pa_s
    ba_26_idx = _sidx('bolt_attr')
    bh_26_idx = _sidx('bolt_hole')
    pos_26_idx = _sidx('positioning')
    pw_26_idx = _sidx('poly_wrap')
    pa26_map = _build_rid_lookup(t26[pa_26_idx]['rows']) if pa_26_idx is not None else {}
    ba26_map = _build_rid_lookup(t26[ba_26_idx]['rows']) if ba_26_idx is not None else {}
    pos26_map = _build_rid_lookup(t26[pos_26_idx]['rows']) if pos_26_idx is not None else {}

    # Contour plate polygon wrapper redirection map
    poly_wrap_map = {}
    if pw_26_idx is not None:
        for f, p, ev in t26[pw_26_idx]['rows']:
            if len(p) >= 20:
                u_pw = struct.unpack_from('<5I', p, 0)
                if u_pw[0] not in poly_wrap_map or f == 4:
                    poly_wrap_map[u_pw[0]] = u_pw[4]

    # Slotted / oversized bolt hole map
    bolt_hole_map = {}
    if bh_26_idx is not None:
        for f, p, ev in t26[bh_26_idx]['rows']:
            if len(p) >= 28:
                u_bh = struct.unpack_from('<2I5f', p, 0)
                if u_bh[0] not in bolt_hole_map or f == 4:
                    bolt_hole_map[u_bh[0]] = u_bh

    phase_map = {}
    op_26_idx = _sidx('obj_phase')
    if op_26_idx is not None:
        for f, p, ev in t26[op_26_idx]['rows']:
            if len(p) >= 8:
                u_op = struct.unpack_from('<2I', p, 0)
                if u_op[0] not in phase_map or f == 4:
                    phase_map[u_op[0]] = u_op[1]

    rel98_map = {}
    abm_26_idx = _sidx('abm_rel')
    if abm_26_idx is not None:
        for f, p, ev in t26[abm_26_idx]['rows']:
            if len(p) >= 20:
                u_rel = struct.unpack_from('<5I', p, 0)
                if u_rel[2] == 98 and (u_rel[1] not in rel98_map or f == 4):
                    rel98_map[u_rel[1]] = u_rel[4]

    # Filter out deleted session rows (flag == 12) from all source tables
    total_before = sum(len(t['rows']) for t in t26)
    for t in t26:
        t['rows'] = _active_rows(t['rows'])
    total_after = sum(len(t['rows']) for t in t26)
    write_log(f"[{tag}] Aktif satir filtrelemesi (flag==4): {total_before} -> {total_after} satir ({total_before - total_after} silinmis satir temizlendi)")

    # 1. File header: replace modern header with Xsteel\x81 7.82 (16B) + normalized domain header
    dom_idx = h26.find(b'\xbc\xc0\xce\xdb')
    if dom_idx == -1:
        raise ValueError("Domain basligi (0xdbc0cebc) bulunamadi!")
    d1_guid = h26[dom_idx + 28 : dom_idx + 44] if len(h26) >= dom_idx + 44 else b'\x00' * 16
    id_range = _chunk_id_range(h26[dom_idx:])
    if id_range is None:
        raise ValueError(f"[{tag}] ID tablosu okunamadi (DB v{db_version}); bozuk model uretmemek icin durduruldu.")
    dom19 = _normalize_domain_header(h26[dom_idx:])
    if _chunk_id_range(dom19) != id_range:
        raise ValueError(f"[{tag}] ID tablosu dogru aktarilamadi (DB v{db_version}); bozuk model uretmemek icin durduruldu.")
    h19 = b'Xsteel\x81 7.82' + struct.pack('<I', 1) + dom19

    # Copy base tables 0..n_v19-1 dynamically by table_type_id (fallback to index i for legacy tables 0..26)
    t19 = []
    for i in range(n_v19):
        v1, v2, trailer = schema[i]
        src_i = None
        if i >= 1 and len(schema[i - 1][2]) >= 4:
            tid = schema[i - 1][2][-4:]
            cand = src_tid_map.get(tid)
            if cand is not None and t26[cand]['v1'] == v1:
                src_i = cand
        if src_i is None and i < len(t26) and t26[i]['v1'] == v1:
            src_i = i
        rows = list(t26[src_i]['rows']) if src_i is not None else []
        t19.append({'v1': v1, 'v2': v2, 'arr': (1,) + (0,) * (v2 - 1), 'rows': rows, 'trailer': trailer})

    # Collect used rids in v19 tables and build spare domain ID pool
    used_rids = set()
    for i in range(n_v19):
        for f, p, ev in t19[i]['rows']:
            if len(p) >= 4:
                used_rids.add(struct.unpack_from('<I', p, 0)[0])
    for k in ('foreign_object', 'user', 'object_attr', 'strattr_attr', 'partpolygon',
              'line', 'detail_component', 'projattr', 'hierarchic_obj', 'assembly',
              'part', 'part_attr', 'object', 'part_num', 'asm_num', 'welding_attr',
              'bolt', 'grid'):
        si = _sidx(k)
        if si is not None:
            for f, p, ev in t26[si]['rows']:
                if len(p) >= 4:
                    used_rids.add(struct.unpack_from('<I', p, 0)[0])

    spare_pool = []
    seen_spare = set()
    priority_spares = [x for x in (abm_26_idx, op_26_idx, ba_26_idx, pos_26_idx) if x is not None]
    all_spare_candidates = priority_spares + [i for i in range(n_v19, len(t26)) if i not in priority_spares]
    for st_idx in all_spare_candidates:
        if st_idx < len(t26):
            for f, p, ev in t26[st_idx]['rows']:
                if len(p) >= 4:
                    rid = struct.unpack_from('<I', p, 0)[0]
                    if rid > 0 and rid not in used_rids and rid not in seen_spare:
                        seen_spare.add(rid)
                        spare_pool.append((4, rid, ev))

    def _spare_gen():
        for item in spare_pool:
            used_rids.add(item[1])
            yield item
        default_ev = struct.pack('<2I', 1, 0)
        source_ids = {struct.unpack_from('<I', p, 0)[0] for t in t26 for _, p, _ in t['rows'] if len(p) >= 4}
        for rid in _free_ids(id_range, used_rids | source_ids):
            used_rids.add(rid)
            yield (4, rid, default_ev)

    spare_iter = _spare_gen()

    # 2. Grid: raster [46] & rastattr [74] <- modern merged grid (v1 >= 6264) or legacy split grid (v1 == 112)
    grid_count = 0
    grid_s = _sidx('grid')
    if not is_xslib and grid_s is not None:
        if t26[grid_s]['v1'] >= 6264:
            r46_rows = []
            r74_rows = []
            for f, b26, ev in t26[grid_s]['rows']:
                x_slot = _normalize_grid_coord_slot(b26[36:1061])
                y_slot = _normalize_grid_coord_slot(b26[1061:2086])
                z_slot = _normalize_grid_coord_slot(b26[2086:3111])
                min_x, max_x, nx = _parse_grid_coords(x_slot, is_absolute=False)
                min_y, max_y, ny = _parse_grid_coords(y_slot, is_absolute=False)
                min_z, max_z, nz = _parse_grid_coords(z_slot, is_absolute=True)
                rid, g_flag = struct.unpack_from('<2I', b26, 0)
                r19 = (
                    struct.pack('<6I', rid, g_flag, nx, ny, nz, 0) +
                    struct.pack('<6d', min_x, max_x, min_y, max_y, min_z, max_z) +
                    b'\x00' * 40
                )
                coords_3075 = x_slot + y_slot + z_slot
                ra19 = b26[0:4] + b'\x00\x00\x00\x00' + coords_3075 + b26[3111:6188] + b26[6192:6264]
                r46_rows.append((f, r19, ev))
                r74_rows.append((f, ra19, ev))
                grid_count += 1
            t19[46]['rows'] = r46_rows
            t19[74]['rows'] = r74_rows
        elif t26[grid_s]['v1'] == 112:
            grid_count = len(t19[46]['rows'])

    # 3. Adaptive direct slice / expansion table migrations (passthrough when src_v1 == target_v1)
    # foreign_object (401B in v19; 361B+ in modern)
    i19, i26 = _tidx('foreign_object'), _sidx('foreign_object')
    if i19 is not None and i26 is not None and t26[i26]['v1'] != 401 and t26[i26]['v1'] >= 361:
        t19[i19]['rows'] = [
            (f, b26[0:8] + b26[8:16] * 3 + b'\x00' * 4 + b26[16:20] + b'\x00' * 20 + b26[20:361], ev)
            for f, b26, ev in t26[i26]['rows']
        ]
    # user (164B in v19; 180B+ in 2026+)
    i19, i26 = _tidx('user'), _sidx('user')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 164:
        t19[i19]['rows'] = [(f, b26[:164], ev) for f, b26, ev in t26[i26]['rows']]
    # strattr_attr (116B in v19; 120B+ in modern)
    i19, i26 = _tidx('strattr_attr'), _sidx('strattr_attr')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 116:
        t19[i19]['rows'] = [(f, b26[:116], ev) for f, b26, ev in t26[i26]['rows']]
    # partpolygon (332B in v19; 456B+ in modern)
    i19, i26 = _tidx('partpolygon'), _sidx('partpolygon')
    if i19 is not None and i26 is not None and t26[i26]['v1'] != 332 and t26[i26]['v1'] >= 456:
        t19[i19]['rows'] = [
            (f, b26[0:12] + struct.pack('<30f', *struct.unpack_from('<30d', b26, 16)) + b26[256:456], ev)
            for f, b26, ev in t26[i26]['rows']
        ]
    # line (28B)
    i19, i26 = _tidx('line'), _sidx('line')
    if i19 is not None and i26 is not None and t26[i26]['v1'] >= 28:
        t19[i19]['rows'] = [(f, b26[0:12] + struct.pack('<I', 1) + b26[16:28], ev) for f, b26, ev in t26[i26]['rows']]
    # detail_component (32B in v19; 36B/86B+ in modern)
    i19, i26 = _tidx('detail_component'), _sidx('detail_component')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 32:
        t19[i19]['rows'] = [(f, b26[:32], ev) for f, b26, ev in t26[i26]['rows']]
    # projattr (860B in v19; 1536B in 2025/2026)
    i19, i26 = _tidx('projattr'), _sidx('projattr')
    if i19 is not None and i26 is not None and t26[i26]['v1'] != 860:
        if t26[i26]['v1'] >= 1536:
            t19[i19]['rows'] = [
                (f, b26[0:254] + b26[336:418] + b26[828:1074] + b26[1113:1359] + b'\x00' * 4 + b26[1516:1536] + b'\x00' * 8, ev)
                for f, b26, ev in t26[i26]['rows']
            ]
        elif len(t26[i26]['rows']) > 0:
            write_log(f"[UYARI] [{tag}] Bilinmeyen projattr boyutu (v1={t26[i26]['v1']}), proje ozellikleri bos birakiliyor.")
            t19[i19]['rows'] = []
    # hierarchic_obj (96B in v19; 272B+ in 2026+)
    i19, i26 = _tidx('hierarchic_obj'), _sidx('hierarchic_obj')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 96:
        t19[i19]['rows'] = [(f, b26[:96], ev) for f, b26, ev in t26[i26]['rows']]
    # assembly (88B in v19; 92B+ in modern)
    i19, i26 = _tidx('assembly'), _sidx('assembly')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 88:
        t19[i19]['rows'] = [(f, b26[:88], ev) for f, b26, ev in t26[i26]['rows']]
    asm_count = len(t19[i19]['rows']) if i19 is not None else 0
    # part_numbering (64B in v19; 68B+ in modern) & assembly_numbering (72B in v19; 76B+ in modern)
    i19, i26 = _tidx('part_num'), _sidx('part_num')
    if i19 is not None and i26 is not None and t26[i26]['v1'] >= 68:
        t19[i19]['rows'] = [(f, b26[0:4] + b26[8:68], ev) for f, b26, ev in t26[i26]['rows']]
    i19, i26 = _tidx('asm_num'), _sidx('asm_num')
    if i19 is not None and i26 is not None and t26[i26]['v1'] >= 76:
        t19[i19]['rows'] = [(f, b26[0:4] + b26[8:76], ev) for f, b26, ev in t26[i26]['rows']]
    # welding_attr (60B in v19; 104B+ in modern)
    i19, i26 = _tidx('welding_attr'), _sidx('welding_attr')
    if i19 is not None and i26 is not None and t26[i26]['v1'] > 60:
        t19[i19]['rows'] = [(f, b26[:60], ev) for f, b26, ev in t26[i26]['rows']]
    # drawing (empty)
    drw_19 = _tidx('drawing', 178 if is_xslib else 208)
    t19[drw_19]['rows'] = []

    # 3.5. Macro / Component Support Check & Safe Explode (main .db1 only)
    comp_tbl_idx = _tidx('component', 126 if is_xslib else 154)
    dc_19_idx = _tidx('detail_component', 125 if is_xslib else 153)
    empty_142_idx = _tidx('empty_142', 114 if is_xslib else 142)
    str_19_idx = _tidx('string', 53 if is_xslib else 75)
    str_26_idx = _sidx('string')
    cs_19_idx = _tidx('coordsys', 43 if is_xslib else 64)
    dblattr_19_idx = _tidx('dblattr', 132 if is_xslib else 160)
    strattr_19_idx = _tidx('strattr', 133 if is_xslib else 161)
    comp_202_idx = _tidx('comp_attr_202', 202 if not is_xslib else None)

    exploded_comp_ids = set()
    exploded_macro_summary = {}
    macros_kept = 0
    macros_exploded = 0
    if not is_xslib and comp_tbl_idx is not None and comp_tbl_idx < len(t19):
        str_lk_26 = {}
        for _, p_s, _ in t26[str_26_idx]['rows']:
            if len(p_s) >= 45:
                u4 = struct.unpack_from('<4I', p_s, 0)
                str_lk_26[u4[0]] = (u4[1], p_s[16:45].split(b'\x00', 1)[0])

        kept_comp_rows = []
        for f, p, ev in t19[comp_tbl_idx]['rows']:
            if len(p) < 16:
                kept_comp_rows.append((f, p, ev))
                continue
            comp_rid, _, comp_num, name_sid = struct.unpack_from('<4I', p, 0)
            cname_b = _resolve_string_chain(str_lk_26, name_sid)
            supported = is_component_supported_v19(comp_num, cname_b, xs_custom_names)
            if explode_all or (explode_unsupported and not supported):
                exploded_comp_ids.add(comp_rid)
                cname_s = cname_b.decode('cp1254', errors='replace').strip() or f'#{comp_num}'
                key = (-1 if comp_num == 0xFFFFFFFF else comp_num, cname_s)
                exploded_macro_summary[key] = exploded_macro_summary.get(key, 0) + 1
                macros_exploded += 1
            else:
                kept_comp_rows.append((f, p, ev))
                macros_kept += 1

        if exploded_comp_ids:
            t19[comp_tbl_idx]['rows'] = kept_comp_rows
            t19[dc_19_idx]['rows'] = [
                (f, p, ev) for f, p, ev in t19[dc_19_idx]['rows']
                if struct.unpack_from('<I', p, 0)[0] not in exploded_comp_ids
            ]
            # Remove component secondary-part input list (t20), coordsys (t64), and component UDAs (t160/t161/t202)
            t19[20]['rows'] = [
                (f, p, ev) for f, p, ev in t19[20]['rows']
                if len(p) < 8 or struct.unpack_from('<3I', p, 0)[1] not in exploded_comp_ids
            ]
            t19[cs_19_idx]['rows'] = [
                (f, p, ev) for f, p, ev in t19[cs_19_idx]['rows']
                if struct.unpack_from('<I', p, 0)[0] not in exploded_comp_ids
            ]
            for attr_tbl in (dblattr_19_idx, strattr_19_idx, comp_202_idx):
                if attr_tbl is not None and attr_tbl < len(t19):
                    t19[attr_tbl]['rows'] = [
                        (f, p, ev) for f, p, ev in t19[attr_tbl]['rows']
                        if len(p) < 12 or struct.unpack_from('<3I', p, 0)[2] not in exploded_comp_ids
                    ]
    elif comp_tbl_idx is not None and comp_tbl_idx < len(t19):
        macros_kept = len(t19[comp_tbl_idx]['rows'])

    macro_count = len(t19[dc_19_idx]['rows']) + len(t19[empty_142_idx]['rows']) + macros_kept

    # 4. Object [209/179] & Object_Attr [114/88]
    oa_19_idx, oa_26_idx = _tidx('object_attr', 88 if is_xslib else 114), _sidx('object_attr')
    obj_19_idx, obj_26_idx = _tidx('object', 179 if is_xslib else 209), obj_s

    oa26_pool = {}
    if oa_26_idx is not None and t26[oa_26_idx]['v1'] >= 48:
        for f, p, ev in t26[oa_26_idx]['rows']:
            u_oa = struct.unpack_from('<12I', p, 0)
            key6 = (u_oa[1], u_oa[2], u_oa[3], u_oa[5], u_oa[6], u_oa[7])
            oa26_pool.setdefault(key6, []).append((f, u_oa[0], ev))

    oa_dedup = {}
    oa_rows = []
    obj_rows = []
    valid_obj_ids = set()
    obj_owner_map = {}
    exploded_children_preserved = 0

    if obj_26_idx is not None and t26[obj_26_idx]['v1'] >= 72:
        for f, b26, ev in t26[obj_26_idx]['rows']:
            u26 = struct.unpack_from('<18I', b26, 0)
            rid = u26[0]
            obj_type = u26[7]
            # Skip post-v19 object types (e.g. 105 = new grid plane) and exploded macro wrapper objects
            if obj_type >= 100 or rid in exploded_comp_ids:
                continue
            valid_obj_ids.add(rid)
            obj_owner_map[rid] = u26[16]
            ph = phase_map.get(rid, 0)
            obj_sub = 3 if (obj_type == 30 and u26[8] == 0) else u26[8]

            father_id = u26[1]
            owner_id = u26[2]
            u13_flag = u26[13]
            if father_id in exploded_comp_ids:
                # Explode: detach child part/bolt/weld/cut/point into a standalone model object
                father_id = rid
                if owner_id in exploded_comp_ids:
                    owner_id = rid
                u13_flag = ((u13_flag & 0x3F80) >> 7) | (u13_flag & ~0x3F80)
                exploded_children_preserved += 1

            oa_tuple = (u26[7], obj_sub, u13_flag, ph, u26[15], u26[16], u26[17])
            if oa_tuple not in oa_dedup:
                key6 = (u26[7], obj_sub, u13_flag, u26[15], u26[16], u26[17])
                if key6 in oa26_pool and oa26_pool[key6]:
                    oa_f, oa_rid, oa_ev = oa26_pool[key6].pop(0)
                else:
                    oa_f, oa_rid, oa_ev = next(spare_iter)
                oa_dedup[oa_tuple] = oa_rid
                oa_rows.append((oa_f, struct.pack('<8I', oa_rid, *oa_tuple), oa_ev))
            else:
                oa_rid = oa_dedup[oa_tuple]

            u19_2 = rel98_map.get(rid, 0 if (father_id == 0 and owner_id == 0) else rid)
            guid_str = b'ID' + str(uuid.UUID(bytes_le=b26[12:28])).upper().encode('ascii') + b'\x00'
            b_o19 = struct.pack('<6I', rid, oa_rid, u19_2, 0, father_id, owner_id) + guid_str
            obj_rows.append((f, b_o19, ev))

        t19[oa_19_idx]['rows'] = oa_rows
        t19[obj_19_idx]['rows'] = obj_rows
    elif obj_26_idx is not None and t26[obj_26_idx]['v1'] == 63:
        # Legacy v19-compatible 63B object table passthrough
        for _, p, _ in t19[obj_19_idx]['rows']:
            valid_obj_ids.add(struct.unpack_from('<I', p, 0)[0])
        obj_rows = t19[obj_19_idx]['rows']

    if exploded_comp_ids:
        write_log(
            f"[EXPLODE] [{tag}] {macros_exploded} adet makro patlatildi, "
            f"{exploded_children_preserved} adet alt obje (parca/plaka/kesim/civata/kaynak) bagimsiz olarak korundu."
        )

    # 5. Plane & Grid UDA restoration (plane/grid_plane/grid -> t160/t161 + t122/t116)
    plane_26_idx = _sidx('plane')
    grid_plane_26_idx = _sidx('grid_plane')
    has_plane_rows = plane_26_idx is not None and len(t26[plane_26_idx]['rows']) > 0
    has_gplane_rows = grid_plane_26_idx is not None and len(t26[grid_plane_26_idx]['rows']) > 0
    has_grid_rows = (not is_xslib) and grid_s is not None and t26[grid_s]['v1'] >= 6264 and len(t26[grid_s]['rows']) > 0
    if has_plane_rows or has_gplane_rows or has_grid_rows:
        strattr_attr_idx = _tidx('strattr_attr', 90 if is_xslib else 116)
        dblattr_attr_idx = _tidx('dblattr_attr', 95 if is_xslib else 122)
        strattr_idx = strattr_19_idx
        dblattr_idx = dblattr_19_idx

        dblattr_cache = {}
        for _, p, _ in t19[dblattr_attr_idx]['rows']:
            rid = struct.unpack_from('<I', p, 0)[0]
            nm = p[16:].split(b'\x00')[0]
            dblattr_cache[(nm, p[8:16])] = rid

        strattr_cache = {}
        for _, p, _ in t19[strattr_attr_idx]['rows']:
            rid = struct.unpack_from('<I', p, 0)[0]
            nm = p[8:29].split(b'\x00')[0]
            val = p[29:].split(b'\x00')[0]
            strattr_cache[(nm, val)] = rid

        existing_dbl = set()
        for _, p, _ in t19[dblattr_idx]['rows']:
            u = struct.unpack_from('<6I', p, 0)
            existing_dbl.add((u[2], u[5]))

        existing_str = set()
        for _, p, _ in t19[strattr_idx]['rows']:
            u = struct.unpack_from('<6I', p, 0)
            existing_str.add((u[2], u[5]))

        def _get_or_create_dblattr(name_bytes, attr_type_u1, val_float):
            val_bytes = struct.pack('<d', float(val_float))
            key = (name_bytes, val_bytes)
            if key in dblattr_cache:
                return dblattr_cache[key]
            sf, srid, sev = next(spare_iter)
            payload = struct.pack('<2I', srid, attr_type_u1) + val_bytes + name_bytes.ljust(28, b'\x00')[:28]
            t19[dblattr_attr_idx]['rows'].append((sf, payload, sev))
            dblattr_cache[key] = srid
            return srid

        def _get_or_create_strattr(name_bytes, val_bytes):
            key = (name_bytes, val_bytes)
            if key in strattr_cache:
                return strattr_cache[key]
            sf, srid, sev = next(spare_iter)
            payload = (
                struct.pack('<2I', srid, 2) +
                name_bytes.ljust(21, b'\x00')[:21] +
                val_bytes.ljust(87, b'\x00')[:87]
            )
            t19[strattr_attr_idx]['rows'].append((sf, payload, sev))
            strattr_cache[key] = srid
            return srid

        uda_restored = 0

        def _attach_dbl(obj_rid, name_bytes, attr_type_u1, hash_u5, val_float):
            nonlocal uda_restored
            if (obj_rid, hash_u5) in existing_dbl:
                return
            attr_rid = _get_or_create_dblattr(name_bytes, attr_type_u1, val_float)
            sf, srid, sev = next(spare_iter)
            owner_id = obj_owner_map.get(obj_rid, 0)
            t19[dblattr_idx]['rows'].append((sf, struct.pack('<6I', srid, attr_rid, obj_rid, owner_id, 0, hash_u5), sev))
            existing_dbl.add((obj_rid, hash_u5))
            uda_restored += 1

        def _attach_str(obj_rid, name_bytes, hash_u5, val_bytes):
            nonlocal uda_restored
            if (obj_rid, hash_u5) in existing_str:
                return
            attr_rid = _get_or_create_strattr(name_bytes, val_bytes)
            sf, srid, sev = next(spare_iter)
            owner_id = obj_owner_map.get(obj_rid, 0)
            t19[strattr_idx]['rows'].append((sf, struct.pack('<6I', srid, attr_rid, obj_rid, owner_id, 0, hash_u5), sev))
            existing_str.add((obj_rid, hash_u5))
            uda_restored += 1

        if has_plane_rows:
            for _, p, _ in t26[plane_26_idx]['rows']:
                if len(p) < 276:
                    continue
                plane_rid = struct.unpack_from('<I', p, 0)[0]
                if plane_rid not in valid_obj_ids:
                    continue
                pname = p[4:84].split(b'\x00')[0]
                pwidth = struct.unpack_from('<d', p, 264)[0]
                pmag = float(struct.unpack_from('<I', p, 272)[0])
                if pname:
                    _attach_str(plane_rid, b'PlaneName', 2589889927, pname)
                _attach_dbl(plane_rid, b'PlaneWidth', 1, 1710498250, pwidth)
                _attach_dbl(plane_rid, b'PlaneMagnetic', 0, 2973468768, pmag)

        if has_gplane_rows:
            for _, p, _ in t26[grid_plane_26_idx]['rows']:
                if len(p) < 100:
                    continue
                plane_rid = struct.unpack_from('<I', p, 0)[0]
                if plane_rid not in valid_obj_ids:
                    continue
                plabel = p[4:40].split(b'\x00')[0]
                ext_l, ext_r, ext_b, ext_a = struct.unpack_from('<4d', p, 40)
                drw_vis, auto_dim = struct.unpack_from('<2I', p, 88)
                if plabel:
                    _attach_str(plane_rid, b'PlaneLabel', 92955672, plabel)
                _attach_dbl(plane_rid, b'LineExtLeft', 1, 614501844, ext_l)
                _attach_dbl(plane_rid, b'LineExtRight', 1, 3815665967, ext_r)
                _attach_dbl(plane_rid, b'LineExtBelow', 1, 3976891748, ext_b)
                _attach_dbl(plane_rid, b'LineExtAbove', 1, 520809552, ext_a)
                _attach_dbl(plane_rid, b'DrwVisibility', 0, 1253190299, float(drw_vis))
                _attach_dbl(plane_rid, b'AutoDimension', 0, 2099978391, float(auto_dim))
                _attach_dbl(plane_rid, b'Color', 0, 686753347, 1.0)
                _attach_dbl(plane_rid, b'Locked', 0, 1004690986, 0.0)
                _attach_dbl(plane_rid, b'ExtForMagneticArea', 1, 1471100761, 0.0)

        if has_grid_rows:
            for _, b26, _ in t26[grid_s]['rows']:
                if len(b26) < 6264:
                    continue
                gid = struct.unpack_from('<I', b26, 0)[0]
                if gid not in valid_obj_ids:
                    continue
                gx0, gy0, gz0 = struct.unpack_from('<3d', b26, 6240)
                _attach_dbl(gid, b'GridX0', 1, 2893220222, gx0)
                _attach_dbl(gid, b'GridY0', 1, 2893285821, gy0)
                _attach_dbl(gid, b'GridZ0', 1, 2893351420, gz0)
                _attach_dbl(gid, b'Magnetic', 0, 3803923492, 0.0)
                _attach_dbl(gid, b'LockPlanes', 0, 787467554, 0.0)
                _attach_dbl(gid, b'Color', 0, 686753347, 1.0)
                _attach_dbl(gid, b'ExtForMagneticArea', 1, 1471100761, 0.0)

        if uda_restored:
            write_log(f"[{tag}] Grid/Duzlem UDA aktarimi: {uda_restored} ozellik satiri geri yuklendi.")

    # 6. Part, Bolt, Part_Attr, Positioning, Coordsys
    p_19_idx, p_26_idx = _tidx('part', 163 if is_xslib else 193), part_s
    bolt_26_idx = _sidx('bolt')
    cs_idx = cs_19_idx
    str_idx = str_19_idx

    bolt_rids = {struct.unpack_from('<I', p, 0)[0] for f, p, ev in t26[bolt_26_idx]['rows']} if bolt_26_idx is not None else set()

    # Filter obj_id_tbl (211 / 181) to valid_obj_ids, and point bolt rows to zero_pn_id
    pn_19_idx = _tidx('part_num', 185 if is_xslib else 215)
    zero_pn_id = 0
    for f, p, ev in t19[pn_19_idx]['rows']:
        u_pn = struct.unpack_from('<5I', p, 0)
        if u_pn[1] == 0 and u_pn[2] == 0 and u_pn[4] == 0:
            zero_pn_id = u_pn[0]
            break

    obj_id_tbl_idx = _tidx('obj_id_tbl', 181 if is_xslib else 211)
    new_211_rows = []
    for f, p, ev in t19[obj_id_tbl_idx]['rows']:
        u211 = struct.unpack('<3I', p)
        rid = u211[0]
        if rid not in valid_obj_ids:
            continue
        if rid in bolt_rids and zero_pn_id != 0:
            p = struct.pack('<3I', rid, 0, zero_pn_id)
        new_211_rows.append((f, p, ev))
    t19[obj_id_tbl_idx]['rows'] = new_211_rows

    cs_bolt_map = {}
    cs_kept_rows = []
    for f, p, ev in t19[cs_idx]['rows']:
        rid = struct.unpack_from('<I', p, 0)[0]
        if rid in bolt_rids:
            cs_bolt_map[rid] = p
        else:
            cs_kept_rows.append((f, p, ev))
    t19[cs_idx]['rows'] = cs_kept_rows

    # Sanitize single-chunk root strings in string table (BL<digit> -> PL<digit>, never touching BLL)
    bl_str_fixed = 0
    if fix_bl_to_pl:
        new_str_rows = []
        for f, p, ev in t19[str_idx]['rows']:
            u4 = struct.unpack_from('<4I', p, 0)
            if u4[1] == 0 and u4[2] != 0xFFFFFFFF:
                raw_s = p[16:45].split(b'\x00')[0]
                if re.match(rb'^BL\d', raw_s):
                    new_s = b'PL' + raw_s[2:]
                    new_hash = zlib.crc32(new_s) & 0x7fffffff
                    p = struct.pack('<4I', u4[0], 0, new_hash, u4[3]) + (new_s + b'\x00').ljust(29, b'\x00')[:29]
                    bl_str_fixed += 1
            new_str_rows.append((f, p, ev))
        t19[str_idx]['rows'] = new_str_rows
        if bl_str_fixed:
            write_log(f"[{tag}] String tablosunda {bl_str_fixed} adet BL->PL profil metni duzeltildi.")

    # String lookup map for bolt standard strings (Table 75 in .db1, Table 53 in xslib.db1)
    # Each 45-byte row has a 16-byte header <4I = (rid, next_rid, hash_val, ref_count)
    # and up to 28 chars + null terminator at bytes [16:45].
    str_row_lookup = {}
    for f, p, ev in t19[str_idx]['rows']:
        u4 = struct.unpack_from('<4I', p, 0)
        str_row_lookup[u4[0]] = (u4[1], u4[2], p[16:45].split(b'\x00')[0])
    str_map = {}
    for rid, (nxt, hval, chunk) in str_row_lookup.items():
        if hval == 0xFFFFFFFF:
            continue
        full_s = chunk
        cur_nxt = nxt
        visited = {rid}
        while cur_nxt != 0 and cur_nxt in str_row_lookup and cur_nxt not in visited:
            visited.add(cur_nxt)
            cur_nxt, _, c_chunk = str_row_lookup[cur_nxt]
            full_s += c_chunk
        str_map[full_s] = rid

    def _fmt_f(val):
        v = round(float(val), 2)
        if v == 0.0:
            v = 0.0
        return f"{v:g}"

    pa19_rows = []
    p19_rows = []
    pa_pair_map = {}
    used_pa_ids = set()
    bl_pa_fixed = 0

    if p_26_idx is not None and t26[p_26_idx]['v1'] >= 64:
        for f, b26, ev in t26[p_26_idx]['rows']:
            rid, pa_id, pos_id, p1, p2, poly_id, cs_attr_id, _ = struct.unpack_from('<8I', b26, 0)
            poly_id = poly_wrap_map.get(poly_id, poly_id)
            pair = (pa_id, pos_id)
            if pair not in pa_pair_map:
                if pa_id in pa26_map:
                    pa_f, pa_bytes, pa_ev = pa26_map[pa_id]
                else:
                    write_log(f"[UYARI] [{tag}] pa_id={pa_id} bulunamadi, varsayilan bos part_attr kullaniliyor.")
                    pa_f, pa_bytes, pa_ev = f, b'\x00' * 372, ev
                if pos_id in pos26_map:
                    _, pos_bytes, _ = pos26_map[pos_id]
                else:
                    write_log(f"[UYARI] [{tag}] pos_id={pos_id} bulunamadi, varsayilan bos positioning kullaniliyor.")
                    pos_bytes = b'\x00' * 52
                if pa_id not in used_pa_ids:
                    new_pa_id = pa_id
                    used_pa_ids.add(pa_id)
                else:
                    pa_f, new_pa_id, pa_ev = next(spare_iter)
                pa19 = struct.pack('<I', new_pa_id) + pa_bytes[4:20] + pos_bytes[4:52] + pa_bytes[20:76] + pa_bytes[116:372]
                if fix_bl_to_pl and pa19[124:127] == b'BL\x00':
                    pa19 = pa19[:124] + b'PL' + pa19[126:]
                    bl_pa_fixed += 1
                pa19_rows.append((pa_f, pa19, pa_ev))
                pa_pair_map[pair] = new_pa_id
            else:
                new_pa_id = pa_pair_map[pair]

            p19 = struct.pack('<6I', rid, new_pa_id, p1, p2, poly_id, cs_attr_id) + b26[32:64]
            p19_rows.append((f, p19, ev))
    elif p_26_idx is not None and t26[p_26_idx]['v1'] == 56:
        # Legacy v19-compatible 56B part + 380B part_attr passthrough
        p19_rows = list(t19[p_19_idx]['rows'])
        pa19_rows = list(t19[pa_19_idx]['rows'])
        if fix_bl_to_pl:
            fixed_pa = []
            for pa_f, pa_b, pa_ev in pa19_rows:
                if len(pa_b) >= 127 and pa_b[124:127] == b'BL\x00':
                    pa_b = pa_b[:124] + b'PL' + pa_b[126:]
                    bl_pa_fixed += 1
                fixed_pa.append((pa_f, pa_b, pa_ev))
            pa19_rows = fixed_pa

    if bl_pa_fixed:
        write_log(f"[{tag}] part_attr tablosunda {bl_pa_fixed} adet BL->PL levha profil oneki duzeltildi.")

    part_count = len(p19_rows)

    # Identify or create a 1-point (0,0,0) partpolygon for single-bolt groups with poly_id == 0
    poly_19_idx = _tidx('partpolygon', 94 if is_xslib else 121)
    bolt_poly_ids = set()
    single_bolt_poly_id = 0
    for f, p, ev in t19[poly_19_idx]['rows']:
        u3 = struct.unpack_from('<3I', p, 0)
        i50 = struct.unpack_from('<50i', p, 132)
        if u3[1] == 0 and i50[20] == 0 and i50[21] == 0x7fffffff:
            c30 = struct.unpack_from('<30f', p, 12)
            if c30[0] == 0.0 and c30[10] == 0.0 and c30[20] == 0.0:
                single_bolt_poly_id = u3[0]
                break

    ba_pair_map = {}
    used_ba_ids = set()
    bolt_count = 0
    if bolt_26_idx is not None and t26[bolt_26_idx]['v1'] >= 24:
        for f, b26, ev in t26[bolt_26_idx]['rows']:
            rid, ba_id, pos_id, p1, p2, poly_id = struct.unpack_from('<6I', b26, 0)
            poly_id = poly_wrap_map.get(poly_id, poly_id)
            if poly_id == 0:
                if single_bolt_poly_id == 0:
                    pf, single_bolt_poly_id, pev = next(spare_iter)
                    i50_list = [0] * 50
                    i50_list[21] = 0x7fffffff
                    p_single = (
                        struct.pack('<3I', single_bolt_poly_id, 0, 1706318784) +
                        struct.pack('<30f', *([0.0] * 30)) +
                        struct.pack('<50i', *i50_list)
                    )
                    t19[poly_19_idx]['rows'].append((pf, p_single, pev))
                poly_id = single_bolt_poly_id
            bolt_poly_ids.add(poly_id)
            pair = (ba_id, pos_id)
            if pair not in ba_pair_map:
                if ba_id in ba26_map:
                    ba_f, ba_bytes, ba_ev = ba26_map[ba_id]
                else:
                    write_log(f"[UYARI] [{tag}] ba_id={ba_id} bulunamadi, varsayilan bos bolt_attr kullaniliyor.")
                    ba_f, ba_bytes, ba_ev = f, b'\x00' * 316, ev
                if pos_id in pos26_map:
                    _, pos_bytes, _ = pos26_map[pos_id]
                else:
                    pos_bytes = b'\x00' * 52
                if ba_id not in used_ba_ids and ba_id not in used_pa_ids:
                    new_ba_id = ba_id
                    used_ba_ids.add(ba_id)
                else:
                    ba_f, new_ba_id, ba_ev = next(spare_iter)

                f0, f1, f2, f3, f4 = struct.unpack_from('<5f', ba_bytes, 252)
                i5, i6 = struct.unpack_from('<2i', ba_bytes, 272)
                f7, f8, f9, f10 = struct.unpack_from('<4f', ba_bytes, 280)
                u296 = struct.unpack_from('<5I', ba_bytes, 296)
                slot_x = f10
                slot_y = 0.0
                for h_id in u296:
                    if h_id in bolt_hole_map:
                        _, _, hx, hy, _, _, _ = bolt_hole_map[h_id]
                        if hx != 0.0 or hy != 0.0:
                            slot_x = hx
                            slot_y = hy
                            break

                s_bolt = (
                    f"{_fmt_f(f0)}*{_fmt_f(f7)}/{_fmt_f(slot_x)}/{_fmt_f(slot_y)}/"
                    f"{_fmt_f(f1)}/{_fmt_f(f2)}/{_fmt_f(f3)}/{_fmt_f(f4)}/"
                    f"{i5}/{i6}/{_fmt_f(f8)}/{_fmt_f(f9)}"
                ).encode('ascii')
                if s_bolt in str_map:
                    str_id = str_map[s_bolt]
                else:
                    s_chunks = [s_bolt[k:k+28] for k in range(0, len(s_bolt), 28)] or [b'']
                    c_alloc = [next(spare_iter) for _ in s_chunks]
                    str_id = c_alloc[0][1]
                    for c_idx, c_bytes in enumerate(s_chunks):
                        cf, crid, cev = c_alloc[c_idx]
                        cnxt = c_alloc[c_idx + 1][1] if c_idx + 1 < len(s_chunks) else 0
                        chash = (zlib.crc32(s_bolt) & 0x7fffffff) if c_idx == 0 else 0xFFFFFFFF
                        ccnt = 1 if c_idx == 0 else 0
                        c_payload = struct.pack('<4I', crid, cnxt, chash, ccnt) + (c_bytes + b'\x00').ljust(29, b'\x00')[:29]
                        t19[str_idx]['rows'].append((cf, c_payload, cev))
                    str_map[s_bolt] = str_id

                inline_s = (s_bolt[1:] + b'\x00').ljust(61, b'\x00')[:61]
                pa19 = (
                    struct.pack('<I', new_ba_id) +
                    ba_bytes[4:8] + b'\x00\x00\x00\x00' + ba_bytes[8:16] +
                    pos_bytes[4:52] +
                    ba_bytes[16:72] +
                    b'MM\x00' + inline_s +
                    struct.pack('<I', str_id) +
                    ba_bytes[72:252] +
                    b'\x00' * 8
                )
                pa19_rows.append((ba_f, pa19, ba_ev))
                ba_pair_map[pair] = new_ba_id
            else:
                new_ba_id = ba_pair_map[pair]

            cs_row = cs_bolt_map.get(rid, b'\x00' * 40)
            p19 = struct.pack('<5I', rid, new_ba_id, p1, p2, poly_id) + cs_row[4:40]
            p19_rows.append((f, p19, ev))
            bolt_count += 1

    # Normalize bolt partpolygon rows: round float noise to 2 decimals and sort (X, Y) in X-major order
    if bolt_poly_ids:
        poly_groups = {}
        other_poly_rows = []
        for idx_r, (f, p, ev) in enumerate(t19[poly_19_idx]['rows']):
            u3 = struct.unpack_from('<3I', p, 0)
            if u3[0] in bolt_poly_ids:
                poly_groups.setdefault(u3[0], []).append((u3[1], u3[2], f, p, ev))
            else:
                other_poly_rows.append((f, p, ev))
        norm_bolt_poly_rows = []
        for pid, grp in poly_groups.items():
            grp.sort(key=lambda item: item[0])
            pts = []
            for seq_idx, hval, f, p, ev in grp:
                c30 = struct.unpack_from('<30f', p, 12)
                i50 = struct.unpack_from('<50i', p, 132)
                for k in range(10):
                    if i50[20 + k] == 0x7fffffff:
                        break
                    pts.append((
                        round(float(c30[k]), 2),
                        round(float(c30[10 + k]), 2),
                        round(float(c30[20 + k]), 2),
                        i50[k], i50[10 + k], i50[20 + k], i50[30 + k], i50[40 + k]
                    ))
            pts.sort(key=lambda pt: (pt[0], pt[1]))
            for row_idx, (seq_idx, hval, f, p, ev) in enumerate(grp):
                chunk_pts = pts[row_idx * 10 : (row_idx + 1) * 10]
                xs = [pt[0] for pt in chunk_pts] + [0.0] * (10 - len(chunk_pts))
                ys = [pt[1] for pt in chunk_pts] + [0.0] * (10 - len(chunk_pts))
                zs = [pt[2] for pt in chunk_pts] + [0.0] * (10 - len(chunk_pts))
                i50_new = [0] * 50
                for k, pt in enumerate(chunk_pts):
                    i50_new[k] = pt[3]
                    i50_new[10 + k] = pt[4]
                    i50_new[20 + k] = pt[5]
                    i50_new[30 + k] = pt[6]
                    i50_new[40 + k] = pt[7]
                if len(chunk_pts) < 10:
                    i50_new[20 + len(chunk_pts)] = 0x7fffffff
                p_new = (
                    struct.pack('<3I', pid, seq_idx, hval) +
                    struct.pack('<30f', *(xs + ys + zs)) +
                    struct.pack('<50i', *i50_new)
                )
                norm_bolt_poly_rows.append((f, p_new, ev))
        t19[poly_19_idx]['rows'] = other_poly_rows + norm_bolt_poly_rows

    t19[pa_19_idx]['rows'] = pa19_rows
    t19[p_19_idx]['rows'] = p19_rows

    # 6.5. Views [180] <- 2026 [369] and View Filter Strings [75] <- 2026 [296]
    view_count = 0
    view_name_to_id = {}
    view_guid_to_id = {}
    default_view_id = 0
    if not is_xslib:
        def _intern_str_t75(raw_bytes):
            if raw_bytes in str_map:
                return str_map[raw_bytes]
            s_chunks = [raw_bytes[k:k+28] for k in range(0, len(raw_bytes), 28)] or [b'']
            c_alloc = [next(spare_iter) for _ in s_chunks]
            s_id = c_alloc[0][1]
            for c_idx, c_bytes in enumerate(s_chunks):
                cf, crid, cev = c_alloc[c_idx]
                cnxt = c_alloc[c_idx + 1][1] if c_idx + 1 < len(s_chunks) else 0
                chash = (zlib.crc32(raw_bytes) & 0x7fffffff) if c_idx == 0 else 0xFFFFFFFF
                ccnt = 1 if c_idx == 0 else 0
                c_payload = struct.pack('<4I', crid, cnxt, chash, ccnt) + (c_bytes + b'\x00').ljust(29, b'\x00')[:29]
                t19[str_idx]['rows'].append((cf, c_payload, cev))
            str_map[raw_bytes] = s_id
            return s_id

        view_26_idx = _sidx('view')
        vflt_26_idx = _sidx('vflt')
        view_v1 = t26[view_26_idx]['v1'] if view_26_idx is not None else 0
        if migrate_views and view_26_idx is not None and len(t26[view_26_idx]['rows']) > 0 and view_v1 >= 1376:
            t296_lookup = {}
            if vflt_26_idx is not None and t26[vflt_26_idx]['v1'] == 45:
                for _, p296, _ in t26[vflt_26_idx]['rows']:
                    u4 = struct.unpack_from('<4I', p296, 0)
                    t296_lookup[u4[0]] = (u4[1], u4[2], p296[16:45].split(b'\x00')[0])

            def _get_t296_str(sid):
                if sid not in t296_lookup:
                    return b''
                out = b''
                cur = sid
                seen = set()
                while cur != 0 and cur in t296_lookup and cur not in seen:
                    seen.add(cur)
                    nxt, _, ch = t296_lookup[cur]
                    out += ch
                    cur = nxt
                return out

            # 1376B (Tekla 2022-2025) stores filter_sid at offset 1372; 1416B+ (Tekla 2026+) stores it at 1368
            flt_off = 1372 if view_v1 == 1376 else 1368
            v180_rows = []
            flt_migrated = 0
            for f, b369, ev in t26[view_26_idx]['rows']:
                if len(b369) < flt_off + 4:
                    continue
                vid = struct.unpack_from('<I', b369, 4)[0]
                vname = b369[640:724].split(b'\x00')[0].decode('latin1', errors='ignore').strip()
                if view_v1 == 1376 and not vname:
                    continue
                view_name_to_id[vname] = vid
                if vname.lower() == '3d':
                    default_view_id = vid
                elif default_view_id == 0:
                    default_view_id = vid

                wpos_raw = b369[724:852].split(b'\x00')[0].decode('ascii', errors='ignore').strip()
                wpos_toks = wpos_raw.split()
                if len(wpos_toks) > 4:
                    wpos_raw = ' '.join(wpos_toks[:4])
                wpos_128 = (wpos_raw.encode('ascii', errors='ignore') + b'\x00').ljust(128, b'\x00')[:128]

                orig_flt_sid = struct.unpack_from('<I', b369, flt_off)[0]
                new_flt_sid = 0
                if orig_flt_sid != 0:
                    flt_bytes = _get_t296_str(orig_flt_sid)
                    if flt_bytes:
                        new_flt_sid = _intern_str_t75(flt_bytes)
                        flt_migrated += 1

                f2_26 = struct.unpack_from('<I', b369, 616)[0]
                f2_19 = (f2_26 & 0x7FC007FF) | 0x00042000

                b180 = (
                    b369[0:600] +
                    b369[600:604] +
                    b369[608:612] +
                    struct.pack('<I', f2_19) +
                    b'\x00' * 18 +
                    b369[638:640] +
                    b369[640:724] +
                    wpos_128 +
                    b369[852:1109] +
                    b369[1109:1366] +
                    b'\x00\x00' +
                    struct.pack('<I', new_flt_sid)
                )
                v180_rows.append((f, b180, ev))

            if v180_rows:
                t19[180]['rows'] = v180_rows
                view_count = len(v180_rows)
                write_log(f"[{tag}] View aktarimi (t[{view_26_idx}] v1={view_v1}->180): {view_count} gorunum, {flt_migrated} ozel filtre aktarildi.")
            else:
                view_count = len(t19[180]['rows'])
        else:
            view_count = len(t19[180]['rows'])
            for _, b180, _ in t19[180]['rows']:
                vid = struct.unpack_from('<I', b180, 4)[0]
                vname = b180[632:716].split(b'\x00')[0].decode('latin1', errors='ignore').strip()
                view_name_to_id[vname] = vid
                if vname.lower() == '3d':
                    default_view_id = vid
                elif default_view_id == 0:
                    default_view_id = vid

        ho_26_idx = _sidx('hierarchic_obj')
        if ho_26_idx is not None:
            for _, b371, _ in t26[ho_26_idx]['rows']:
                raw_ho = b371[4:].split(b'\x00')[0].decode('latin1', errors='ignore').strip()
                if ';' in raw_ho:
                    ho_name, ho_guid = raw_ho.rsplit(';', 1)
                    if ho_name in view_name_to_id:
                        view_guid_to_id[ho_guid.strip().lower()] = view_name_to_id[ho_name]

    # 7. GUID string prefix (ID<UPPERCASE-UUID>) and relation filtering
    t1_idx = _tidx('guid_t1', 76 if is_xslib else 102)
    t19[t1_idx]['rows'] = [
        (f, p[:28] + _upgrade_guid_to_v19(p[28:67]) + p[67:], ev)
        for f, p, ev in t19[t1_idx]['rows']
    ]
    t2_idx = _tidx('guid_t2')
    if t2_idx is not None:
        t19[t2_idx]['rows'] = [
            (f, p[:164] + _upgrade_guid_to_v19(p[164:203]) + p[203:], ev)
            for f, p, ev in t19[t2_idx]['rows']
        ]
    rel_idx = _tidx('relation', 161 if is_xslib else 191)
    rel_rows = []
    for f, p, ev in t19[rel_idx]['rows']:
        u_rel = struct.unpack_from('<4I', p, 0)
        # u_rel: (rid, rel_type, src_obj_id, dst_id)
        if u_rel[1] == 40003 or (u_rel[1] >= 100 and u_rel[1] != 40001):
            continue
        if u_rel[2] not in valid_obj_ids:
            continue
        if u_rel[1] != 40001 and u_rel[3] not in valid_obj_ids:
            continue
        rel_rows.append((f, p[:16] + _upgrade_guid_to_v19(p[16:55]) + p[55:], ev))
    t19[rel_idx]['rows'] = rel_rows

    t4_idx = _tidx('guid_t4', 162 if is_xslib else 192)
    t4_rows = []
    for f, p, ev in t19[t4_idx]['rows']:
        u_t4 = struct.unpack_from('<4I', p, 0)
        # u_t4: (rid, rel_type, src_obj_id, dst_obj_id)
        if u_t4[2] not in valid_obj_ids or u_t4[3] not in valid_obj_ids:
            continue
        t4_rows.append((f, p[:16] + _upgrade_guid_to_v19(p[16:55]) + p[55:], ev))
    t19[t4_idx]['rows'] = t4_rows

    valid_rids_for_max = {r for r in (valid_obj_ids | used_rids) if 0 < r < 0x10000000}
    max_id = max(valid_rids_for_max) if valid_rids_for_max else 0
    # Update u[5] in h19 domain header if max_id exceeds current u[5]
    dom_idx_19 = h19.find(b'\xbc\xc0\xce\xdb')
    if dom_idx_19 != -1 and len(h19) >= dom_idx_19 + 24:
        u5_off = dom_idx_19 + 20
        cur_u5 = struct.unpack_from('<I', h19, u5_off)[0]
        if max_id > 0 and cur_u5 < max_id + 10000:
            h19_ba = bytearray(h19)
            struct.pack_into('<I', h19_ba, u5_off, max_id + 10000)
            h19 = bytes(h19_ba)

    exploded_details = [
        (k[0], k[1], cnt)
        for k, cnt in sorted(exploded_macro_summary.items(), key=lambda x: -x[1])
    ]
    write_log(
        f"[{tag}] Tamamlandi -> Parca={part_count}, Civata={bolt_count}, "
        f"Montaj={asm_count}, Makro(korunan)={macros_kept}, Makro(patlatilan)={macros_exploded}, Grid={grid_count}, "
        f"Obje={len(obj_rows)}, Iliski(191)={len(rel_rows)}, Kesim/CivataIliski(192)={len(t4_rows)}"
    )
    out_bytes = serialize_db_tables(h19, t19, schema_list=schema, force_std_arr=True)
    write_gzip(out_path, out_bytes)
    return {
        'parts': part_count,
        'bolts': bolt_count,
        'assemblies': asm_count,
        'macros': macro_count,
        'macros_kept': macros_kept,
        'macros_exploded': macros_exploded,
        'exploded_details': exploded_details,
        'exploded_children_preserved': exploded_children_preserved,
        'grids': grid_count,
        'views': view_count,
        'view_guid_to_id': view_guid_to_id,
        'default_view_id': default_view_id,
        'objects': len(obj_rows),
        'max_id': max_id,
        'domain_guid': d1_guid,
        'db_version': db_version,
    }


def convert_db2(in_path, out_path, is_xslib=False):
    if is_xslib:
        write_gzip(out_path, b'Xsteel\x80 7.82')
        return
    d26 = read_gzip_or_raw(in_path)
    # Detect .db2 header length dynamically (12B legacy "Xsteel\x80 7.82", 49B+ modern "Xsteel\x80 9.xx <GUID>")
    marker_pos = d26.find(b'\xa8\x96\x98\x00', 8, 96)
    if marker_pos != -1:
        hdr_len = marker_pos
    else:
        hdr_len = 49 if (len(d26) > 49 and d26[12:13] == b' ' and d26[21:22] == b'-') else 12
    if len(d26) < hdr_len + 156:
        write_log(f"[convert_db2] Kisa veya bos .db2 dosyasi ({len(d26)}B), v19 basligi yaziliyor.")
        write_gzip(out_path, b'Xsteel\x80 7.82')
        return
    p26 = d26[hdr_len:]
    v22, n_rows, row_sz = struct.unpack_from('<3I', p26, 144)
    row_stride = row_sz + 1
    if row_sz < 76 or n_rows == 0 or n_rows > 10000000 or len(p26) < 156 + n_rows * row_stride:
        write_log(f"[convert_db2] UYARI: {os.path.basename(in_path)} bos/gecersiz (n_rows={n_rows}, row_sz={row_sz}); bos v19 .db2 yaziliyor.")
        write_gzip(out_path, b'Xsteel\x80 7.82')
        return
    write_log(f"[convert_db2] {os.path.basename(in_path)}: n_rows={n_rows}, row_sz={row_sz} (stride={row_stride}) -> 76 (stride=77)")
    rows_bytes = b''.join(p26[156 + i * row_stride : 156 + i * row_stride + 77] for i in range(n_rows))
    out_bytes = b'Xsteel\x80 7.82' + p26[:128] + struct.pack('<3I', v22, n_rows, 76) + rows_bytes + b'Oa\xbc\x00'
    write_gzip(out_path, out_bytes)


def convert_environment_db(in_path, out_path):
    d26 = read_gzip_or_raw(in_path)
    h26, t26 = parse_db_tables(d26)
    if len(t26) < 9 or h26.find(b'\xbc\xc0\xce\xdb') == -1:
        write_log(f"[UYARI] {os.path.basename(in_path)} beklenen yapida degil, atlandi (Tekla yeniden olusturur).")
        return False
    for t in t26:
        t['rows'] = [(4, p, ev) for f, p, ev in t['rows'] if f in (1, 4)]
    dom_idx = h26.find(b'\xbc\xc0\xce\xdb')
    h19 = b'\x01\x00\x00\x00' + b'\x00' * 12 + b'\x01\x00\x00\x00' + _normalize_domain_header(h26[dom_idx:])
    t19 = [dict(t26[i]) for i in range(9)]
    if len(t26) > 9:
        t19[2]['rows'] = [(4, b[0:56] + b[88:104], ev) for f, b, ev in t26[9]['rows']]
    if len(t26) > 10:
        t19[3]['rows'] = [(4, b[0:56] + b[88:116], ev) for f, b, ev in t26[10]['rows']]
    if len(t26) > 11:
        t19[4]['rows'] = [(4, b[0:56] + b[84:172], ev) for f, b, ev in t26[11]['rows']]
    if len(t26) > 12:
        t19[6]['rows'] = [(4, b[:47], ev) for f, b, ev in t26[12]['rows']]
    out_bytes = serialize_db_tables(h19, t19, schema_list=None, force_std_arr=False)
    write_gzip(out_path, out_bytes)


def convert_options_db(in_path, out_path, fix_decimals=True, fix_bl_to_pl=True):
    d26 = read_gzip_or_raw(in_path)
    h26, t26 = parse_db_tables(d26)
    if len(t26) < 9 or h26.find(b'\xbc\xc0\xce\xdb') == -1:
        write_log(f"[UYARI] {os.path.basename(in_path)} beklenen yapida degil, atlandi (Tekla yeniden olusturur).")
        return False
    for t in t26:
        t['rows'] = [(4, p, ev) for f, p, ev in t['rows'] if f in (1, 4)]

    # Fix corrupted XS_UNITDECIMALS_* fallback values (6 -> standard metric defaults) in t[1] (98B rows)
    keep_six = {
        'XS_UNITDECIMALS_INPUT_VOLUME',
        'XS_UNITDECIMALS_INPUT_AREAPERLENGTH',
        'XS_UNITDECIMALS_INPUT_THERMALDILATCOEF',
    }
    dec_overrides = {
        'XS_UNITDECIMALS_OUTPUT_ANGLE': 1,
        'XS_UNITDECIMALS_INPUT_ANGLE': 4,
        'XS_UNITDECIMALS_INPUT_WARPINGCONSTANT': 1,
        'XS_UNITDECIMALS_INPUT_TORSIONCONSTANT': 1,
    }
    dec_fixed = 0
    if fix_decimals and len(t26) > 1 and t26[1]['v1'] == 98:
        new_t1 = []
        for f, p, ev in t26[1]['rows']:
            nm = p[4:68].split(b'\x00')[0].decode('latin1', errors='ignore')
            if nm.startswith('XS_UNITDECIMALS_') and nm not in keep_six:
                cur_v = struct.unpack_from('<i', p, 72)[0]
                if cur_v == 6:
                    target_v = dec_overrides.get(nm, 2)
                    p = p[:72] + struct.pack('<i', target_v) + p[76:]
                    dec_fixed += 1
            new_t1.append((f, p, ev))
        t26[1]['rows'] = new_t1

    # Fix XS_PLATE_NAME == 'BL' -> 'PL' in t[3] (2130B rows)
    plate_fixed = 0
    if fix_bl_to_pl and len(t26) > 3 and t26[3]['v1'] == 2130:
        new_t3 = []
        for f, p, ev in t26[3]['rows']:
            nm = p[4:68].split(b'\x00')[0].decode('latin1', errors='ignore')
            if nm == 'XS_PLATE_NAME':
                cur_s = p[72:1096].split(b'\x00')[0].decode('latin1', errors='ignore').strip()
                if cur_s == 'BL':
                    p = p[:72] + b'PL'.ljust(1024, b'\x00') + p[1096:]
                    plate_fixed += 1
            new_t3.append((f, p, ev))
        t26[3]['rows'] = new_t3

    if dec_fixed or plate_fixed:
        write_log(f"[{os.path.basename(in_path)}] Ayar duzeltme: {dec_fixed} ondalik ayari (6->2/1/4), {plate_fixed} XS_PLATE_NAME (BL->PL).")

    dom_idx = h26.find(b'\xbc\xc0\xce\xdb')
    h19 = b'\x01\x00\x00\x00' + b'\x00' * 12 + b'\x01\x00\x00\x00' + _normalize_domain_header(h26[dom_idx:])
    out_bytes = serialize_db_tables(h19, t26[:9], schema_list=None, force_std_arr=False)
    write_gzip(out_path, out_bytes)


def write_v19_model_xml(out_dir, model_name):
    xml_content = f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>\r
<!DOCTYPE TeklaStructuresModels>\r
<TeklaStructuresModels>\r
<Model>\r
<Name>\r
{model_name}\r
</Name>\r
<Designer>\r
 \r
</Designer>\r
<Description>\r
 \r
</Description>\r
<Version>\r
19.0\r
</Version>\r
<Language>\r
enu\r
</Language>\r
<Template>\r
\r
</Template>\r
<Environment>\r
default\r
</Environment>\r
<IsTemplate>\r
FALSE\r
</IsTemplate>\r
<XS_PROJECT>\r
\r
</XS_PROJECT>\r
<XS_FIRM>\r
\r
</XS_FIRM>\r
<XS_SYSTEM>\r
C:\\ProgramData\\Tekla Structures\\19.0\\\\environments\\default\\system\\;C:\\ProgramData\\Tekla Structures\\19.0\\\\environments\\default\\system\\steel\\;C:\\ProgramData\\Tekla Structures\\19.0\\\\environments\\default\\system\\precast\\;C:\\ProgramData\\Tekla Structures\\19.0\\\\en\r
</XS_SYSTEM>\r
</Model>\r
</TeklaStructuresModels>\r
"""
    with open(os.path.join(out_dir, "TeklaStructuresModel.xml"), "wb") as f:
        f.write(xml_content.encode("utf-8"))


def count_drawings(src_dir):
    """Number of drawing files; Tekla 19.0 cannot read them, so they are not transferred."""
    try:
        return sum(1 for n in os.listdir(os.path.join(src_dir, 'drawings')) if n.lower().endswith('.dg'))
    except OSError:
        return 0


def _new_sibling_dir(dst_dir):
    # os.mkdir keeps the parent's permissions; tempfile.mkdtemp would restrict the folder to one user
    path = os.path.join(os.path.dirname(dst_dir), f".td_{uuid.uuid4().hex[:8]}")
    os.makedirs(path)
    return path


def _is_stale_target_file(name):
    low = name.lower()
    return low.endswith(('.db1', '.db2')) or low in ('db.idrm', 'xslib.idrm', 'assert.log', '.locked')


def _publish_staged_model(stage_dir, dst_dir):
    """Move the finished model into dst_dir; put the previous content back if any step fails."""
    os.makedirs(dst_dir, exist_ok=True)
    old_items = os.listdir(dst_dir)
    new_items = os.listdir(stage_dir)
    if any(n.lower() == 'drawings' for n in old_items):
        # The staged drawings folder is only an empty placeholder
        new_items = [n for n in new_items if n.lower() != 'drawings']
    new_names = {n.lower() for n in new_items}
    replaced = [n for n in old_items if n.lower() in new_names or _is_stale_target_file(n)]

    backup_dir = _new_sibling_dir(dst_dir)
    backed_up, published = [], []
    try:
        for name in replaced:
            os.rename(os.path.join(dst_dir, name), os.path.join(backup_dir, name))
            backed_up.append(name)
        for name in new_items:
            os.rename(os.path.join(stage_dir, name), os.path.join(dst_dir, name))
            published.append(name)
    except OSError:
        try:
            for name in published:
                os.rename(os.path.join(dst_dir, name), os.path.join(stage_dir, name))
            for name in backed_up:
                os.rename(os.path.join(backup_dir, name), os.path.join(dst_dir, name))
            os.rmdir(backup_dir)
        except OSError as undo_exc:
            write_log(f"[UYARI] Eski model geri konamadi ({undo_exc}); dosyalar burada: {backup_dir}")
        raise
    shutil.rmtree(backup_dir, ignore_errors=True)


def downgrade_model_folder(src_dir, dst_dir, progress_cb=None, options=None, log_cb=None):
    global _LOG_SINK
    _LOG_SINK = log_cb
    try:
        return _downgrade_model_folder_impl(src_dir, dst_dir, progress_cb, options)
    finally:
        _LOG_SINK = None


def _downgrade_model_folder_impl(src_dir, dst_dir, progress_cb=None, options=None):
    opt = {
        'explode_unsupported_macros': True,
        'explode_all_macros': False,
        'migrate_views': True,
        'fix_decimals': True,
        'fix_bl_to_pl': True,
    }
    if options:
        opt.update(options)

    def report(pct, msg):
        write_log(f"[%{pct:3d}] {msg}")
        if progress_cb:
            progress_cb(pct, msg)

    src_dir = os.path.abspath(src_dir)
    dst_dir = os.path.abspath(dst_dir)
    write_log("=" * 76)
    write_log(f"DONUSUM BASLADI: {src_dir} -> {dst_dir} | options={opt}")
    if src_dir.lower() == dst_dir.lower():
        raise ValueError("Kaynak ve hedef klasor ayni olamaz!")
    try:
        if os.path.commonpath([src_dir, dst_dir]).lower() == src_dir.lower():
            raise ValueError("Hedef klasor kaynak klasorun icinde olamaz!")
    except ValueError as cp_exc:
        if 'icinde' in str(cp_exc):
            raise

    src_db1_name = _find_primary_db1(src_dir)
    if not src_db1_name:
        raise FileNotFoundError(f"Secilen klasorde Tekla model veritabani (.db1) bulunamadi: {src_dir}")

    dst_model_name = os.path.basename(dst_dir.rstrip("\\/"))

    # Convert next to the target; an existing model there is only replaced after a full success
    stage_dir = _new_sibling_dir(dst_dir)
    try:
        stats = _convert_model_files(src_dir, stage_dir, src_db1_name, dst_model_name, opt, report)
        _publish_staged_model(stage_dir, dst_dir)
    finally:
        shutil.rmtree(stage_dir, ignore_errors=True)
    stats['dst_dir'] = dst_dir
    report(100, "Donusturme basariyla tamamlandi (Tekla Structures v19.0 / DB v7.82)!")
    return stats


def _convert_model_files(src_dir, dst_dir, src_db1_name, dst_model_name, opt, report):
    """Write the complete v19 model into the empty folder dst_dir and return its statistics."""
    src_model_name = src_db1_name[:-4]
    src_xslib1 = os.path.join(src_dir, "xslib.db1")
    xslib_custom_names = extract_xslib_custom_component_names(src_xslib1)
    if xslib_custom_names:
        write_log(f"[xslib.db1] {len(xslib_custom_names)} adet ozel bilesen tanimi algilandi.")

    report(10, f"Ana model veritabani donusturuluyor ({src_db1_name} -> {dst_model_name}.db1)...")
    stats_main = convert_db1_or_xslib(
        os.path.join(src_dir, src_db1_name),
        os.path.join(dst_dir, f"{dst_model_name}.db1"),
        is_xslib=False,
        options=opt,
        xslib_custom_names=xslib_custom_names,
    )

    report(40, "Numaralandirma ve revizyon veritabani (.db2) donusturuluyor...")
    src_db2 = os.path.join(src_dir, f"{src_model_name}.db2")
    if os.path.exists(src_db2):
        convert_db2(src_db2, os.path.join(dst_dir, f"{dst_model_name}.db2"), is_xslib=False)

    report(55, "Makro ve bilesen kutuphanesi (xslib.db1 & xslib.db2) donusturuluyor...")
    stats_xs = {'macros': 0, 'parts': 0, 'max_id': 0}
    if os.path.exists(src_xslib1):
        stats_xs = convert_db1_or_xslib(
            src_xslib1,
            os.path.join(dst_dir, "xslib.db1"),
            is_xslib=True,
            options=opt,
        )
    convert_db2(None, os.path.join(dst_dir, "xslib.db2"), is_xslib=True)

    report(75, "Ortam ve model ayarlari (environment.db, options_*.db) donusturuluyor...")
    if os.path.exists(os.path.join(src_dir, "environment.db")):
        convert_environment_db(os.path.join(src_dir, "environment.db"), os.path.join(dst_dir, "environment.db"))
    if os.path.exists(os.path.join(src_dir, "options_model.db")):
        convert_options_db(
            os.path.join(src_dir, "options_model.db"),
            os.path.join(dst_dir, "options_model.db"),
            fix_decimals=opt['fix_decimals'],
            fix_bl_to_pl=opt['fix_bl_to_pl'],
        )
    if os.path.exists(os.path.join(src_dir, "options_drawings.db")):
        convert_options_db(
            os.path.join(src_dir, "options_drawings.db"),
            os.path.join(dst_dir, "options_drawings.db"),
            fix_decimals=opt['fix_decimals'],
            fix_bl_to_pl=opt['fix_bl_to_pl'],
        )

    report(85, "TeklaStructuresModel.xml ve yardimci model dosyalari kopyalaniyor...")
    write_v19_model_xml(dst_dir, dst_model_name)

    skip_names = {
        src_db1_name.lower(), f"{src_model_name}.db2".lower(),
        "xslib.db1", "xslib.db2", "environment.db", "options_model.db", "options_drawings.db",
        "teklastructuresmodel.xml", "guid.mapper", "history.db", "componentcatalog.xml",
        "datastorage", "viewthumbnails", "logs", "shapegeometries", "shapes", "drawings",
        ".locked", "assert.log"
    }

    for item in os.listdir(src_dir):
        low = item.lower()
        if low in skip_names or low.endswith('.bak') or low.endswith('_componentcataloguimodelsettings.xml') or low.endswith('_componentcatalogusersettings.xml'):
            continue
        s_item = os.path.join(src_dir, item)
        d_item = os.path.join(dst_dir, item)
        try:
            if os.path.isdir(s_item):
                if os.path.exists(d_item):
                    shutil.rmtree(d_item)
                shutil.copytree(s_item, d_item)
            else:
                shutil.copy2(s_item, d_item)
        except Exception as copy_exc:
            write_log(f"[UYARI] Yardimci dosya kopyalanamadi ({item}): {copy_exc}")

    # Translate 2026 UUID VIEW references in xs_user.* to numeric v19 view IDs
    v_guid_map = stats_main.get('view_guid_to_id', {})
    def_vid = stats_main.get('default_view_id', 0)
    if def_vid or v_guid_map:
        for item in os.listdir(dst_dir):
            if item.lower().startswith('xs_user.'):
                upath = os.path.join(dst_dir, item)
                if os.path.isfile(upath):
                    try:
                        with open(upath, 'r', encoding='latin1', errors='ignore') as uf:
                            lines = uf.readlines()
                        changed = False
                        new_lines = []
                        for ln in lines:
                            if ln.startswith('VIEW '):
                                tok = ln[5:].strip()
                                if '-' in tok:
                                    mapped_vid = v_guid_map.get(tok.lower(), def_vid)
                                    if mapped_vid:
                                        ln = f"VIEW {mapped_vid}\n"
                                        changed = True
                            new_lines.append(ln)
                        if changed:
                            with open(upath, 'w', encoding='latin1') as uf:
                                uf.writelines(new_lines)
                    except Exception as u_exc:
                        write_log(f"[UYARI] {item} VIEW ID guncellenemedi: {u_exc}")

    update_idrm_maxid(os.path.join(dst_dir, "db.idrm"), stats_main.get('max_id', 0), stats_main.get('domain_guid'))
    update_idrm_maxid(os.path.join(dst_dir, "xslib.idrm"), stats_xs.get('max_id', 0), stats_xs.get('domain_guid'))

    # Create empty drawings folder as expected by Tekla v19.0
    os.makedirs(os.path.join(dst_dir, "drawings"), exist_ok=True)
    # Create empty options.ini if needed
    with open(os.path.join(dst_dir, "options.ini"), "wb") as f:
        f.write(b"")

    drawings_skipped = count_drawings(src_dir)
    if drawings_skipped:
        write_log(f"[UYARI] {drawings_skipped} cizim v19'a aktarilmadi.")

    return {
        'dst_dir': dst_dir,
        'model_name': dst_model_name,
        'db_version': stats_main.get('db_version', ''),
        'parts': stats_main['parts'],
        'bolts': stats_main['bolts'],
        'assemblies': stats_main['assemblies'],
        'macros': stats_main['macros'],
        'macros_kept': stats_main.get('macros_kept', stats_main['macros']),
        'macros_exploded': stats_main.get('macros_exploded', 0),
        'exploded_details': stats_main.get('exploded_details', []),
        'exploded_children_preserved': stats_main.get('exploded_children_preserved', 0),
        'custom_components': stats_xs['macros'],
        'grids': stats_main['grids'],
        'views': stats_main.get('views', 0),
        'objects': stats_main['objects'],
        'drawings_skipped': drawings_skipped,
    }
