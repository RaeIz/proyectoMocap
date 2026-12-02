# Ejecutar en Blender: pestaña Scripting > Open/New > pegar > Run Script
import bpy, os

CARPETA = r"RUTA/A/proyectoMocap/outputs/bvh"     # <- cambia por la carpeta donde descargaste los BVH
ARCHIVO = "walk_01.bvh"                              # <- el BVH que quieres importar

bpy.ops.import_anim.bvh(
    filepath=os.path.join(CARPETA, ARCHIVO),
    axis_forward='-Z', axis_up='Y',
    global_scale=1.0,
    update_scene_fps=True, update_scene_duration=True,
    rotate_mode='NATIVE')

arm = bpy.context.active_object
rango = arm.animation_data.action.frame_range            # Blender no acorta la escena por sí solo (queda en 250)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = int(rango[0]), int(rango[1])
print('Importado:', arm.name, '| huesos:', len(arm.data.bones),
      '| fotogramas:', int(bpy.context.scene.frame_end), '| fps:', bpy.context.scene.render.fps)
