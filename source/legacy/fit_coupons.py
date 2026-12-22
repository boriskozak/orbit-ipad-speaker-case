"""P07 joint coupons cropped from the released meshes, not substitute joints."""
from design import *
import shutil

# Exact left handle seam, including both screw lands and the actual curved sleeve.
p=hpoint(np.arccos(-75/220))
mask=box((48,50,48),p)
rot=trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])
for name,src in [('handle_joint_lower_coupon','handle_left'),('handle_joint_upper_coupon','handle_crown'),('handle_joint_sleeve_coupon','handle_sleeve_left')]:
 export(name,load(P/'Assembly-STL'/f'{src}.stl')^mask,'mint',rot)

# Local patch around the left grille's equatorial snap. Preserve real receiver curvature.
mask=face(box((18,22,24),(45.6,52,60)), -1)
rot=trimesh.transformations.rotation_matrix(np.deg2rad(115),[1,0,0])
for name,src in [('grille_snap_coupon','left_grille'),('grille_receiver_coupon','bean_left')]:
 a=load(P/'Assembly-STL'/f'{src}.stl')^mask
 export(name,a,'plum',rot)
save('joint-coupons')
for n in manifest:shutil.copy2(P/'Parts'/f'{n}.stl',P/'Fit-first'/f'{n}.stl')
shutil.copy2(P/'Parts/cream_knob_cap.stl',P/'Fit-first/P07-proud-knob-cap-test.stl')
