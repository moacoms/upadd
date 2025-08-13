import cv2
import numpy as np

def create_simple_video():
    """간단한 테스트용 동영상 생성"""
    
    # 동영상 설정 (더 작고 짧게)
    width, height = 800, 600
    fps = 15
    duration = 5  # 5초
    total_frames = fps * duration
    
    # 비디오 라이터 생성
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter('test_video.mp4', fourcc, fps, (width, height))
    
    print("간단한 테스트 동영상 생성 중...")
    
    for frame_num in range(total_frames):
        # 단순한 색상 변화 배경
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # 프레임에 따라 색상 변화
        blue = int(255 * abs(np.sin(frame_num * 0.1)))
        green = int(255 * abs(np.cos(frame_num * 0.1)))
        red = int(255 * abs(np.sin(frame_num * 0.05)))
        
        frame[:, :] = [blue, green, red]
        
        # 중앙에 텍스트
        text = f"UPADD TEST - Frame {frame_num}"
        cv2.putText(frame, text, (200, 300), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # 움직이는 원
        center_x = int(400 + 200 * np.sin(frame_num * 0.2))
        center_y = int(300 + 100 * np.cos(frame_num * 0.2))
        cv2.circle(frame, (center_x, center_y), 50, (255, 255, 255), -1)
        
        out.write(frame)
        
        if frame_num % 15 == 0:
            print(f"진행률: {frame_num/total_frames*100:.0f}%")
    
    out.release()
    print("테스트 동영상 생성 완료: test_video.mp4")

if __name__ == "__main__":
    create_simple_video()