# SKYTRACE F-22A · Coastal Operations

해온 군도에서 비행하는 1인용 시뮬레이션 게임의 원본 프로젝트입니다. 외부 지도 서비스와 네트워크 플러그인을 사용하지 않습니다. 첫 실행 방법과 키 설명은 `START_KO.txt`를 참고하세요.

## 게임 열기

1. 압축을 새 폴더에 풀고 Godot 4.7.2 일반판에서 `project/project.godot`를 가져옵니다. 렌더러는 GL Compatibility입니다.
2. 처음에 텍스처, 글꼴, 오디오, GLB를 가져올 때까지 기다립니다. F5로 메인 장면을 실행합니다. F6는 편집 중인 개별 장면을 실행합니다.
3. 게임 파일을 배포하려면 엔진과 같은 버전의 공식 내보내기 템플릿을 설치합니다. Windows, Linux 프리셋에서 `*.dat` 포함 필터와 내장 PCK 설정을 유지하세요. 출력 폴더는 `build/`입니다.

압축을 푼 폴더의 최상위에서 터미널로 실행할 수도 있습니다. 아래 예시는 실행 명령이 `godot`일 때입니다.

```sh
godot --headless --path project --import
godot --path project
godot --headless --path project --export-release Windows
godot --headless --path project --export-release Linux
```

소스 프리셋은 표준 템플릿을 사용합니다. 배포판에 쓰인 별도 Windows 아이콘은 `tools/mark.ico`입니다. 원한다면 Windows 내보내기에서 리소스 편집을 켜고 이 아이콘을 지정할 수 있습니다. 컴파일러와 상용 SDK는 필요하지 않습니다.

## 파일 찾기

| 경로 | 역할 |
| --- | --- |
| `project/main.tscn`, `game/main.gd` | 초기화, 메뉴, 입력, 카메라와 비행 단계 |
| `project/game/flight.gd` | 비행 경로, 동체 자세, 기어, 활주로, 지형 판정, 조종 보조 |
| `project/game/airframe.gd` | 기체 관절과 탑재물, 조종석 화면, 노즐과 표시등 |
| `project/game/operations.gd`, `circuit.gd` | 게임용 탐지, 훈련 표적, 무장, 통합 출격 |
| `project/game/formation.gd`, `models.gd` | 자유 비행 편대기와 훈련장 모델 |
| `project/game/effects.gd`, `fx/`, `snd/` | 폭발, 착수, 섬광, 응결, 연기, 효과음 |
| `project/ui/` | 화면 표시, 레이더, 지도, 다기능 시현기, 한글 글꼴 |
| `project/terrain/` | 지형, 수면, 대기, 구름, 도시, 공항, 교통, 지형 탐색 |
| `project/facility/` | 격납고와 점검 조명 |
| `studio/`, `tools/` | 선택 사항인 Blender 모델 생성기와 환경 제작 도구 |
| `tests/` | 게임 장면과 모델의 자동 검사 예제 |

## 다른 프로젝트에서 활용하기

### 기체

`project/aircraft/F22A.glb`는 게임이 직접 조작하는 중립 자세의 원본입니다. 기체 길이는 약 18.92 m, 날개 폭은 약 13.55 m입니다. 중심에서 앞쪽은 Godot의 -Z, 위쪽은 +Y, 오른쪽은 +X입니다. Blender에서는 기수가 +Y를 향합니다. Godot 안에서 GLB 원본을 다시 저장하면 노드 이름을 바꾸지 마세요.

- 가까운 플레이어 기체는 `F22A.glb`를 사용합니다. `project/game/airframe.gd`의 `build()`로 장면을 만들고 `present()`로 자세를 갱신합니다. 생성 직후 `add_child`로 트리에 붙이고 관절과 텍스처를 연결하는 순서는 `game/main.gd`의 `_ready()`에 있습니다.
- `F22A_LOD1.glb`는 중거리용 약 4.92만 삼각형, `F22A_LOD2.glb`는 원거리용 약 1.70만 삼각형의 모델입니다. 각각 메시 하나와 재질 네 개로 구성되며 바퀴와 무장창이 닫힌 고정 자세입니다. 엔진에서 거리에 따라 모델을 전환하는 예제는 `formation.gd`입니다.
- 따로 제공한 `SKYTRACE_F22A.glb`에는 같은 관절을 움직이는 클립 13개가 들어 있습니다. Godot에서 별도 이름으로 가져오면 AnimationPlayer로 재생할 수 있습니다. 각 발사 클립은 장면의 기본 자세에서 시작합니다. 새 동작을 열기 전 원래 변환을 복원하거나 새 인스턴스를 사용하세요. 수동 조작 코드와 같은 관절의 애니메이션 재생을 겹치면 변환이 덮어써집니다.
- `F22A_MFD0`부터 `F22A_MFD3`까지는 순서대로 항법, 레이더, 자세, 엔진 화면입니다. 원본 모델의 4분할 계기 텍스처는 게임에서 실시간 SubViewport 텍스처로 교체됩니다. 1인칭 시점에서는 `Pilot`을 숨깁니다.
- `DartL/R`는 측면 단거리 미사일, `FoxL/R`는 중거리 미사일, `HammerL/R`는 유도폭탄입니다. `LegL/R`, `NoseLeg`, `SlabL/R`, `RudderL/R`, `NozzleTopL/R`, `NozzleBaseL/R`는 각각 착륙장치, 전가동 수평미익, 방향타, 노즐 계열의 회전축입니다. 전체 계층은 Blender의 아웃라이너에서 확인할 수 있습니다.

