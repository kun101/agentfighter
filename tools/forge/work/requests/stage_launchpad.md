# From stage_launchpad
- stagekit.py `letters()`: removing its helper object leaves a None in the view layer, so a second `letters()` call crashes in core.active. Fix: `bpy.context.view_layer.update()` after the remove. My set works round it.
- stagekit.py `crowd`: boots of 'suit' people reach 2 to 3 cm below their cell and show as dark crescents over the head in the row below. My cast is lifted with `pose=dict(drop=-.03)`; the sitting one must be the LAST row.
- core.tube pinches at 90 degree corners: draw pipes as straight lengths plus a ball at each elbow (see pipe() in launchpad()).
