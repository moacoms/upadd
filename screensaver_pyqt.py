import sys
import os
import threading
import time
import json
import cv2
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QLabel, QPushButton, QSpinBox, 
                            QFrame, QMessageBox)
from PyQt6.QtCore import QTimer, QThread, pyqtSignal, Qt
from PyQt6.QtGui import QPixmap, QFont, QPalette, QColor, QPainter, QImage
from PIL import Image

def resource_path(relative_path):
    """PyInstaller에서 리소스 파일 경로를 가져오는 함수"""
    try:
        # PyInstaller로 만든 실행파일에서는 _MEIPASS 폴더에 리소스가 있음
        base_path = sys._MEIPASS
    except Exception:
        # 개발 환경에서는 현재 디렉토리 사용
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

class VideoPlayer(QLabel):
    """동영상 재생을 위한 커스텀 라벨"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.is_fullscreen = False
        
    def load_video(self, video_path, fullscreen=False):
        """동영상 로드 및 재생 시작"""
        self.is_fullscreen = fullscreen
        
        # 동영상 파일 확인 (resource_path 사용)
        full_video_path = resource_path(video_path)
        if not os.path.exists(full_video_path):
            print(f"동영상 파일을 찾을 수 없습니다: {full_video_path}")
            return False
            
        # OpenCV로 동영상 열기
        self.cap = cv2.VideoCapture(full_video_path)
        if not self.cap.isOpened():
            print(f"동영상을 열 수 없습니다: {video_path}")
            return False
            
        # FPS 가져오기 (기본값 30fps)
        fps = int(self.cap.get(cv2.CAP_PROP_FPS)) or 30
        self.timer.start(1000 // fps)  # ms로 변환
        
        print(f"동영상 재생 시작: {full_video_path}, FPS: {fps}")
        return True
        
    def update_frame(self):
        """프레임 업데이트"""
        if self.cap is None:
            return
            
        ret, frame = self.cap.read()
        if not ret:
            # 동영상 끝에 도달하면 처음부터 다시 재생
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
            
        if ret:
            # OpenCV BGR을 RGB로 변환
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 화면 크기에 맞게 리사이즈
            if self.is_fullscreen:
                screen = QApplication.primaryScreen()
                screen_size = screen.geometry()
                target_width = screen_size.width()
                target_height = screen_size.height()
            else:
                target_width = 800
                target_height = 600
                
            resized_frame = cv2.resize(rgb_frame, (target_width, target_height))
            
            # QImage로 변환
            h, w, ch = resized_frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(resized_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            
            # QPixmap으로 변환하여 라벨에 설정
            self.setPixmap(QPixmap.fromImage(qt_image))
            
    def stop_video(self):
        """동영상 재생 중지"""
        if self.timer.isActive():
            self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None

class ScreenSaverWorker(QThread):
    """백그라운드 타이머 워커"""
    time_updated = pyqtSignal(str)
    start_screensaver = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.is_running = False
        self.wait_time = 5
        
    def set_wait_time(self, minutes):
        self.wait_time = minutes
        
    def run(self):
        wait_seconds = self.wait_time * 60
        
        for i in range(wait_seconds):
            if not self.is_running:
                return
                
            remaining = wait_seconds - i
            minutes = remaining // 60
            seconds = remaining % 60
            
            self.time_updated.emit(f"상태: {minutes:02d}:{seconds:02d} 후 활성화")
            time.sleep(1)
        
        if self.is_running:
            self.start_screensaver.emit()
    
    def stop(self):
        self.is_running = False
        self.quit()
        self.wait()

class TransparentButton(QLabel):
    """투명 배경을 지원하는 커스텀 버튼"""
    clicked = pyqtSignal()
    
    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.load_image()
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
    def load_image(self):
        full_image_path = resource_path(self.image_path)
        if os.path.exists(full_image_path):
            # 화면 해상도에 따른 크기 계산
            screen = QApplication.primaryScreen()
            screen_width = screen.geometry().width()
            base_size = max(80, int(screen_width * 0.04))
            
            # PIL로 이미지 로드 및 리사이즈
            pil_image = Image.open(full_image_path)
            if pil_image.mode != 'RGBA':
                pil_image = pil_image.convert('RGBA')
                
            # 비율 유지하면서 리사이즈
            original_width, original_height = pil_image.size
            if original_width > original_height:
                new_width = base_size
                new_height = int((original_height * base_size) / original_width)
            else:
                new_height = base_size
                new_width = int((original_width * base_size) / original_height)
                
            pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # PIL을 PyQt QPixmap으로 변환
            pil_image.save("temp_btn.png")
            pixmap = QPixmap("temp_btn.png")
            os.remove("temp_btn.png")
            
            self.setPixmap(pixmap)
            self.setFixedSize(pixmap.size())
        else:
            # 이미지가 없으면 텍스트로 대체
            self.setText("✕")
            self.setStyleSheet("QLabel { color: white; font-size: 24px; font-weight: bold; background: red; border-radius: 15px; padding: 5px; }")
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

class ScreenSaverWindow(QMainWindow):
    """화면 보호기 창"""
    
    def __init__(self, fullscreen=False, show_video=True):
        super().__init__()
        self.fullscreen = fullscreen
        self.show_video = show_video  # 동영상 표시 여부
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("UPADD 화면 보호기")
        
        if self.fullscreen:
            self.showFullScreen()
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setGeometry(100, 100, 800, 600)
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
            # 중앙 정렬
            screen = QApplication.primaryScreen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - 800) // 2
            y = (screen_geometry.height() - 600) // 2
            self.move(x, y)
        
        # 검정 배경
        self.setStyleSheet("QMainWindow { background-color: black; }")
        
        # 메인 위젯
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # 배너 이미지 표시
        self.setup_banner(main_widget)
        
        # 닫기 버튼 (투명 배경)
        self.setup_close_button(main_widget)
        
    def setup_banner(self, parent):
        """배너 동영상/이미지 설정"""
        # show_video가 False면 무조건 이미지만 표시
        if not self.show_video:
            self.setup_image_banner(parent)
            return
            
        # show_video가 True면 동영상 우선 표시
        # 지정된 동영상 파일을 우선적으로 찾기
        preferred_video = "test_video.mp4"
        video_path = None
        
        # 지정된 동영상이 있는지 먼저 확인
        if os.path.exists(resource_path(preferred_video)):
            video_path = preferred_video
        else:
            # 없으면 다른 동영상 파일 찾기
            video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
            try:
                base_path = sys._MEIPASS if hasattr(sys, '_MEIPASS') else '.'
                for file in os.listdir(base_path):
                    if any(file.lower().endswith(ext) for ext in video_extensions):
                        video_path = file
                        break
            except:
                pass
        
        # 동영상이 있으면 동영상 재생, 없으면 이미지 표시
        if video_path:
            print(f"동영상 발견: {video_path}")
            self.video_player = VideoPlayer(parent)
            
            if self.fullscreen:
                screen = QApplication.primaryScreen()
                screen_size = screen.geometry()
                self.video_player.setGeometry(0, 0, screen_size.width(), screen_size.height())
            else:
                self.video_player.setGeometry(0, 0, 800, 600)
                
            # 동영상 로드 및 재생
            if not self.video_player.load_video(video_path, self.fullscreen):
                # 동영상 로드 실패시 이미지로 fallback
                self.setup_image_banner(parent)
        else:
            # 동영상이 없으면 기존 이미지 표시
            self.setup_image_banner(parent)
            
    def setup_image_banner(self, parent):
        """이미지 배너 설정 (동영상이 없을 때)"""
        banner_path = "유피애드_유피카드20프로할인_안쓰면손해_20250703.jpg"
        full_banner_path = resource_path(banner_path)
        
        if os.path.exists(full_banner_path):
            banner_label = QLabel(parent)
            
            # 이미지 로드
            pil_image = Image.open(full_banner_path)
            
            if self.fullscreen:
                # 전체화면에서는 화면에 꽉 차게 (비율 무시하고 늘림)
                screen = QApplication.primaryScreen()
                screen_size = screen.geometry()
                pil_image = pil_image.resize((screen_size.width(), screen_size.height()), Image.Resampling.LANCZOS)
                banner_label.setGeometry(0, 0, screen_size.width(), screen_size.height())
                banner_label.setScaledContents(True)  # 전체 영역에 맞게 스케일링
            else:
                # 창 모드에서는 창 크기에 맞게 (비율 유지)
                pil_image.thumbnail((800, 550), Image.Resampling.LANCZOS)
                banner_label.setGeometry(0, 0, 800, 600)
            
            # PIL을 QPixmap으로 변환
            pil_image.save("temp_banner.jpg")
            pixmap = QPixmap("temp_banner.jpg")
            os.remove("temp_banner.jpg")
            
            banner_label.setPixmap(pixmap)
            if not self.fullscreen:  # 창 모드에서만 setScaledContents 적용
                banner_label.setScaledContents(True)
        else:
            # 이미지도 없으면 텍스트로 대체
            banner_label = QLabel("UPADD\n화면 보호기", parent)
            banner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            banner_label.setStyleSheet("QLabel { color: white; font-size: 24px; font-weight: bold; }")
            if self.fullscreen:
                screen = QApplication.primaryScreen()
                screen_size = screen.geometry()
                banner_label.setGeometry(0, 0, screen_size.width(), screen_size.height())
            else:
                banner_label.setGeometry(0, 0, 800, 600)
    
    def setup_close_button(self, parent):
        """투명 PNG 닫기 버튼 설정"""
        close_btn = TransparentButton("round_btn.png", parent)
        close_btn.clicked.connect(self.close_screensaver)
        
        # 오른쪽 상단에 배치
        if self.fullscreen:
            screen = QApplication.primaryScreen()
            screen_size = screen.geometry()
            close_btn.move(screen_size.width() - close_btn.width() - 20, 20)
        else:
            close_btn.move(800 - close_btn.width() - 20, 20)
    
    def close_screensaver(self):
        """화면 보호기 닫기"""
        # 동영상 재생 중지
        if hasattr(self, 'video_player') and self.video_player:
            self.video_player.stop_video()
        self.hide()  # close() 대신 hide() 사용
        self.deleteLater()  # 메모리에서 완전히 제거
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape and self.fullscreen:
            self.close_screensaver()
        super().keyPressEvent(event)

class VideoOnlyWindow(QMainWindow):
    """동영상만 재생하는 창"""
    
    def __init__(self, fullscreen=False):
        super().__init__()
        self.fullscreen = fullscreen
        self.video_player = None
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("UPADD 동영상 미리보기")
        
        if self.fullscreen:
            self.showFullScreen()
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setGeometry(100, 100, 800, 600)
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
            # 중앙 정렬
            screen = QApplication.primaryScreen()
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - 800) // 2
            y = (screen_geometry.height() - 600) // 2
            self.move(x, y)
        
        # 검정 배경
        self.setStyleSheet("QMainWindow { background-color: black; }")
        
        # 메인 위젯
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # 동영상 재생
        self.setup_video(main_widget)
        
        # 닫기 버튼
        self.setup_close_button(main_widget)
        
    def setup_video(self, parent):
        """동영상 설정"""
        # 지정된 동영상 파일을 우선적으로 찾기
        preferred_video = "test_video.mp4"
        video_path = None
        
        # 지정된 동영상이 있는지 먼저 확인
        if os.path.exists(resource_path(preferred_video)):
            video_path = preferred_video
        else:
            # 없으면 다른 동영상 파일 찾기
            video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
            try:
                base_path = sys._MEIPASS if hasattr(sys, '_MEIPASS') else '.'
                for file in os.listdir(base_path):
                    if any(file.lower().endswith(ext) for ext in video_extensions):
                        video_path = file
                        break
            except:
                pass
        
        if video_path:
            print(f"동영상 재생: {video_path}")
            self.video_player = VideoPlayer(parent)
            
            if self.fullscreen:
                screen = QApplication.primaryScreen()
                screen_size = screen.geometry()
                self.video_player.setGeometry(0, 0, screen_size.width(), screen_size.height())
            else:
                self.video_player.setGeometry(0, 0, 800, 600)
                
            # 동영상 로드 및 재생
            if not self.video_player.load_video(video_path, self.fullscreen):
                # 동영상 로드 실패시 텍스트 표시
                self.show_no_video(parent)
        else:
            # 동영상이 없으면 텍스트 표시
            self.show_no_video(parent)
            
    def show_no_video(self, parent):
        """동영상이 없을 때 표시"""
        no_video_label = QLabel("동영상을 찾을 수 없습니다\ntest_video.mp4", parent)
        no_video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        no_video_label.setStyleSheet("QLabel { color: white; font-size: 18px; font-weight: bold; }")
        if self.fullscreen:
            screen = QApplication.primaryScreen()
            screen_size = screen.geometry()
            no_video_label.setGeometry(0, 0, screen_size.width(), screen_size.height())
        else:
            no_video_label.setGeometry(0, 0, 800, 600)
    
    def setup_close_button(self, parent):
        """투명 PNG 닫기 버튼 설정"""
        close_btn = TransparentButton("round_btn.png", parent)
        close_btn.clicked.connect(self.close_video)
        
        # 오른쪽 상단에 배치
        if self.fullscreen:
            screen = QApplication.primaryScreen()
            screen_size = screen.geometry()
            close_btn.move(screen_size.width() - close_btn.width() - 20, 20)
        else:
            close_btn.move(800 - close_btn.width() - 20, 20)
    
    def close_video(self):
        """동영상 창 닫기"""
        # 동영상 재생 중지
        if self.video_player:
            self.video_player.stop_video()
        self.hide()
        self.deleteLater()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close_video()
        super().keyPressEvent(event)

class ScreenSaverApp(QMainWindow):
    """메인 애플리케이션"""
    
    def __init__(self):
        super().__init__()
        self.config_file = "screensaver_config.json"
        self.screensaver_window = None
        self.worker = None
        self.wait_time = self.load_config()
        self.setup_ui()
        
    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('wait_time', 5)
            else:
                return 5
        except:
            return 5
    
    def save_config(self, wait_time):
        try:
            config = {'wait_time': wait_time}
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"설정 저장 오류: {e}")
    
    def setup_ui(self):
        self.setWindowTitle("UPADD 화면 보호기")
        self.setFixedSize(550, 380)  # 동영상 버튼 추가로 높이 증가
        
        # 중앙 정렬
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        x = (screen_geometry.width() - 550) // 2
        y = (screen_geometry.height() - 380) // 2
        self.move(x, y)
        
        # 메인 위젯
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_widget.setStyleSheet("QWidget { background-color: white; }")
        
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 제목
        title_label = QLabel("UPADD 화면 보호기")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # 시간 설정
        time_frame = QFrame()
        time_layout = QHBoxLayout(time_frame)
        
        time_layout.addWidget(QLabel("화면 보호기 활성화 시간:"))
        
        self.time_spinbox = QSpinBox()
        self.time_spinbox.setRange(1, 60)
        self.time_spinbox.setValue(self.wait_time)
        self.time_spinbox.setSuffix("분")
        time_layout.addWidget(self.time_spinbox)
        
        time_layout.addStretch()
        layout.addWidget(time_frame)
        
        # 버튼들
        button_frame1 = QFrame()
        button_layout1 = QHBoxLayout(button_frame1)
        
        self.start_button = QPushButton("화면 보호기 시작")
        self.start_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-size: 12px; padding: 8px; }")
        self.start_button.clicked.connect(self.start_screensaver)
        button_layout1.addWidget(self.start_button)
        
        self.stop_button = QPushButton("중지")
        self.stop_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-size: 12px; padding: 8px; }")
        self.stop_button.clicked.connect(self.stop_screensaver)
        self.stop_button.setEnabled(False)
        button_layout1.addWidget(self.stop_button)
        
        layout.addWidget(button_frame1)
        
        button_frame2 = QFrame()
        button_layout2 = QHBoxLayout(button_frame2)
        
        preview_button = QPushButton("미리보기")
        preview_button.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-size: 12px; padding: 8px; }")
        preview_button.clicked.connect(self.show_preview)
        button_layout2.addWidget(preview_button)
        
        fullscreen_button = QPushButton("전체 미리보기")
        fullscreen_button.setStyleSheet("QPushButton { background-color: #9C27B0; color: white; font-size: 12px; padding: 8px; }")
        fullscreen_button.clicked.connect(self.show_fullscreen_preview)
        button_layout2.addWidget(fullscreen_button)
        
        layout.addWidget(button_frame2)
        
        # 동영상 미리보기 버튼 추가
        button_frame3 = QFrame()
        button_layout3 = QHBoxLayout(button_frame3)
        
        video_preview_button = QPushButton("동영상 미리보기")
        video_preview_button.setStyleSheet("QPushButton { background-color: #FF5722; color: white; font-size: 12px; padding: 8px; }")
        video_preview_button.clicked.connect(self.show_video_preview)
        button_layout3.addWidget(video_preview_button)
        
        video_fullscreen_button = QPushButton("동영상 전체보기")
        video_fullscreen_button.setStyleSheet("QPushButton { background-color: #E91E63; color: white; font-size: 12px; padding: 8px; }")
        video_fullscreen_button.clicked.connect(self.show_video_fullscreen)
        button_layout3.addWidget(video_fullscreen_button)
        
        layout.addWidget(button_frame3)
        
        # 상태 표시
        self.status_label = QLabel("상태: 대기 중")
        self.status_label.setStyleSheet("QLabel { color: #333; font-size: 14px; font-weight: bold; padding: 10px; background-color: #f0f0f0; border-radius: 5px; }")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
    def start_screensaver(self):
        if self.screensaver_window:
            return
            
        self.wait_time = self.time_spinbox.value()
        self.save_config(self.wait_time)
        
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        
        # 시작 메시지 표시
        QMessageBox.information(self, "화면 보호기 시작", 
                               f"화면 보호기가 {self.wait_time}분 후에 자동으로 시작됩니다.\n"
                               f"아래 상태창에서 남은 시간을 확인할 수 있습니다.")
        
        # 워커 스레드 시작
        self.worker = ScreenSaverWorker()
        self.worker.set_wait_time(self.wait_time)
        self.worker.time_updated.connect(self.update_status)
        self.worker.start_screensaver.connect(self.on_timer_finished)
        self.worker.is_running = True
        self.worker.start()
    
    def update_status(self, text):
        """상태 업데이트 (색상 변경 포함)"""
        self.status_label.setText(text)
        if "활성화" in text:
            # 타이머 실행 중일 때 파란색
            self.status_label.setStyleSheet("QLabel { color: white; font-size: 14px; font-weight: bold; padding: 10px; background-color: #2196F3; border-radius: 5px; }")
        else:
            # 대기 중일 때 회색
            self.status_label.setStyleSheet("QLabel { color: #333; font-size: 14px; font-weight: bold; padding: 10px; background-color: #f0f0f0; border-radius: 5px; }")
    
    def on_timer_finished(self):
        """타이머 완료 시 화면 보호기 시작"""
        # 상태 업데이트
        self.status_label.setText("화면 보호기 실행 중...")
        self.status_label.setStyleSheet("QLabel { color: white; font-size: 14px; font-weight: bold; padding: 10px; background-color: #4CAF50; border-radius: 5px; }")
        
        # 화면 보호기 시작
        self.show_screensaver(False, show_video=True)  # 동영상 포함
    
    def stop_screensaver(self):
        if self.worker:
            self.worker.stop()
            self.worker = None
            
        if self.screensaver_window:
            try:
                self.screensaver_window.hide()
                self.screensaver_window.deleteLater()
            except:
                pass
            self.screensaver_window = None
            
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        
        # 상태 초기화
        self.status_label.setText("상태: 대기 중")
        self.status_label.setStyleSheet("QLabel { color: #333; font-size: 14px; font-weight: bold; padding: 10px; background-color: #f0f0f0; border-radius: 5px; }")
        
        # 중지 메시지 표시
        QMessageBox.information(self, "화면 보호기 중지", "화면 보호기가 중지되었습니다.")
    
    def show_preview(self):
        self.show_screensaver(False, show_video=False)  # 이미지만 표시
    
    def show_fullscreen_preview(self):
        self.show_screensaver(True, show_video=False)  # 이미지만 표시
    
    def show_video_preview(self):
        """동영상만 미리보기 (창 모드)"""
        self.show_video_only(False)
    
    def show_video_fullscreen(self):
        """동영상만 전체화면"""
        self.show_video_only(True)
    
    def show_video_only(self, fullscreen):
        """동영상만 재생하는 창 생성"""
        # 기존 화면 보호기가 있다면 정리
        if self.screensaver_window:
            try:
                self.screensaver_window.hide()
                self.screensaver_window.deleteLater()
            except:
                pass
            self.screensaver_window = None
            
        # 동영상 전용 창 생성
        try:
            self.screensaver_window = VideoOnlyWindow(fullscreen)
            self.screensaver_window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
            self.screensaver_window.show()
        except Exception as e:
            print(f"동영상 창 생성 오류: {e}")
            self.screensaver_window = None
    
    def show_screensaver(self, fullscreen, show_video=True):
        # 기존 화면 보호기가 있다면 정리
        if self.screensaver_window:
            try:
                self.screensaver_window.hide()
                self.screensaver_window.deleteLater()
            except:
                pass
            self.screensaver_window = None
            
        # 새로운 화면 보호기 생성
        try:
            self.screensaver_window = ScreenSaverWindow(fullscreen, show_video)
            self.screensaver_window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)  # 자동 삭제 방지
            self.screensaver_window.show()
        except Exception as e:
            print(f"화면 보호기 생성 오류: {e}")
            self.screensaver_window = None
    
    def on_screensaver_closed(self):
        if self.screensaver_window:
            self.screensaver_window = None

def main():
    app = QApplication(sys.argv)
    window = ScreenSaverApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()