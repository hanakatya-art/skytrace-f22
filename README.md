# SKYTRACE F-22A · 해온 군도

해안 도시와 산맥, 섬 사이를 비행하는 1인용 데스크톱 시뮬레이터입니다. 자유 비행부터 이륙과 착륙 훈련, 공대공 요격, 공대지 타격까지 일곱 가지 임무를 선택할 수 있습니다. 통합 출격에서는 시동을 걸고 임무를 마친 뒤 출발 기지로 돌아와 착륙합니다.

**[Windows x64 다운로드](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Windows_x64.zip)** · **[Linux x64 다운로드](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Linux_x64.zip)** · [한국어 비행 안내서](SKYTRACE_Guide_KO.pdf) · [비행 영상](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Flight.mp4)

![해온 군도 비행 시뮬레이터의 실제 게임 화면](docs/SKYTRACE_Gameplay.jpg)

## 첫 비행

1. 운영체제에 맞는 ZIP을 새 폴더에 모두 풀고 Windows에서는 `SKYTRACE.exe`, Linux에서는 `./SKYTRACE.x86_64`를 실행하세요. Linux에서 실행 권한이 없으면 먼저 `chmod +x SKYTRACE.x86_64`를 실행합니다.
2. 메인 메뉴에서 **1 → Enter**로 자유 비행을 시작합니다. **N**으로 경유지를 고르고 **J**를 누르면 항로를 따라 비행합니다. **F1**은 조종석, **F2**는 기체 뒤에서 보는 시점입니다.
3. 직접 조종할 때는 방향키로 기수와 롤을 제어하고 **W / S**로 추력을 조절하세요. **Z**로 슈퍼크루즈를 전환하고 **Shift**를 누르는 동안 애프터버너를 사용합니다.

실행판은 별도 엔진 설치 없이 오프라인에서 동작합니다. Windows용 [안내서 PDF](SKYTRACE_Guide_KO.pdf)는 별도로 내려받을 수 있습니다. OpenGL 3.3 호환 그래픽 환경을 권장합니다. Windows 실행 파일은 서명되지 않았습니다. 빠른 시점 변화와 폭발 섬광이 포함됩니다.

[전체 조작키](START_KO.txt) · [전체 다운로드](https://github.com/hanakatya-art/skytrace-f22/tree/builds-v1.3.0) · [릴리스 노트](https://github.com/hanakatya-art/skytrace-f22/releases/tag/v1.3.0) · [SHA-256 검증값](docs/SKYTRACE_SHA256.txt)

## 기체 살펴보기

메인 메뉴에서 **V → 3 → T**를 차례로 눌러 동체와 두 엔진 사이의 톱니형 연결부를 위에서 살펴보세요. **N**으로 입체 노즐을 열고 닫고, **Z**로 점화하거나 **A**로 조종면과 노즐이 연동되는 모습을 볼 수 있습니다.

[기체 세부 사진](docs/SKYTRACE_F22A_Details.jpg) · [Blender와 GLB 모델 묶음](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Hangar.zip) · [노즐 동작 미리보기](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Flight.webp)

## 소스에서 실행하기

[소스 ZIP](https://github.com/hanakatya-art/skytrace-f22/raw/refs/tags/builds-v1.3.0/SKYTRACE_Source.zip)을 풀거나 이 저장소의 `main` 브랜치를 복제합니다. 배포 파일은 [builds-v1.3.0](https://github.com/hanakatya-art/skytrace-f22/tree/builds-v1.3.0) 태그에 따로 모았습니다.

Godot 4.7.2 일반판에서 [project/project.godot](project/project.godot)를 가져오고 에셋 준비가 끝나면 **F5**를 누르세요. 터미널에서는 저장소 최상위에서 다음 명령을 실행합니다.

```sh
godot --headless --path project --import
godot --path project
```

[개발 안내서](DEVELOPMENT.md)에 빌드, 기체와 지형 재생성, 테스트 절차가 있습니다. 게임과 지형은 [project/](project/)에, Blender 모델 생성기는 [studio/](studio/)에, 자동 검사는 [tests/](tests/)에 있습니다. 엔진과 글꼴의 라이선스는 [Licenses/](Licenses/)에서 확인할 수 있습니다.

해온 군도는 가상의 지역입니다. 비행 물리, 항공전자 장비, 무장 동작은 게임에 맞게 단순화했으며 실제 항공기 운항과 훈련에는 사용할 수 없습니다.
