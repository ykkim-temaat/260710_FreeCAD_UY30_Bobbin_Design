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
# 2. FreeCAD 3D 형상 모델링 로직
# ======================================================================
# 새 문서 생성
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("UY30_Transformer_Bobbin")

# A. 메인 바디 생성 (원통형 튜브 + 양단 플랜지)
# 아래쪽 플랜지
bottom_flange = Part.makeCylinder(FLANGE_OD / 2.0, FLANGE_THICKNESS)

# 위쪽 플랜지 (전체 길이 끝단 부근으로 z축 평행 이동)
top_flange = Part.makeCylinder(FLANGE_OD / 2.0, FLANGE_THICKNESS)
top_flange.translate(App.Base.Vector(0, 0, BOBBIN_LENGTH - FLANGE_THICKNESS))

# 몸통 원통 (외경 = 내경 + 두께*2)
tube_od = BOBBIN_ID + (TUBE_THICKNESS * 2)
middle_tube = Part.makeCylinder(tube_od / 2.0, BOBBIN_LENGTH)

# 플랜지와 원통을 단일 솔리드로 합치기(Fuse)
bobbin_solid = bottom_flange.fuse(top_flange).fuse(middle_tube)

# B. 내부 코어 관통홀 절삭 (Central Bore)
# 관통을 보장하기 위해 상하로 1.0mm씩 마진을 두어 절삭용 실린더 생성
central_bore = Part.makeCylinder(BOBBIN_ID / 2.0, BOBBIN_LENGTH + 2.0)
central_bore.translate(App.Base.Vector(0, 0, -1.0))
bobbin_body = bobbin_solid.cut(central_bore)

# C. 와이어 인출용 타공홀 생성 및 절삭 (Lead-out Holes)
# 아래쪽 플랜지 관통홀 2개 (Z축: -1mm ~ 플랜지 두께+1mm 영역 관통)
h1 = Part.makeCylinder(HOLE_DIA / 2.0, FLANGE_THICKNESS + 2.0)
h1.translate(App.Base.Vector(HOLE_R1, 0, -1.0))

h2 = Part.makeCylinder(HOLE_DIA / 2.0, FLANGE_THICKNESS + 2.0)
h2.translate(App.Base.Vector(HOLE_R2, 0, -1.0))

# 위쪽 플랜지 관통홀 2개 (Z축: 플랜지 시작점-1mm ~ 전체길이+1mm 영역 관통)
h3 = Part.makeCylinder(HOLE_DIA / 2.0, FLANGE_THICKNESS + 2.0)
h3.translate(App.Base.Vector(HOLE_R3, 0, BOBBIN_LENGTH - FLANGE_THICKNESS - 1.0))

h4 = Part.makeCylinder(HOLE_DIA / 2.0, FLANGE_THICKNESS + 2.0)
h4.translate(App.Base.Vector(HOLE_R4, 0, BOBBIN_LENGTH - FLANGE_THICKNESS - 1.0))

# 최종 형상에서 타공홀 절삭
final_bobbin = bobbin_body.cut(h1).cut(h2).cut(h3).cut(h4)

# ======================================================================
# 3. FreeCAD 문서 업데이트 및 내보내기 (Export)
# ======================================================================
# 생성된 Shape를 FreeCAD 파트 객체로 등록
bobbin_obj = doc.addObject("Part::Feature", "Bobbin")
bobbin_obj.Shape = final_bobbin

# 화면 갱신
doc.recompute()

# [추가] 양산용 STEP 파일로 자동 추출 기능 (콘솔/CLI 환경 실행 대비)
Part.export([bobbin_obj], "UY30_Bobbin_Design.stp")
print("성공: UY30_Bobbin_Design.stp 파일이 워크스페이스에 내보내졌습니다.")

# FreeCAD 네이티브 파일(.FCStd)로 저장
doc.saveAs("UY30_Bobbin_Design.FCStd")
print("성공: UY30_Bobbin_Design.FCStd 파일이 워크스페이스에 저장되었습니다.")
