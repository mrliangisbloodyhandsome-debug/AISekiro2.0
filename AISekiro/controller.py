# controller.py
import vgamepad as vg
import time

class Controller:
    def __init__(self):
        # 初始化虚拟Xbox360手柄
        # 注意：第一次运行 vgamepad 可能会提示你安装 ViGEmBus 驱动，按提示安装即可
        self.gamepad = vg.VX360Gamepad()
        self.action_space = 8 # 总共有8个动作

    def take_action(self, action_index):
        """根据传入的序号执行对应的按键"""
        # 0: 发呆 (什么都不按)
        # 1: 攻击/回生 (RB)
        # 2: 格挡 (LB)
        # 3: 垫步/闪避 (B)
        # 4: 向前移动 (左摇杆 推上)
        # 5: 向后移动 (左摇杆 推下)
        # 6: 向左移动 (左摇杆 推左)
        # 7: 向右移动 (左摇杆 推右)
        # 8: 锁定视角 (按下右摇杆 R3)
        
        if action_index == 1:
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER)
        elif action_index == 2:
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER)
        elif action_index == 3:
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)
        elif action_index == 4:
            # 左摇杆：X轴0(居中)，Y轴1.0(推到最上)
            self.gamepad.left_joystick_float(x_value_float=0.0, y_value_float=1.0)
        elif action_index == 5:
            # 左摇杆：X轴0(居中)，Y轴-1.0(推到最下)
            self.gamepad.left_joystick_float(x_value_float=0.0, y_value_float=-1.0)
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)
        elif action_index == 6:
            # 左摇杆：X轴-1.0(推到最左)，Y轴0(居中)
            self.gamepad.left_joystick_float(x_value_float=-1.0, y_value_float=0.0)
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)
        elif action_index == 7:
            # 左摇杆：X轴1.0(推到最右)，Y轴0(居中)
            self.gamepad.left_joystick_float(x_value_float=1.0, y_value_float=0.0)
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)
        elif action_index == 8:
            # 按下右摇杆 (Right Thumb / R3)
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB)
            
        self.gamepad.update() # 让按键生效
        
        # 保持按下状态 0.1 秒（模拟人类按键的停留时间，太短游戏可能识别不到）
        time.sleep(0.1)       
        
        self.gamepad.reset()  # 松开所有按键
        self.gamepad.update() # 让松开生效

'''
# ==========================================
# 下面是专门用于独立测试的代码
# 只有当你直接运行 python controller.py 时才会执行
# ==========================================

if __name__ == "__main__":
    print("🎮 启动虚拟手柄控制器测试...")
    
    try:
        controller = Controller()
        print("✅ 虚拟手柄初始化成功！")
    except Exception as e:
        print(f"❌ 虚拟手柄初始化失败: {e}")
        print("提示：如果是第一次运行，请确保已安装 ViGEmBus 驱动。")
        exit()

    print("\n⚠️  请在 5 秒内用鼠标点击切换到《只狼》游戏窗口！")
    for i in range(5, 0, -1):
        print(f"倒计时: {i} 秒...")
        time.sleep(1)

    print("\n--- 🎬 动作测试开始 ---")

    # 1. 测试攻击
    print("👉 正在执行：1 - 攻击 (预期：主角挥刀)")
    controller.take_action(1)
    time.sleep(1.5) # 等待主角把动作做完

    # 2. 测试格挡
    print("👉 正在执行：2 - 格挡 (预期：主角举刀防御)")
    controller.take_action(2)
    time.sleep(1.5)

    # 3. 测试垫步
    print("👉 正在执行：3 - 垫步/闪避 (预期：主角向前或向后垫步)")
    controller.take_action(3)
    time.sleep(1.5)

    # 4. 测试发呆
    print("👉 正在执行：0 - 发呆 (预期：主角什么都不做)")
    controller.take_action(0)
    time.sleep(1.5)

    # 5. 组合连招测试
    print("👉 正在执行：组合动作 - 攻击后立刻格挡 (模拟拼刀)")
    controller.take_action(1)
    time.sleep(0.4) # 挥刀一半立刻格挡
    controller.take_action(2)
    
    print("\n✅ 测试结束！")
'''