# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

UPADD 스크린세이버 - PyQt6 기반의 Windows 스크린세이버 애플리케이션입니다. 이미지 배너 표시, 동영상 재생, 타이머 기능을 제공하며 독립 실행 가능한 EXE 파일로 배포됩니다.

## 주요 명령어

### 개발 환경에서 실행
```bash
python screensaver_pyqt.py
```

### EXE 파일 빌드
```bash
# PyInstaller 설치 (한 번만)
pip install pyinstaller

# EXE 빌드
pyinstaller screensaver.spec
```
빌드된 EXE는 `dist/UPADD_ScreenSaver.exe`에 생성됩니다.

### 테스트용 동영상 생성
```bash
# 간단한 테스트 동영상 (800x600, 5초)
python create_simple_video.py

# 고품질 샘플 동영상 (1920x1080, 10초)
python create_sample_video.py
```

## 아키텍처 구조

### 주요 파일
- **`screensaver_pyqt.py`** - 메인 애플리케이션 (PyQt6 기반, 현재 사용)
- **`screensaver.py`** - 레거시 Tkinter 버전 (더 이상 사용하지 않음)
- **`screensaver.spec`** - PyInstaller 빌드 설정

### 핵심 클래스 구조

#### `ScreenSaverApp` (메인 애플리케이션)
- 설정 UI 제공 (타이머, 버튼들)
- 화면보호기 윈도우 생성 및 관리
- JSON 파일을 통한 설정 저장/로드

#### `ScreenSaverWindow` (화면보호기 창)
- `show_video` 매개변수로 이미지/동영상 표시 제어
- 투명 PNG 닫기 버튼 지원
- 창모드/전체화면 지원

#### `VideoOnlyWindow` (동영상 전용 창)
- 동영상만 재생하는 별도 창

#### `VideoPlayer` (동영상 재생)
- OpenCV 기반 동영상 재생
- QTimer를 이용한 프레임 업데이트

#### `TransparentButton` (투명 버튼)
- PNG 투명도 지원하는 커스텀 버튼
- 해상도에 따른 크기 조정

### 리소스 파일 관리

#### `resource_path()` 함수
PyInstaller EXE와 개발환경 모두에서 리소스 파일에 접근할 수 있도록 경로를 처리합니다:
```python
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # PyInstaller EXE
    except Exception:
        base_path = os.path.abspath(".")  # 개발환경
    return os.path.join(base_path, relative_path)
```

#### 필수 리소스 파일
- `round_btn.png` - 투명 닫기 버튼
- `test_video.mp4` - 기본 동영상 파일
- `유피애드_유피카드20프로할인_안쓰면손해_20250703.jpg` - 배너 이미지

### 버튼별 동작

| 버튼 | 동작 | show_video 설정 |
|------|------|----------------|
| 미리보기 | 이미지 배너 (800x600) | False |
| 전체 미리보기 | 이미지 배너 (전체화면) | False |
| 동영상 미리보기 | 동영상 재생 (800x600) | True |
| 동영상 전체보기 | 동영상 재생 (전체화면) | True |
| 화면 보호기 시작 | 타이머 후 동영상 재생 | True |

## 의존성

### Python 패키지
- PyQt6 (GUI 프레임워크)
- OpenCV (cv2) - 동영상 재생
- Pillow (PIL) - 이미지 처리
- NumPy - 배열 처리

### 시스템 요구사항
- Windows (EXE 빌드 대상)
- Python 3.7+

## 설정 파일

`screensaver_config.json` - 타이머 설정을 저장하는 JSON 파일:
```json
{
  "wait_time": 5
}
```

## 중요 구현 사항

### PyInstaller 리소스 처리
모든 파일 접근 시 `resource_path()` 함수를 사용해야 합니다. 직접 파일 경로를 사용하면 EXE에서 동작하지 않습니다.

### 동영상 우선순위
1. `test_video.mp4` (지정된 파일)
2. 현재 디렉토리의 다른 동영상 파일 (.mp4, .avi, .mov, .mkv, .wmv)
3. 동영상이 없으면 이미지 배너 표시

### 윈도우 관리
미리보기 창들은 `hide()` + `deleteLater()`로 정리하여 메인 프로그램이 종료되지 않도록 합니다.