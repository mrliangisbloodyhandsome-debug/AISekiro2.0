# vision.py
import mss
import cv2
import numpy as np
import time

class Vision:
    def __init__(self, top=30, left=0, width=1280, height=720):
        # 设定游戏窗口所在的位置和大小
        self.monitor = {"top": top, "left": left, "width": width, "height": height}
        self.sct = mss.mss()

    def get_frame(self):
        # 1. 获取原始彩色大图（留给算奖励用！）
        raw_img = np.array(self.sct.grab(self.monitor))
        
        # 2. 获取处理后的黑白小图（留给 AI 大脑看！）
        img_gray = cv2.cvtColor(raw_img, cv2.COLOR_BGRA2GRAY)
        img_resized = cv2.resize(img_gray, (84, 84))
        state_frame = img_resized / 255.0 
        
        # 🔴 注意这里：我们同时返回了两张图
        return raw_img, state_frame

'''   
if __name__ == "__main__":
    print("启动视觉测试...")
    print("请把《只狼》窗口移动到屏幕左上角 (0, 0) 的位置。")
    print("按 'q' 键退出测试。")
    
    # 实例化我们的视觉模块
    vision = Vision(top=30, left=0, width=1280, height=720)
    
    # 记录时间用于计算帧率 (FPS)
    last_time = time.time()
    
    while True:
        # 1. 获取 AI 处理后的画面 (它是一个 0~1 的矩阵)
        frame = vision.get_frame()
        
        # 2. 为了方便人类肉眼观察，我们把 84x84 的画面放大到 400x400
        # 使用 INTER_NEAREST (最近邻插值) 可以保留像素颗粒感，让你清楚看到AI眼里的画质
        display_frame = cv2.resize(frame, (400, 400), interpolation=cv2.INTER_NEAREST)
        
        # 3. 显示图像
        cv2.imshow("AI Vision Test - 84x84 (Press 'q' to quit)", display_frame)
        
        # 4. 计算并打印帧率 (FPS)，看看截图速度够不够快
        current_time = time.time()
        fps = 1 / (current_time - last_time)
        last_time = current_time
        # \r 可以让终端里的输出在一行不断刷新，不刷屏
        print(f"当前获取画面的FPS: {fps:.0f} 帧/秒", end="\r") 
        
        # 5. 监听键盘事件，如果按下 'q' 就退出循环
        if cv2.waitKey(1) & 0xFF == ord('q') or cv2.waitKey(1) & 0xFF == ord('Q'):
            print("\n测试结束，关闭窗口。")
            break
            
    # 清理所有OpenCV弹出的窗口
    cv2.destroyAllWindows()
'''