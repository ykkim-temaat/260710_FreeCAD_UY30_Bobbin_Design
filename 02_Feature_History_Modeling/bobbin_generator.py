import FreeCAD as App
import Part

# ======================================================================
# 1. UY30 트랜스포머 보빈 설계 변수 정의 (Parametric Variables)
# ======================================================================
BOBBIN_ID = 31.0        # 보빈 내경 (Core 기둥 ø30.0 대비 +1.0 여유)
BOBBIN_LENGTH = 78.0    # 보빈 전체 길이 (Core 맞댐 총 길이 80.0 대비 -2.0 여유)
FLANGE_OD = 90.0        # 플랜지(원판) 외경
TUBE_THICKNESS = 2.0    # 원통(Tube) 벽 두께
FLANGE_THICKNESS = 3.0  # 플랜지(Flange) 두께 (CNC 가공 강도 확보)
HOLE_DIA = 3.0          # 와이어 인출용 관통 타공홀 직경

# 타공홀 Z축 방향 위치 결정을 위한 반경(Radius) 변수 정의
HOLE_R1 = 19.5          # 아래쪽 플랜지 1층 홀 반경
HOLE_R2 = 23.5          # 아래쪽 플랜지 2층 홀 반경
HOLE_R3 = 27.5          # 위쪽 플랜지 3층 홀 반경
HOLE_R4 = 42.0          # 위쪽 플랜지 최외각 홀 반경

# ======================================================================
# 2. FreeCAD 3D 형상 모델링 로직 (피처 트리 기반 히스토리 모델링)
# ======================================================================
# 새 문서 생성
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("UY30_Transformer_Bobbin_History")

# A. 메인 바디 구성 요소 생성 (Cylinder 객체 등록)
# 아래쪽 플랜지 Cylinder
bottom_flange = doc.addObject("Part::Cylinder", "BottomFlange")
bottom_flange.Radius = FLANGE_OD / 2.0
bottom_flange.Height = FLANGE_THICKNESS

# 위쪽 플랜지 Cylinder
top_flange = doc.addObject("Part::Cylinder", "TopFlange")
top_flange.Radius = FLANGE_OD / 2.0
top_flange.Height = FLANGE_THICKNESS
top_flange.Placement = App.Placement(App.Base.Vector(0, 0, BOBBIN_LENGTH - FLANGE_THICKNESS), App.Rotation(0, 0, 0))

# 몸통 원통 Cylinder (외경 = 내경 + 두께*2)
tube_od = BOBBIN_ID + (TUBE_THICKNESS * 2)
middle_tube = doc.addObject("Part::Cylinder", "MiddleTube")
middle_tube.Radius = tube_od / 2.0
middle_tube.Height = BOBBIN_LENGTH

# B. 불리언 합치기(Fuse) 피처 생성
# 아래쪽 플랜지 + 위쪽 플랜지
flanges_fuse = doc.addObject("Part::Fuse", "Flanges_Fuse")
flanges_fuse.Base = bottom_flange
flanges_fuse.Tool = top_flange

# 플랜지 합집합 + 몸통 원통
main_body = doc.addObject("Part::Fuse", "MainBody")
main_body.Base = flanges_fuse
main_body.Tool = middle_tube

# C. 내부 관통홀 절삭 (Central Bore)
# 관통을 보장하기 위해 상하로 1.0mm씩 마진을 두어 절삭용 실린더 생성
central_bore = doc.addObject("Part::Cylinder", "CentralBore")
central_bore.Radius = BOBBIN_ID / 2.0
central_bore.Height = BOBBIN_LENGTH + 2.0
central_bore.Placement = App.Placement(App.Base.Vector(0, 0, -1.0), App.Rotation(0, 0, 0))

# 관통홀 절삭
bobbin_body = doc.addObject("Part::Cut", "BobbinBody")
bobbin_body.Base = main_body
bobbin_body.Tool = central_bore

# D. 와이어 인출용 타공홀 생성 및 절삭 (Lead-out Holes)
# 아래쪽 플랜지 관통홀 2개 (Z축: -1mm ~ 플랜지 두께+1mm 영역 관통)
h1 = doc.addObject("Part::Cylinder", "Hole_Bottom_1")
h1.Radius = HOLE_DIA / 2.0
h1.Height = FLANGE_THICKNESS + 2.0
h1.Placement = App.Placement(App.Base.Vector(HOLE_R1, 0, -1.0), App.Rotation(0, 0, 0))

cut_h1 = doc.addObject("Part::Cut", "Cut_Hole1")
cut_h1.Base = bobbin_body
cut_h1.Tool = h1

h2 = doc.addObject("Part::Cylinder", "Hole_Bottom_2")
h2.Radius = HOLE_DIA / 2.0
h2.Height = FLANGE_THICKNESS + 2.0
h2.Placement = App.Placement(App.Base.Vector(HOLE_R2, 0, -1.0), App.Rotation(0, 0, 0))

cut_h2 = doc.addObject("Part::Cut", "Cut_Hole2")
cut_h2.Base = cut_h1
cut_h2.Tool = h2

# 위쪽 플랜지 관통홀 2개 (Z축: 플랜지 시작점-1mm ~ 전체길이+1mm 영역 관통)
h3 = doc.addObject("Part::Cylinder", "Hole_Top_1")
h3.Radius = HOLE_DIA / 2.0
h3.Height = FLANGE_THICKNESS + 2.0
h3.Placement = App.Placement(App.Base.Vector(HOLE_R3, 0, BOBBIN_LENGTH - FLANGE_THICKNESS - 1.0), App.Rotation(0, 0, 0))

cut_h3 = doc.addObject("Part::Cut", "Cut_Hole3")
cut_h3.Base = cut_h2
cut_h3.Tool = h3

h4 = doc.addObject("Part::Cylinder", "Hole_Top_2")
h4.Radius = HOLE_DIA / 2.0
h4.Height = FLANGE_THICKNESS + 2.0
h4.Placement = App.Placement(App.Base.Vector(HOLE_R4, 0, BOBBIN_LENGTH - FLANGE_THICKNESS - 1.0), App.Rotation(0, 0, 0))

final_bobbin = doc.addObject("Part::Cut", "UY30_Bobbin")
final_bobbin.Base = cut_h3
final_bobbin.Tool = h4

# ======================================================================
# 3. FreeCAD 문서 업데이트 및 내보내기 (Export)
# ======================================================================
# 화면 갱신 및 재연산
doc.recompute()

# STEP 파일 추출
Part.export([final_bobbin], "UY30_Bobbin_Design.stp")
print("성공: UY30_Bobbin_Design.stp 파일이 워크스페이스에 내보내졌습니다.")

# FreeCAD 네이티브 파일(.FCStd)로 저장
doc.saveAs("UY30_Bobbin_Design.FCStd")
print("성공: UY30_Bobbin_Design.FCStd 파일이 워크스페이스에 저장되었습니다.")
