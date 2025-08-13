import tkinter as tk
from tkinter import messagebox, simpledialog
import os
import sys
from PIL import Image, ImageTk, ImageDraw
import threading
import time
import json

class ScreenSaverApp:
    def __init__(self):
        self.config_file = "screensaver_config.json"
        self.is_running = False
        self.timer_thread = None
        self.screensaver_window = None
        self.wait_time = self.load_config()
        
        # 메인 설정 창
        self.setup_main_window()
        
    def load_config(self):
        """설정 파일에서 대기 시간 로드"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('wait_time', 5)  # 기본값 5분
            else:
                return 5  # 기본값 5분
        except:
            return 5
    
    def save_config(self, wait_time):
        """설정 파일에 대기 시간 저장"""
        try:
            config = {'wait_time': wait_time}
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"설정 저장 오류: {e}")
    
    def setup_main_window(self):
        """메인 설정 창 생성"""
        self.root = tk.Tk()
        self.root.title("UPADD 화면 보호기")
        self.root.geometry("550x320")
        self.root.resizable(False, False)
        
        # 중앙 정렬
        self.root.geometry('+{}+{}'.format(
            int(self.root.winfo_screenwidth()/2 - 275),
            int(self.root.winfo_screenheight()/2 - 160)
        ))
        
        # 메인 프레임
        main_frame = tk.Frame(self.root, bg='white')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 제목
        title_label = tk.Label(main_frame, text="UPADD 화면 보호기", 
                              font=('Arial', 16, 'bold'), bg='white')
        title_label.pack(pady=(0, 20))
        
        # 설정 프레임
        config_frame = tk.Frame(main_frame, bg='white')
        config_frame.pack(fill='x', pady=10)
        
        tk.Label(config_frame, text="화면 보호기 활성화 시간:", 
                font=('Arial', 12), bg='white').pack(anchor='w')
        
        time_frame = tk.Frame(config_frame, bg='white')
        time_frame.pack(fill='x', pady=5)
        
        self.time_var = tk.StringVar(value=str(self.wait_time))
        time_spinbox = tk.Spinbox(time_frame, from_=1, to=60, width=10, 
                                 textvariable=self.time_var, font=('Arial', 11))
        time_spinbox.pack(side='left')
        
        tk.Label(time_frame, text="분", font=('Arial', 11), bg='white').pack(side='left', padx=(5, 0))
        
        # 버튼 프레임
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill='x', pady=20)
        
        # 첫 번째 줄 버튼들
        first_row = tk.Frame(button_frame, bg='white')
        first_row.pack(fill='x', pady=(0, 10))
        
        # 시작 버튼
        self.start_button = tk.Button(first_row, text="화면 보호기 시작", 
                                     command=self.start_screensaver,
                                     font=('Arial', 12), bg='#4CAF50', fg='white')
        self.start_button.pack(side='left', padx=(0, 10))
        
        # 중지 버튼
        self.stop_button = tk.Button(first_row, text="중지", 
                                    command=self.stop_screensaver,
                                    font=('Arial', 12), bg='#f44336', fg='white',
                                    state='disabled')
        self.stop_button.pack(side='left')
        
        # 두 번째 줄 버튼들
        second_row = tk.Frame(button_frame, bg='white')
        second_row.pack(fill='x')
        
        # 미리보기 버튼
        preview_button = tk.Button(second_row, text="미리보기", 
                                  command=self.show_preview,
                                  font=('Arial', 12), bg='#2196F3', fg='white')
        preview_button.pack(side='left', padx=(0, 10))
        
        # 전체화면 미리보기 버튼
        fullscreen_preview_button = tk.Button(second_row, text="전체 미리보기", 
                                            command=self.show_fullscreen_preview,
                                            font=('Arial', 12), bg='#9C27B0', fg='white')
        fullscreen_preview_button.pack(side='left')
        
        # 상태 표시
        self.status_label = tk.Label(main_frame, text="상태: 대기 중", 
                                    font=('Arial', 10), bg='white', fg='gray')
        self.status_label.pack(pady=(10, 0))
        
        # 창 닫기 이벤트
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def start_screensaver(self):
        """화면 보호기 시작"""
        try:
            self.wait_time = int(self.time_var.get())
            self.save_config(self.wait_time)
            
            self.is_running = True
            self.start_button.config(state='disabled')
            self.stop_button.config(state='normal')
            self.status_label.config(text=f"상태: {self.wait_time}분 후 활성화")
            
            # 타이머 스레드 시작
            self.timer_thread = threading.Thread(target=self.timer_worker, daemon=True)
            self.timer_thread.start()
            
        except ValueError:
            messagebox.showerror("오류", "올바른 시간을 입력해주세요.")
    
    def stop_screensaver(self):
        """화면 보호기 중지"""
        self.is_running = False
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        self.status_label.config(text="상태: 대기 중")
        
        # 화면 보호기 창이 열려있으면 닫기
        if self.screensaver_window:
            try:
                self.screensaver_window.destroy()
            except:
                pass
            self.screensaver_window = None
    
    def timer_worker(self):
        """타이머 작업자 스레드"""
        wait_seconds = self.wait_time * 60
        
        for i in range(wait_seconds):
            if not self.is_running:
                return
            
            remaining = wait_seconds - i
            minutes = remaining // 60
            seconds = remaining % 60
            
            # UI 업데이트
            self.root.after(0, lambda: self.status_label.config(
                text=f"상태: {minutes:02d}:{seconds:02d} 후 활성화"))
            
            time.sleep(1)
        
        if self.is_running:
            # 화면 보호기 실행
            self.root.after(0, self.show_screensaver)
    
    def show_screensaver(self, fullscreen=False):
        """화면 보호기 창 표시"""
        if self.screensaver_window:
            return
        
        try:
            self.screensaver_window = tk.Toplevel(self.root)
            self.screensaver_window.title("UPADD 화면 보호기")
            self.screensaver_window.configure(bg='black')
            
            print(f"화면 보호기 창 생성 - 전체화면: {fullscreen}")  # 디버그 정보
        
        except Exception as e:
            print(f"화면 보호기 창 생성 오류: {e}")
            return
        
        if fullscreen:
            # 전체화면 속성 먼저 설정
            self.screensaver_window.attributes('-fullscreen', True)
            # 상태 업데이트
            self.screensaver_window.update_idletasks()
            # 제목 표시줄 숨기기 (전체화면에서는 필요없지만 안전장치)
            self.screensaver_window.overrideredirect(True)
        else:
            # 테스트용 크기
            self.screensaver_window.geometry("800x600")
            self.screensaver_window.resizable(False, False)
            # 제목 표시줄 숨기기
            self.screensaver_window.overrideredirect(True)
            
            # 중앙 정렬
            self.screensaver_window.geometry('+{}+{}'.format(
                int(self.screensaver_window.winfo_screenwidth()/2 - 400),
                int(self.screensaver_window.winfo_screenheight()/2 - 300)
            ))
        
        # 항상 위에 표시
        self.screensaver_window.attributes('-topmost', True)
        
        # 메인 프레임 (이미지와 버튼을 담을 컨테이너)
        main_frame = tk.Frame(self.screensaver_window, bg='black')
        main_frame.pack(fill='both', expand=True)
        
        # 배너 이미지 로드 및 표시
        self.load_and_display_banner(main_frame, fullscreen)
        
        # 닫기 버튼 (오른쪽 상단) - 화면 보호기 창에 직접 붙이기
        self.create_close_button(self.screensaver_window)
        
        # 창 닫기 이벤트 (overrideredirect=True일 때는 작동 안함)
        self.screensaver_window.protocol("WM_DELETE_WINDOW", self.close_screensaver)
        
        # ESC 키로만 닫기 가능 (전체화면에서 유용)
        if fullscreen:
            self.screensaver_window.bind('<Escape>', lambda e: self.close_screensaver())
        
        # 포커스 설정
        self.screensaver_window.focus_set()
    
    def load_and_display_banner(self, parent_frame, fullscreen=False):
        """배너 이미지 로드 및 표시"""
        banner_path = "유피애드_유피카드20프로할인_안쓰면손해_20250703.jpg"
        
        try:
            if os.path.exists(banner_path):
                # 이미지 로드
                image = Image.open(banner_path)
                
                if fullscreen:
                    # 전체화면의 경우 화면에 꽉 차게 리사이즈 (비율 무시하고 늘림)
                    screen_width = self.screensaver_window.winfo_screenwidth()
                    screen_height = self.screensaver_window.winfo_screenheight()
                    image = image.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
                else:
                    # 창 크기에 맞게 리사이즈 (비율 유지)
                    window_width, window_height = 800, 550  # 닫기 버튼 공간 확보
                    image.thumbnail((window_width, window_height), Image.Resampling.LANCZOS)
                
                # Tkinter 이미지로 변환
                self.banner_photo = ImageTk.PhotoImage(image)
                
                # 라벨에 이미지 표시
                if fullscreen:
                    # 전체화면에서는 이미지가 완전히 화면을 채우도록
                    banner_label = tk.Label(parent_frame, 
                                           image=self.banner_photo, 
                                           bg='black')
                    banner_label.pack(fill='both', expand=True)
                else:
                    # 일반 모드에서는 중앙 정렬
                    banner_label = tk.Label(parent_frame, 
                                           image=self.banner_photo, 
                                           bg='black')
                    banner_label.pack(expand=True)
                
            else:
                # 이미지가 없는 경우 텍스트 표시
                no_image_label = tk.Label(parent_frame, 
                                         text="UPADD\n화면 보호기", 
                                         font=('Arial', 24, 'bold'),
                                         fg='white', bg='black')
                no_image_label.pack(expand=True)
                
        except Exception as e:
            print(f"이미지 로드 오류: {e}")
            # 오류 시 텍스트 표시
            error_label = tk.Label(parent_frame, 
                                  text="UPADD\n화면 보호기", 
                                  font=('Arial', 24, 'bold'),
                                  fg='white', bg='black')
            error_label.pack(expand=True)
    
    def create_close_button(self, parent_frame):
        """닫기 버튼 생성 (오른쪽 상단) - 원본 PNG 파일 사용"""
        close_button_path = "round_btn.png"
        
        # 화면 해상도에 따른 버튼 크기 계산
        screen_width = self.screensaver_window.winfo_screenwidth()
        base_size = max(80, int(screen_width * 0.04))  # 화면 너비의 4%, 최소 80px
        
        try:
            if os.path.exists(close_button_path):
                # 닫기 버튼 이미지 로드
                btn_image = Image.open(close_button_path)
                
                # 원본 비율 유지하면서 해상도에 맞는 크기로 리사이즈
                original_width, original_height = btn_image.size
                if original_width > original_height:
                    new_width = base_size
                    new_height = int((original_height * base_size) / original_width)
                else:
                    new_height = base_size
                    new_width = int((original_width * base_size) / original_height)
                
                btn_image = btn_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                self.close_btn_photo = ImageTk.PhotoImage(btn_image)
                
                close_btn = tk.Button(parent_frame, 
                                     image=self.close_btn_photo,
                                     command=self.close_screensaver,
                                     bg='black', bd=0, highlightthickness=0,
                                     activebackground='black',
                                     relief='flat')
            else:
                # 이미지가 없는 경우 일반 버튼
                font_size = max(20, int(screen_width * 0.015))
                close_btn = tk.Button(parent_frame, 
                                     text="✕",
                                     command=self.close_screensaver,
                                     font=('Arial', font_size, 'bold'),
                                     fg='white', bg='red',
                                     activebackground='darkred')
            
            # 오른쪽 상단에 절대 위치로 배치
            close_btn.place(anchor='ne', relx=0.98, rely=0.02)
            
        except Exception as e:
            print(f"닫기 버튼 이미지 로드 오류: {e}")
            # 오류 시 일반 버튼
            font_size = max(20, int(screen_width * 0.015))
            close_btn = tk.Button(parent_frame, 
                                 text="✕",
                                 command=self.close_screensaver,
                                 font=('Arial', font_size, 'bold'),
                                 fg='white', bg='red',
                                 activebackground='darkred')
            close_btn.place(anchor='ne', relx=0.98, rely=0.02)
    
    def close_screensaver(self):
        """화면 보호기 창 닫기"""
        if self.screensaver_window:
            self.screensaver_window.destroy()
            self.screensaver_window = None
        
        # 화면 보호기 중지
        self.stop_screensaver()
    
    def show_preview(self):
        """미리보기 표시"""
        if self.screensaver_window:
            messagebox.showwarning("경고", "화면 보호기가 이미 실행 중입니다.")
            return
            
        self.show_screensaver(fullscreen=False)
    
    def show_fullscreen_preview(self):
        """전체화면 미리보기 표시"""
        if self.screensaver_window:
            messagebox.showwarning("경고", "화면 보호기가 이미 실행 중입니다.")
            return
            
        self.show_screensaver(fullscreen=True)
    
    def on_closing(self):
        """애플리케이션 종료"""
        self.is_running = False
        if self.screensaver_window:
            self.screensaver_window.destroy()
        self.root.destroy()
    
    def run(self):
        """메인 루프 실행"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ScreenSaverApp()
    app.run()