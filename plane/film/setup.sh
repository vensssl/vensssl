#!/bin/bash
# Fresh machine: makes ~/bl with Blender as a Python module.  Then: export PY=$HOME/bl/bin/python
python3 -m venv $HOME/bl && $HOME/bl/bin/pip install -q bpy==5.3.1 opencv-python-headless pillow scipy OpenEXR && $HOME/bl/bin/python -c "import bpy; print('Blender', bpy.app.version_string)"
