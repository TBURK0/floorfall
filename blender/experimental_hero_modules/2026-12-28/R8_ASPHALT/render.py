import bpy,os
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
SRC=ROOT/'hero_vertical_b/R7_market_actual/Floorfall_R7_L_Market_Actual.blend';CAND=H/'Floorfall_R8_Asphalt04_Road_Actual.blend'
def render(key,filename):
 s=bpy.context.scene;s.camera=bpy.data.objects[key];s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
 s.render.filepath=str(H/filename);bpy.ops.render.render(write_still=True)
# Candidate first, compare existing exact R7 branch PNG. Main view exact baseline and candidate in same process.
render('R6 R5 matched clear branch','R8_matched_branch.png')
render('Alley eye northbound','R8_matched_main.png')
bpy.ops.wm.open_mainfile(filepath=str(SRC))
render('Alley eye northbound','R7_exact_main_baseline.png')
