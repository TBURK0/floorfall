from pathlib import Path
from zipfile import ZipFile
import sys
p=Path(sys.argv[1]); out=p/'source';out.mkdir()
rows=(
'FBXs/Door_DoorFrame_Broken_Single_1.fbx','FBXs/Door_DoorFrame_Broken_single_2.fbx','FBXs/Door_DoorFrame_Broken_Double.fbx','FBXs/Door_DoorFrame_Single_1.fbx',
'Textures/BreakableEntrances/BASE_COLOR_3_BreakableEntrances.png','Textures/BreakableEntrances/BASE_COLOR_4_BreakableEntrances.png','Textures/BreakableEntrances/NORMAL_BreakableEntrances.png','Textures/BreakableEntrances/ROUGHNESS_BreakableEntrances.png','Textures/BreakableEntrances/METALLIC_BreakableEntrances.png','Textures/DoorsWindows/EDgeMask2k.png',
'README.txt')
with ZipFile(p/'input_oga_donor.zip') as z:
 for n in rows:
  with (out/n.rsplit('/',1)[-1]).open('xb') as f:f.write(z.read(n))