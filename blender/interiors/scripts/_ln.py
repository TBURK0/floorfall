import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import ilib as L
L.reset()
for a in ["covered_car","hand_truck","tire_pump","tool_cart","metal_tool_chest","drill_press_01","ladder_sectioned_01","metal_office_desk","rusted_wheel_rim_01","rusted_wheel_rim_02","small_oil_can_01","oil_tin","Barrel_01","old_tyre","portable_welding_cart","bench_vice_01","metal_toolbox","mounted_fluorescent_lights","hanging_industrial_lamp","steel_frame_shelves_01","worn_metal_rack"]:
    L.list_nodes(a)
