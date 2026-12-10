import sys

from tbd_demo import greet

print(greet(sys.argv[1] if len(sys.argv) > 1 else None))
