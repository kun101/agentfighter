"""Close look at the spectators: closeup.py <theme> <n> <out.png> : n people, top row resting, bottom row cheering."""
import sys; sys.path.insert(0, '/home/user/agentfighter/tools/forge')
from stagekit import *
import stagekit as k
from PIL import Image
th, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; start(); KIT['expo'] = -1; sc = bpy.context.scene; c = Cast(th, n, 2); w, h = 1.15, 2.3
for i, p in enumerate(c):
    for j, (f, ch) in enumerate(((i % 5, 0), (i % 6, 1))):
        for o in person(p, f, ch): o.matrix_world = Matrix.Translation(((i + .5) * w, 0, -j * h)) @ o.matrix_world
cam = link(bpy.data.objects.new('c', bpy.data.cameras.new('c'))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = n * w; cam.location = (n * w / 2, -60, 0); cam.rotation_euler = (math.pi / 2, 0, 0); sc.camera = cam; wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .6, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .7; sc.world = wd
v = key_dir('city'); lamp(tuple(V((v.x * 1.6, v.y * .55, v.z)) * 50), 2.6, '#fff4e8', .25, 'SUN', (0, 0, 0)); [lamp((s * 40, 34, 30), 5, q, .1, 'SUN', (0, 0, 0)) for s, q in ((-1, '#35c8ff'), (1, '#ff4fc4'))]
W = 1800; H = int(W * 2 * h / (n * w)); cam.location.z = h * .5 - h * .5 + .0; cam.data.shift_y = 0; cam.location.z = 0 + .02
a, _ = k._shot(out, W, H, 16, True, 0.); bg = np.array([.09, .09, .12]); a = a[..., :3] * a[..., 3:] + bg * (1 - a[..., 3:]); Image.fromarray((SRGB(np.clip(soft_clip(a * .55), 0, 1)) * 255).astype('uint8')).save(out)
