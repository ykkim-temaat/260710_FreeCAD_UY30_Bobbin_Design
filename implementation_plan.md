# 피처 트리 기반 히스토리 모델링(Feature-based History Modeling) 전환 계획

본 문서는 `bobbin_generator.py` 스크립트를 수정하여 FreeCAD 네이티브 파일(.FCStd)을 열었을 때 모델링 이력(Cylinder, Fuse, Cut 등의 트리 구조)이 그대로 유지되도록 설계 방식을 전환하기 위한 구현 계획서입니다.

## User Review Required

> [!IMPORTANT]
> **모델링 설계 패러다임 전환**
> 기존 방식은 파이썬 메모리 상에서 형상 연산(`Part.makeCylinder()`, `fuse()`, `cut()`)을 모두 마치고 최종 단일 Solid 형상만 FreeCAD 문서에 등록하는 "비파괴적 일시 모델링" 방식이었습니다. 
> 이 방식을 변경하여 **FreeCAD 문서 객체(`doc.addObject`)로 개별 피처들을 직접 추가하고 관계를 연결하는 방식**으로 수정합니다. 
> 이로 인해 FreeCAD GUI의 작업 트리(Combo View > Tree View)에 Cylinder, Fuse, Cut 피처들이 계층 구조로 남아 언제든지 치수 변경이 가능해집니다.

## Open Questions

- 없음. (요구사항이 "설계 이력 유지"로 명확함)

## Proposed Changes

### [Bobbin Generator]

#### [MODIFY] [bobbin_generator.py](file:///c:/Workspaces/study/FreeCAD/260710_CoopWithAntigravity/02_Feature_History_Modeling/bobbin_generator.py)
* `Part.makeCylinder(...)` 대신 `doc.addObject("Part::Cylinder", "...")`를 통해 FreeCAD 내 피처 객체로 등록합니다.
* `translate()`를 직접 Shape에 적용하는 대신, 객체의 `Placement` 속성에 변위(Vector)를 대입하여 위치 지정을 파라메트릭하게 유지합니다.
* `Part.fuse()` 및 `Part.cut()` 연산 대신 `doc.addObject("Part::Fuse", "...")` 및 `doc.addObject("Part::Cut", "...")` 객체를 추가하여 이들을 연결해 줌으로써 작업 이력 트리를 빌드합니다.

구체적인 설계 이력 트리 구조:
```mermaid
graph TD
    BottomFlange[BottomFlange Cylinder] --> Flanges_Fuse[Flanges_Fuse Fuse]
    TopFlange[TopFlange Cylinder] --> Flanges_Fuse
    Flanges_Fuse --> MainBody[MainBody Fuse]
    MiddleTube[MiddleTube Cylinder] --> MainBody
    
    MainBody --> BobbinBody[BobbinBody Cut]
    CentralBore[CentralBore Cylinder] --> BobbinBody
    
    BobbinBody --> Cut_Hole1[Cut_Hole1 Cut]
    Hole_Bottom_1[Hole_Bottom_1 Cylinder] --> Cut_Hole1
    
    Cut_Hole1 --> Cut_Hole2[Cut_Hole2 Cut]
    Hole_Bottom_2[Hole_Bottom_2 Cylinder] --> Cut_Hole2
    
    Cut_Hole2 --> Cut_Hole3[Cut_Hole3 Cut]
    Hole_Top_1[Hole_Top_1 Cylinder] --> Cut_Hole3
    
    Cut_Hole3 --> UY30_Bobbin[UY30_Bobbin Cut]
    Hole_Top_2[Hole_Top_2 Cylinder] --> UY30_Bobbin
```

## Verification Plan

### Automated Tests
- CLI에서 스크립트 실행 후 에러가 발생하지 않는지 확인:
  ```powershell
  & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" bobbin_generator.py
  ```

### Manual Verification
- 생성된 `UY30_Bobbin_Design.FCStd` 파일의 파이썬 객체 목록을 로컬에서 CLI 스크립트로 덤프하여 `BottomFlange`, `TopFlange`, `Flanges_Fuse` 등 모든 문서 피처 객체들이 계층적으로 존재하는지 검증합니다.
