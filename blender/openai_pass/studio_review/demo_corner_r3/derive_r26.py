from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR25.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('grade("South service return has gently rolling asphalt beyond the curb",37,31.2,-342,-143,7.85,-.117,C(82,88,77),M.Asphalt)','''-- C-visible reverse roadway ends by bending around the old pumping house, not at a plane/sky seam.
local st=Instance.new("Model",geo);st.Name="Reverse street proper grounded bend"
local function rz(n,x,y,z,w,h,d,c,mat)
 return box(st,n,x,y,z,w,h,d,c,mat,true)
end
local function roadBar(n,a,b,wide,h,top,c,mat)
 local midp=(a+b)*.5
 local p=rz(n,-midp.X,top-h*.5,midp.Z,wide,h,(a-b).Magnitude+.48,c,mat)
 p.CFrame=CFrame.lookAt(p.Position,Vector3.new(b.X,p.Position.Y,b.Z))
 return p
end
local tarmac=C(78,79,68)
local function rp(x,z)return V(x,0,z) end
-- Fills the entire visible shoulder to grade underneath the joined carriageways.
rz("Engineered fill behind both south carriageways",53,-.56,-153.6,62,1.09,74,C(79,79,68),M.Concrete)
roadBar("South feeder joins bend without a step",rp(37,-126),rp(37,-139),30.9,.84,-.114,tarmac,M.Asphalt)
roadBar("Reverse roadway curves around utility lot",rp(37,-139),rp(60,-156),23.7,.86,-.110,tarmac,M.Asphalt)
roadBar("Bend continues behind utility lot",rp(60,-156),rp(68,-172),23.7,.85,-.110,tarmac,M.Asphalt)
roadBar("Sidewalk follows inside bend grounded on fill",rp(26.1,-140),rp(52.4,-161.3),2.92,.75,-.01,C(102,99,83),M.Concrete)
roadBar("Old curb crease turns with inner footway",rp(27.49,-139.88),rp(53.27,-160.3),.21,.20,.045,C(111,107,88),M.Limestone)
grade("South road continuing well after the physical bend",68,29.3,-342,-171,7.85,-.117,C(82,88,77),M.Asphalt)
-- A fixture-free grounded return, stepped behind the existing left foreground. Open bend remains at x>48.
rz("Low abandoned pump-house brick plinth founded into street",32.8,3.9,-161.8,22.0,7.88,13.5,C(97,88,73),M.Concrete)
rz("Old utility workshop occupies outside left rear of bend",30.36,10.33,-165.02,16.1,5.04,11.5,C(104,91,73),M.Brick)
rz("Raised rear mechanical room steps down to bend",28.08,15.17,-167.07,11.01,4.68,8.6,C(95,93,77),M.Concrete)
rz("Pump house weathers under grounded cap",32.79,7.86,-161.9,22.27,.16,13.78,C(114,103,83),M.Limestone)
rz("Roof cap stepped top",28.08,17.6,-167.07,11.23,.18,8.87,C(101,99,82),M.Slate)
for j=1,5 do
 local xx=24.37+j*2.78
 rz("Dark joint in old pump-house plinth",xx,4.27,-155.03,.92,2.1,.105,C(65,66,55),M.Metal)
 rz("Pale shallow projecting old lintel",xx,5.46,-154.91,1.14,.12,.32,C(115,110,89),M.Sandstone)
end
rz("Stepped second grounded yard wall supports far corner footing",45.45,5.41,-184.29,12.57,10.82,15.5,C(103,99,80),M.Concrete)
rz("Secondary drying loft steps back from corner",43.50,12.54,-187.67,7.14,3.57,10.4,C(107,99,81),M.Brick)''')
ch('37,7.447,-397,67,.81,110','68,7.447,-397,67,.81,110')
s=s.replace('PHOTO R25','PHOTO R26')
(p/'RouteR26.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r25.py').read_text(encoding='utf-8-sig').replace('R25','R26')
b=b.replace('local pins={V','axes[Enum.KeyCode.Q]={V(26,5.3,22),V(15,7.1,-2),math.deg(2*math.atan(math.tan(math.rad(34))*9/16))}\nlocal pins={V')
# Insert alternate C yaw in the camera source rather than editing locked C.
if 'axes[Enum.KeyCode.Q]' not in b:
 b=b.replace('local pins=""")','axes[Enum.KeyCode.Q]={V(26,5.3,22),V(15,7.1,-2),math.deg(2*math.atan(math.tan(math.rad(34))*9/16))}\nlocal pins=""")')
(p/'build_place_r26.py').write_text(b,encoding='utf-8')
