# environment.py
from vision import Vision
from controller import Controller
import numpy as np
import time
import cv2

class SekiroEnv:
    def __init__(self):
        self.vision = Vision(top=30, left=0, width=1280, height=720)
        self.controller = Controller()
        self.action_size = self.controller.action_space
        self.previous_raw_frame = None # 🔴 改成保存上一帧的彩色大图

    def reset(self):
        """游戏重新开始（或者AI死后复活）时调用，获取初始画面"""
        print("环境重置，准备开始新回合...")
        
        # 🔴 接收原始图和小图
        raw_frame, state_frame = self.vision.get_frame()
        self.previous_raw_frame = raw_frame
        
        # 为了让AI有动态视觉，初始状态我们复制4张一样的"小图"叠加
        state = np.stack((state_frame, state_frame, state_frame, state_frame), axis=0) 
        return state

    def step(self, action, current_state):
        """AI执行一个动作，环境返回：(新画面状态, 奖励, 是否死亡)"""
        # 1. 做出动作
        self.controller.take_action(action)
        
        # 2. 获取新画面
        new_raw_frame, new_state_frame = self.vision.get_frame()
        
        # 3. 计算奖励 🔴 注意：这里传进去的是原始的高清彩色图！
        reward, done = self.calculate_reward(self.previous_raw_frame, new_raw_frame)
        self.previous_raw_frame = new_raw_frame
        
        # 4. 更新状态 (把最老的一帧扔掉，加入最新的小图，保持4帧)
        next_state = np.append(current_state[1:], np.expand_dims(new_state_frame, 0), axis=0)
        
        return next_state, reward, done

    # ==========================================
    # 🔴 修复1：在参数中加上 self
    # ==========================================
    def get_bar_value(self, frame, top, bottom, left, right, color_type):
        """从完整的游戏画面中，抠出血条/架势条，并计算它的长度"""
        roi = frame[top:bottom, left:right]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGRA2BGR) 
        hsv = cv2.cvtColor(hsv, cv2.COLOR_BGR2HSV)
        
        if color_type == 'red':
            lower = np.array([0, 150, 100])
            upper = np.array([10, 255, 255])
        elif color_type == 'yellow':
            lower = np.array([15, 150, 150])
            upper = np.array([35, 255, 255])
        else:
            return 0
            
        mask = cv2.inRange(hsv, lower, upper)
        value = cv2.countNonZero(mask)
        return value
    
    # ==========================================
    # 🌟 新增功能：用视觉检测屏幕中间的“死”字
    # ==========================================
    def detect_death_character(self, frame):
        """检测屏幕正中间是否有大大的'死'字"""
        # 1. 截取屏幕正中间的一大块区域 (适用于 1280x720 分辨率)
        # 坐标大概是：Y轴 200~520，X轴 400~880
        roi = frame[200:520, 400:880] 
        
        # 2. 转换颜色空间到 HSV
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGRA2BGR)
        hsv = cv2.cvtColor(hsv, cv2.COLOR_BGR2HSV)
        
        # 3. 提取大红色 
        # (红色在 OpenCV 的 HSV 空间里比较特殊，分布在 0~10 和 170~180 两段，所以要提取两次再相加)
        lower_red1 = np.array([0, 150, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 150, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2
        
        # 4. 计算纯红色的像素点数量
        red_pixels = cv2.countNonZero(mask)
        
        # 5. 如果中间有超过 3000 个红色像素，我们基本确信“死”字出现了！
        if red_pixels > 3000:
            return True
        return False

    def calculate_reward(self, old_frame, new_frame):
        reward = 0
        done = False
        
        # ==========================================
        # 🔴 修复2：调用时必须在前面加上 self.
        # ==========================================
        old_my_hp = self.get_bar_value(old_frame, 644, 667, 70, 490, 'red')
        old_boss_hp = self.get_bar_value(old_frame, 58, 78, 74, 350, 'red')
        old_my_pos = self.get_bar_value(old_frame, 619, 631, 497, 783, 'yellow')
        old_boss_pos = self.get_bar_value(old_frame, 40, 54, 391, 885, 'yellow')
        
        new_my_hp = self.get_bar_value(new_frame, 644, 667, 70, 490, 'red')
        new_boss_hp = self.get_bar_value(new_frame, 58, 78, 74, 350, 'red')
        new_my_pos = self.get_bar_value(new_frame, 619, 631, 497, 783, 'yellow')
        new_boss_pos = self.get_bar_value(new_frame, 40, 54, 391, 885, 'yellow')
        
        # 3. 计算变化量 (Delta)
        my_hp_loss = old_my_hp - new_my_hp
        boss_hp_loss = old_boss_hp - new_boss_hp
        my_pos_gain = new_my_pos - old_my_pos
        boss_pos_gain = new_boss_pos - old_boss_pos
        
        # 4. 根据变化量结算奖励
        reward -= 0.1 
        
        if boss_hp_loss > 20: 
            reward += 0.5*boss_hp_loss
            print("💡 好球！砍中敌人！boss血量降低:"+str(boss_hp_loss))
            
        if boss_pos_gain > 100:
            reward += 0.03*boss_pos_gain
            print("🎯 好弹刀！boss架势条提升:"+str(boss_pos_gain))
            
        if my_hp_loss > 50:
            reward -= 0.02*my_hp_loss
            print("💥 完蛋，挨揍了！我血量降低:"+str(my_hp_loss))
            
        if my_pos_gain > 20:
            reward -= 0.01*my_pos_gain
            print("😭 好像被干掉了！我架势条提升:"+str(my_pos_gain))

        if new_my_hp < 100: 
            reward -= 100.0
            done = True
            print("💀 菜，就多练 (AI死亡)")
            
        return reward, done