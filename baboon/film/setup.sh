#!/bin/bash
# fresh machine: Blender as a Python module in ~/bl
[ -x $HOME/bl/bin/python ] && $HOME/bl/bin/python -c "import bpy, cv2, OpenEXR" 2>/dev/null && exit 0
python3 -m venv $HOME/bl && $HOME/bl/bin/pip install -q bpy==5.3.1 opencv-python-headless pillow scipy OpenEXR && $HOME/bl/bin/python -c "import bpy; print('Blender', bpy.app.version_string)"