### 후방 노즐과 연결부

- 블렌더에서 숫자패드 0으로 카메라를 켠 다음 프레임을 바꿔 보세요. 309는 상부 톱니, 326은 후방, 359는 정비 개방, 397은 입체 외피입니다. 1 또는 420으로 돌아가면 기체 전체가 보입니다.
- `studio/lib/engine.py`가 동체와 추력부 사이의 엇갈리는 경계, 고정식 덮개, 측벽, 중심부와 네 개의 가동부를 생성합니다. `studio/titanium.py`로 금속 표면 전용 텍스처를 다시 생성할 수 있습니다.
- `13_NozzleInspection`은 3.4초짜리 정비 시연입니다. 위와 아래가 반대 방향으로 56도씩 열리는 값은 참고 사진을 바탕으로 정한 연출입니다. 비행 중에는 위아래가 같은 방향으로 기울고 회전수에 따라 간격이 변합니다.
- 메뉴에서 V로 격납고에 들어간 뒤 3은 후방, T는 상부, N은 노즐 점검, Z는 점화, A는 조종면과 노즐 시연입니다. 추력 효과는 `project/fx/jet.gdshader`와 게임의 음향 코드에 포함됩니다. 외부용 GLB에는 모델과 동작만 들어 있습니다.

### 해온 군도

`project/examples/Haeon.tscn`을 부모 장면에 인스턴스로 추가하세요. 단독으로 확인할 때는 `HaeonTour.tscn`을 열고 F6를 누릅니다. 다른 Godot 프로젝트에 옮길 때는 `project/terrain/`, `project/examples/`의 폴더명을 유지한 채 새 프로젝트의 `res://` 아래에 복사하세요. 데모는 일반 3D 카메라를 사용합니다.

- `HaeonTour`에서 1~8로 위치를 고르고 WASD로 이동합니다. Q와 E는 하강과 상승, Shift는 가속, 마우스 드래그는 시선, 휠은 화각, Space는 선회입니다. T와 Y로 시간과 날씨를 바꾸며 F10으로 화질을 바꿉니다.
- 월드 원점에 배치하고 회전과 배율은 기본값을 유지합니다. 지형은 한 변 65,536 m입니다. -Z가 북쪽이며 바다 수면은 Y = 0입니다.
- 인스펙터에서 시간대, 구름, 그래픽 품질, 차량 이동을 바꿀 수 있습니다. 동작 중에는 카메라 주변의 지형 해상도가 조정됩니다. 원경과 구름을 보려면 카메라의 Far를 54,000 m 이상으로 둡니다.
- `ground(x,z)`는 해저를 포함하는 지면 높이, `floor_at(p)`는 바다와 지면 중 높은 쪽, `obstacle_height(p)`는 일부 건물까지 고려한 높이를 반환합니다. 이 프로젝트는 물리 엔진의 정적 삼각형 충돌체 대신 고도 표본을 조회합니다.
- `coast.dat`, `cumulus.dat`, `region.dat`, `trees.dat`는 압축된 환경 데이터입니다. 내보낼 때 이 파일들을 포함하세요. 새 게임 장면에 이미 전역 조명 또는 WorldEnvironment가 있다면 중복되지 않게 조정하세요.

### 후방 모듈만 편집할 때

기체 전체와 별도로 제공한 모델 묶음의 `Aft/F22A_Aft.blend`에는 상하 노즐 4개, 배기 통로, 고정 덮개, 중앙 격벽과 좌우 페어링이 들어 있습니다. 01 컬렉션의 `Aft module`을 선택하고 오브젝트 속성에서 사용자 정의 속성을 엽니다. `Demo`를 끄면 `Open`과 `Pitch`로 각도를 직접 조절할 수 있습니다. `Open`이 1에 가까워질수록 비행용 기울기는 줄어듭니다.

모듈 원점은 가동부 회전축 네 개의 가운데입니다. 전체 기체에 겹쳐 볼 때는 위치만 바꾸고 회전 0, 배율 1을 유지합니다.

| 환경 | 전체 기체 기준 모듈 위치 (m) |
| --- | --- |
| Blender | (0, -6.795, -0.105) |
| glTF / Godot | (0, -0.105, 6.795) |

Blender에서 원래 기체의 `07   /   Propulsion` 컬렉션을 숨긴 다음 후방 모듈을 추가합니다. Godot에서 교체할 때는 기존 부품을 중복 표시하지 말고 `ExhaustL`, `ExhaustR` 두 발광 이펙트 기준점의 경로도 새 모델에 연결하세요. 게임에서 사용하는 원래 발광 효과와 사운드는 GLB에 들어 있지 않습니다.

