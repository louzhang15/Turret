"""Generate two offline reference views from the saved CAD meshes. Requires trimesh 5.2.2."""
from pathlib import Path
import argparse
import numpy as np
import trimesh
from trimesh.viewer import scene_to_html

ROOT = Path(__file__).resolve().parent
UI = """
<style>
body{margin:0;font:14px system-ui;color:#12334b}
header,footer{position:fixed;left:18px;padding:12px 16px;background:#ffffffeb;border-radius:12px}
header{top:16px}footer{bottom:16px}strong{display:block;font-size:18px}
button,select{background:white;color:#13334c;border:1px solid #9ab4c4;border-radius:6px;padding:6px}
</style>
<header><strong>V13 / TITLE</strong>Drag to rotate · Scroll to zoom · Right-drag to pan</header>
<footer><select id="parts"><option value="">All components</option></select>
<label><input id="hw" type="checkbox" checked> Hardware</label>
<label><input id="spread" type="checkbox"> Explode</label>
<button onclick="location.reload()">Reset</button></footer>
"""
SETUP = """
scene.add(new THREE.AmbientLight(0xffffff,0.51));
gltf.scene.updateMatrixWorld(true);
const parts=document.getElementById("parts"),hw=document.getElementById("hw"),
spread=document.getElementById("spread"),pieces=[];
gltf.scene.traverse(o=>{
 if(!o.isMesh)return;
 const name=o.name;
 o.material.metalness=0.7;
 o.material.roughness=0.67;
 const center=new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3());
 pieces.push({o,name,home:o.position.clone(),center});
 parts.add(new Option(name,name));
});
function updateView(){
 pieces.forEach(({o,name,home,center})=>{
   o.visible=parts.value?name===parts.value:hw.checked||!name.startsWith("hw_");
   o.position.copy(home);
   if(parts.value===name)o.position.sub(center);
   if(spread.checked&&!parts.value)o.position.addScaledVector(center,.63);
 });
 render();
}
[parts,hw,spread].forEach(e=>e.onchange=updateView);
document.body.dataset.meshes=pieces.length;
"""

def build(name, label, output):
    scene = trimesh.Scene()
    with np.load(ROOT / (name + ".npz")) as data:
        for key, faces in data.items():
            if key == "Table_reference":
                continue
            mesh = trimesh.Trimesh(**trimesh.triangles.to_kwargs(faces))
            color = [170, 187, 197] if key.startswith("hw_") else [52, 100, 146]
            if key in {"Panel", "Reload_key", "led_bezel", "pinion", "camera_carrier", "hw_trigger"}:
                color = [247, 143, 52]
            mesh.visual.face_colors = color + [255]
            scene.add_geometry(mesh, node_name=key, geom_name=key)
    scene.apply_translation(-scene.bounds.mean(axis=0))
    yaw = 2.48 if name == 'assembly' else -0.42
    scene.apply_transform(trimesh.transformations.euler_matrix(yaw, -1.16, 0, axes='szxy'))
    scene.set_camera()
    pose = scene.camera_transform.copy()
    pose[:3, 3] *= 1.32
    scene.camera_transform = pose
    html = scene_to_html(scene)
    hook = "centerControls(scene,camera,controls);"
    if hook not in html or "</body>" not in html:
        raise RuntimeError("Check trimesh viewer template version")
    html = html.replace("trimesh: threejs viewer", "V13 " + label)
    html = html.replace("scene.background=new THREE.Color(0xffffff)", "scene.background=new THREE.Color(0xeaf0f3)")
    html = html.replace(hook, hook + SETUP).replace("init();</script>", "</script>" + UI.replace("TITLE",label) + "<script>init();</script>")
    if UI.splitlines()[2] not in html:
        raise RuntimeError("Missing viewer controls")
    dest = output / ("V13-" + name + ".html")
    dest.write_text(html, encoding="utf-8")
    print(dest, len(scene.geometry), "components")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    output = p.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    build("assembly", "Camera assembly", output)
    build("handset", "Handset", output)
