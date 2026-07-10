# Antigravity와 함께하는 FreeCAD AI 협업 모델링 가이드

본 문서는 Google Antigravity 2.0, CLI, IDE, Python SDK를 활용하여 FreeCAD 3D 모델링 작업을 효율적으로 계획하고 수행하는 구체적인 가이드라인을 제공합니다.

---

## 1. FreeCAD & Antigravity 협업 모델링의 핵심 개념

FreeCAD는 강력한 **Python API**와 내장 Python 콘솔을 제공합니다. Antigravity의 AI 에이전트는 사용자와 대화하며 FreeCAD가 이해할 수 있는 Python 스크립트(CAD 형상 생성, 치수 변경, 조립 등)를 작성하고 실행 및 검증할 수 있습니다.

```mermaid
graph TD
    User([사용자]) -->|1. 설계 조건 제시 & 이미지 피드백| AGY[Antigravity 2.0 / IDE / CLI]
    AGY -->|2. Python 스크립트 생성 및 수정| PyScript[FreeCAD Script.py]
    PyScript -->|3. FreeCAD Python API 실행| FreeCAD[FreeCAD Engine]
    FreeCAD -->|4. 3D 형상 & 렌더링 이미지 생성| Output[3D Model / PNG]
    Output -->|5. 시각적 피드백 피딩| User
```

---

## 2. 개발 환경 구축 및 준비 단계

### 1) 워크스페이스 디렉토리 설정
현재 작업 디렉토리 `c:\Workspaces\study\FreeCAD\260710_CoopWithAntigravity`를 프로젝트 루트로 삼고, 여기에 모델링 스크립트와 검증용 아웃풋을 저장합니다.

### 2) Python SDK 설치 및 실행 환경 구성
FreeCAD에 포함된 Python 또는 외부 Python 환경에 Antigravity SDK를 설치합니다.

```powershell
# 1. Antigravity SDK 설치
pip install google-antigravity

# 2. agy CLI 인증 및 초기화
agy
```
> [!IMPORTANT]
> CLI 실행 후 최초 1회 브라우저 OAuth 인증 절차가 진행됩니다. 화면의 안내에 따라 인증을 완료하세요.

---

## 3. 각 구성요소(CLI, IDE, 2.0, SDK)별 활용 전략

### A. Antigravity IDE (VS Code 기반) : 코드 생산 및 정밀 편집
*   **Inline Edit (<kbd>Ctrl</kbd> + <kbd>I</kbd>)**: FreeCAD API를 이용한 형상(Box, Cylinder, Sketcher 등) 생성 코드 블록을 작성하거나 즉시 수정할 때 유용합니다.
*   **Auto-complete (Tab)**: FreeCAD API 모듈(`FreeCAD`, `Part`, `Draft`)을 사용할 때 함수명이나 속성을 빠르게 자동완성합니다.
*   **Inline Code Lenses**: 작성된 모델링 스크립트 위에 나타나는 "Run" 또는 "Explain" 렌즈를 통해 파생 스크립트를 즉시 생성/검증합니다.

### B. Antigravity CLI (`agy`) : 빠른 명령 실행 및 디버깅
*   터미널에서 직접 파이썬 스크립트를 실행하여 모델의 이상 여부를 확인하고, 에러 로그가 나면 CLI에 즉시 붙여넣어 AI의 빠른 수정(Diagnostic Auto-Fix)을 받습니다.
*   `/context` 명령을 통해 에이전트가 현재 탐색 중인 FreeCAD 스크립트 파일이 문맥에 포함되어 있는지 확인 가능합니다.

### C. Antigravity 2.0 : 설계 진행 제어 및 시각적 검증
*   **Task List (`task.md`)**: 복잡한 모델링 작업(예: 바디 스케치 -> 돌출 -> 필렛 적용 -> 어셈블리)을 단계별 태스크로 나누어 진행률을 실시간 관리합니다.
*   **Media Upload (Drag & Drop)**: FreeCAD의 3D 뷰를 캡처하여 Antigravity 2.0 채팅창에 드래그하면, AI가 모델링의 형상이 맞게 나왔는지 눈으로 직접 비교하고 오류를 지적/수정해 줍니다.
*   **Artifacts**: 모델 설계 요구사항 명세, 파라미터 테이블(엑셀/마크다운 형식)을 아티팩트로 관리하여 언제든 일관된 치수 데이터를 AI에 학습시킵니다.