`F22A_Aft.glb`에는 비행용 `01_Vector`와 정비용 `02_OpenClose`가 들어 있습니다. 각각 전체 기체의 05, 13번 클립과 같은 자세를 사용합니다. 따로 떼어 놓은 모델 앞면은 동체 안으로 들어가는 접합 경계입니다.

## 제작 도구

게임을 열거나 내보낼 때 Blender와 Python은 필요하지 않습니다. 아래 명령은 별도의 복사본에서 기체나 지형을 **다시 생성할 때만** 씁니다. 같은 이름의 출력 파일을 덮어씁니다. 원본 GLB만으로도 Python 3 표준 라이브러리를 이용해 외부용 애니메이션 GLB를 생성할 수 있습니다.

```sh
python3 studio/animate.py
```

Blender 4.3.2의 명령행 예시입니다. 셸 환경 변수 문법은 Linux 기준입니다. 첫 명령은 `output/SKYTRACE_F22A.blend`와 게임의 `project/aircraft/F22A.glb`를 갱신합니다. 두 번째 명령은 경량 모델 두 종류, 세 번째는 클립을 포함한 GLB를 만듭니다. Blender에서 메시와 재질을 직접 편집할 때는 별도 제공한 원본을 열어 다른 이름으로 저장하세요.

```sh
BAKE=1 VIEWS="" blender -b --factory-startup --python-exit-code 1 -P studio/build.py
blender -b output/SKYTRACE_F22A.blend --python-exit-code 1 -P studio/lod.py
python3 studio/animate.py
```

후방 모듈과 두 가지 동작도 재생성할 수 있습니다. 위 단계의 결과 파일이 필요합니다.

```sh
python3 studio/aft_glb.py
blender -b output/SKYTRACE_F22A.blend --python-exit-code 1 -P studio/aft_blend.py
blender --disable-autoexec -b output/F22A_Aft.blend --python-exit-code 1 -P tests/aftcheck.py
```

오프라인 생성 도구는 Python 3.12, NumPy, SciPy, Pillow로 실행했습니다. 텍스처 원본 여섯 장과 미리 생성한 모든 지형 데이터가 들어 있습니다. 선택적 재생성에서 `studio/paint.py`, `studio/panels.py`, `tools/apron.py`는 Linux의 DejaVu 글꼴 경로를 사용합니다. 다른 OS에서는 글꼴 경로만 바꾸면 됩니다. 기본 지형을 바꿀 때는 `python3 tools/relief.py` 다음에 `python3 tools/region/build.py`를 실행하세요. 입체 구름은 `python3 tools/skyfield.py`로 만듭니다. 지형 수정 후에는 활주로와 경유지, 훈련장 위치도 확인하세요.

## 확인 작업

아래 명령은 저장된 임무 점수를 건드리지 않도록 별도의 데이터 경로에서 실행하는 Linux 예시입니다. 테스트를 실행하기 전에 Godot의 에셋 가져오기를 완료하세요.

```sh
export XDG_DATA_HOME="$PWD/qa/game-data"
godot --headless --path project --script "$PWD/tests/suite.gd"
godot --headless --path project --script "$PWD/tests/circuit.gd"
godot --headless --path project --script "$PWD/tests/nav.gd"
godot --headless --path project --script "$PWD/tests/team.gd"
godot --headless --path project --script "$PWD/tests/systems.gd"
godot --headless --path project --script "$PWD/tests/tour.gd"
godot --headless --path project --script "$PWD/tests/nozzles.gd"
godot --headless --path project --script "$PWD/tests/glblib.gd"
```

마지막 검사는 `studio/animate.py`를 먼저 실행하거나 제공된 애니메이션 GLB를 `output/`에 둘 때 작동합니다. `tests/glass.gd`와 `tests/atlas.gd`는 실제 렌더링 창이 있어야 합니다.

모듈을 생성했다면 아래 검사로 원본의 메시, 재질, 이펙트 기준점과 애니메이션 위치를 비교합니다. `output/SKYTRACE_F22A.glb`와 `output/F22A_Aft.glb`가 있어야 합니다.

```sh
godot --headless --path project --script "$PWD/tests/module.gd"
```

## 범위

해온 군도와 훈련 표적은 창작물입니다. 기체는 외형을 참고해 만든 독립적인 모델입니다. 항공전자 장비, 추진, 공력, 레이더 추적, 발사 궤적과 피해 판정에는 게임 규칙을 사용합니다. 실제 기체의 데이터나 검증된 조종 절차로 사용할 수 없습니다. 실제 운항과 공학 설계에 적용하지 마세요.

효과음은 Sound에서 생성한 소재를 편집해 게임용 루프와 단발 음향으로 구성했습니다. Godot와 포함된 글꼴의 저작권 및 라이선스는 `Licenses/`에 있습니다.
