import cv2
import numpy as np
import os

def create_sample_video():
    """테스트용 샘플 동영상 생성"""
    
    # 동영상 설정
    width, height = 1920, 1080
    fps = 30
    duration = 10  # 10초
    total_frames = fps * duration
    
    # 비디오 라이터 생성
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter('sample_video.mp4', fourcc, fps, (width, height))
    
    print("샘플 동영상 생성 중...")
    
    for frame_num in range(total_frames):
        # 무지개 그라데이션 배경 생성
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # 시간에 따라 변하는 색상
        hue = (frame_num * 2) % 180
        
        # HSV 색상으로 그라데이션 생성
        for y in range(height):
            for x in range(width):
                # 원형 그라데이션
                center_x, center_y = width // 2, height // 2
                distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                max_distance = np.sqrt(center_x**2 + center_y**2)
                
                # HSV 값 계산
                h = int((hue + distance / max_distance * 60) % 180)
                s = 255
                v = int(255 * (1 - distance / max_distance * 0.5))
                
                # HSV를 BGR로 변환
                hsv_pixel = np.uint8([[[h, s, v]]])
                bgr_pixel = cv2.cvtColor(hsv_pixel, cv2.COLOR_HSV2BGR)
                frame[y, x] = bgr_pixel[0, 0]
        
        # 텍스트 추가
        text = f"UPADD 샘플 동영상 - {frame_num//fps + 1}초"
        cv2.putText(frame, text, (width//2 - 200, height//2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # 프레임 쓰기
        out.write(frame)
        
        # 진행률 표시
        if frame_num % 30 == 0:
            print(f"진행률: {frame_num/total_frames*100:.1f}%")
    
    # 리소스 해제
    out.release()
    print("샘플 동영상 생성 완료: sample_video.mp4")

if __name__ == "__main__":
    create_sample_video()