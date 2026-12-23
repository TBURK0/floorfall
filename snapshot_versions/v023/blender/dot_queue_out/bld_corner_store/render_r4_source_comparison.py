"""Corner R4 source-only comparison views; no export/native save."""
import hashlib,json,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;OLD=P.parent/'candidate_sump_lantern_market_r2_exact'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(P/'source_sump_lantern_market_r4_supported_crate.py')=='f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d'
assert H(P/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json')=='9a12e57d698804046da9adff2f00ae213f11faf631f192fddd73c819a9a10593'
assert H(OLD/'render_sump_lantern_market_r2_corrected.py')=='11773516fe009ac27b9e01e6180724d1ef2b13c3e059877a256c737148a5600e'
assert json.loads((P/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json').read_text())['pass']
assert shutil.disk_usage(P).free>12*2**30
O=P/'r4_source_comparison_640';assert not O.exists();O.mkdir()
marker='# Context only: authentic geometry'
source=(P/'source_sump_lantern_market_r4_supported_crate.py').read_text(encoding='utf8')
exec(compile(source.split(marker)[0],str(P/'source_sump_lantern_market_r4_supported_crate.py'),'exec'),globals())
tail=marker+(OLD/'render_sump_lantern_market_r2_corrected.py').read_text(encoding='utf8').split(marker)[1]
tail=tail.replace("('stair_route',(SX,N+.38,H+1.68),(SX,1.15,1.6),22)]","('stair_route',(SX,N+.38,H+1.68),(SX,1.15,1.6),22),('upper_stock_support',(SX,6.68,H+1.68),(8.28,7.25,H+.23),24)]")
tail=tail.replace("('shop_counter','backstock','upper_caretaker','stair_route')","('shop_counter','backstock','upper_caretaker','stair_route','upper_stock_support')")
tail=tail.replace("('street_eye','market_window','wide_plot'):continue","('street_eye','backstock','upper_stock_support'):continue")
tail=tail.replace("P/('corrected_lod_'+n+'.png')","O/('source_r4_'+n+'.png')")
assert "('street_eye','backstock','upper_stock_support'):continue" in tail and 'source_r4_' in tail
exec(compile(tail,str(OLD/'render_sump_lantern_market_r2_corrected.py')+' [review context only]','exec'),globals())
files={f.name:{'sha256':H(f),'bytes':f.stat().st_size} for f in O.glob('*.png')};assert len(files)==3
(O/'SOURCE_COMPARISON_RECEIPT.json').write_text(json.dumps({'status':'SOURCE comparison only; no actual FBX/native export','source_preflight_sha256':'9a12e57d698804046da9adff2f00ae213f11faf631f192fddd73c819a9a10593','source_sha256':'f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d','historical_context_sha256':'11773516fe009ac27b9e01e6180724d1ef2b13c3e059877a256c737148a5600e','stage_only_context_not_exported':True,'dimensions':[640,360],'prior_comparison':'street_eye and backstock same R2 camera; upper_stock_support new actual route view of moved crate; no extra lights','files':files},indent=2),encoding='utf8')
print('CORNER_SOURCE_COMPARE',files,flush=True)