### D. Antigravity Python SDK : 자동화 스크립트 및 동적 제어
*   사용자의 Python 코드에서 직접 `Agent`를 임베딩하여, 런타임에 에이전트와 대화하며 CAD를 조작하는 완전 자동화 루프를 만듭니다.
*   **코드 예시 (FreeCAD 내에서 에이전트를 호출하여 큐브 생성):**

```python
import asyncio
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig
import FreeCAD as App
import Part

async def generate_cad_by_ai(prompt):
    # 에이전트가 FreeCAD API 관련 동작을 수행할 수 있도록 설정
    config = LocalAgentConfig(
        system_instructions="You are an expert in FreeCAD Python scripting. Output ONLY executable python code blocks for FreeCAD API.",
        capabilities=CapabilitiesConfig()
    )
    
    async with Agent(config) as agent:
        response = await agent.chat(prompt)
        # 생성된 코드 블록을 추출하여 실행 (exec)
        code = ""
        async for token in response:
            code += token
        
        # FreeCAD 문서 내에서 실행할 코드만 파싱 후 실행
        print(f"AI가 작성한 코드:\n{code}")
        # 주의: exec()를 사용해 동적으로 생성된 CAD 코드를 반영 가능

# 실행 예시:
# asyncio.run(generate_cad_by_ai("원통(Cylinder)을 반경 5mm, 높이 20mm로 생성하고 좌표 (10, 0, 0)에 위치시켜줘."))
```

---

## 4. 실전 FreeCAD 모델링 워크플로우 (Step-by-Step)

AI의 도움을 받아 **"모터 장착용 L자형 브래킷"**을 설계하는 구체적인 예시 시나리오입니다.

### [1단계] 아웃라인 설계 협의 (Antigravity 2.0)
1.  사용자가 요구사양을 AI에게 입력합니다:
    *   *“모터 규격은 NEMA 17이며, 브래킷 두께는 5mm, 고정 홀 4개 필요. L자 구조의 파이썬 코드를 작성하고 싶어.”*
2.  AI가 구조 설계를 설명하는 `implementation_plan.md` 아티팩트를 작성합니다.

### [2단계] 스케치 및 형상 코드 생성 (Antigravity IDE)
1.  AI가 `bracket_generator.py`를 생성하고 FreeCAD 스케치 및 돌출 코드를 작성합니다.
2.  `PartDesign` 또는 `Part` 워크벤치 API를 사용하여 베이스 플레이트와 벽면 플레이트를 정의합니다.

### [3단계] 검증 및 디버깅 (Antigravity CLI)
1.  사용자 또는 AI가 터미널에서 FreeCAD의 Python 인터프리터를 호출하여 코드를 실행합니다.
    *   `& "C:\Program Files\FreeCAD 0.21\bin\FreeCADCmd.exe" -P bracket_generator.py` (FreeCAD 경로 예시)
2.  오류가 발생할 경우, AI가 CLI 또는 IDE 내부 에러 트레이스백을 수신하여 즉시 복구(Auto-Fix)합니다.

### [4단계] 시각적 교정 (Antigravity 2.0 Canvas)
1.  생성된 모델링을 GUI FreeCAD에서 열어 캡처합니다.
2.  캡처 이미지를 Antigravity 2.0에 첨부하며 피드백합니다:
    *   *“이쪽 모서리가 너무 약해 보여. 보강 리브(Rib)를 2mm 두께로 추가하는 코드를 추가해줘.”*
3.  AI가 이를 반영하여 코드를 업데이트합니다.

---

## 5. 성공적인 수행을 위한 추천 팁 & 단축키

*   **치수 변수화**: 스크립트 작성 시 수치를 하드코딩하지 않고 상단에 `LENGTH = 50.0`, `WIDTH = 30.0`과 같이 변수화하도록 AI에게 요청하세요. 치수 변경 피드백이 매우 쉬워집니다.
*   **`/goal` 명령 활용**: 복잡한 기계 장치 설계 시, `/goal` 슬래시 명령을 활용해 AI에게 장기적이고 집요한 최적화 임무를 부여할 수 있습니다.
*   **`/browser` 명령 활용**: FreeCAD API 사용법 중 기억나지 않는 세부 클래스(예: `Sketcher::Constraint`)가 있다면 `/browser` 또는 `@` 멘션 기능을 이용해 공식 문서를 실시간 참조하게 하세요.
