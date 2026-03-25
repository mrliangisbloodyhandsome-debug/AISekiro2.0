# train.py
import torch
import torch.nn as nn
import random
from collections import deque
import numpy as np
import time
import os
import keyboard
# 导入刚才写的模块
from environment import SekiroEnv
from model import DQN

# ===== 训练超参数设置 =====
BATCH_SIZE = 32      # 每次从记忆里抽多少条出来学习
LR = 0.0001          # 学习率
GAMMA = 0.99         # 折扣因子（多看重未来的奖励）
EPSILON_START = 1.0  # 初始探索率：100%乱按
EPSILON_END = 0.1    # 最低探索率：10%乱按
EPSILON_DECAY = 0.995# 每次减少多少探索率
MEMORY_SIZE = 10000  # 记忆库容量

def train():
    # 1. 实例化环境和模型
    env = SekiroEnv()
    model = DQN(env.action_size)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.MSELoss() 
    memory = deque(maxlen=MEMORY_SIZE)
    

    # ==========================================
    # 🌟 新增：智能断点续传系统
    # 你只需要在这里填入你想接着练的局数。如果从头开始，填 0。
    # ==========================================
    RESUME_EPISODE = 140  # <--- 假设你要接着第 20 局练，就在这里改数字
    
    if RESUME_EPISODE > 0:
        load_path = f"sekiro_dqn_ep{RESUME_EPISODE}.pth"
        if os.path.exists(load_path):
            model.load_state_dict(torch.load(load_path))
            print(f"🧠 成功加载第 {RESUME_EPISODE} 局的大脑！")
            
            # 【核心数学公式】：推算出读取这局时，探索率应该降到多少了
            # 公式：初始探索率 * (衰减率 的 N次方)
            calculated_epsilon = EPSILON_START * (EPSILON_DECAY ** RESUME_EPISODE)
            # 确保推算出来的探索率没有低于我们设置的下限 (EPSILON_END)
            epsilon = max(EPSILON_END, calculated_epsilon) 
            
            print(f"🎲 自动继承历史探索率：{epsilon:.2f} (意味着它现在有 {epsilon*100:.0f}% 的概率会乱按)")
            
            # 把起始局数设置为当前局数 + 1
            start_episode = RESUME_EPISODE + 1
        else:
            print(f"❌ 找不到存档 {load_path}，将从头开始全新训练！")
            epsilon = EPSILON_START
            start_episode = 1
    else:
        print("🌱 从头开始全新训练！")
        epsilon = EPSILON_START
        start_episode = 1

    # 2. 开始多局游戏训练
    # 🔴 注意：这里的 range 也要跟着改！从 start_episode 开始，再练 1000 局
    for episode in range(start_episode, start_episode + 1000): 
        state = env.reset() 
        total_reward = 0
        state = env.reset() # 拿到开局4帧画面
        total_reward = 0
        stop_training = False
        while True:
            if keyboard.is_pressed('p'):
                print(f"\n🛑 检测到退出指令 'p'！正在进行紧急安全保存...")
                # 紧急保存当前进度，加上 _backup 后缀以防覆盖正常存档
                emergency_save_path = f"sekiro_dqn_ep{episode}_backup.pth"
                torch.save(model.state_dict(), emergency_save_path)
                print(f"💾 紧急备份已保存至：{emergency_save_path}")
                print("👋 训练已安全终止，辛苦了！")
                
                stop_training = True # 标记为需要彻底停止
                break # 跳出当前局的 while 循环
            # ==========================================
            # 3. 决定动作（探索 vs 利用）
            if random.random() < epsilon:
                action = random.randint(0, env.action_size - 1) # 瞎按
            else:
                # 把状态变成张量喂给模型
                state_tensor = torch.FloatTensor(state).unsqueeze(0) 
                q_values = model(state_tensor)
                action = torch.argmax(q_values).item() # 选最高分的按键
            
            # 4. 执行动作，与环境交互
            next_state, reward, done = env.step(action, state)
            total_reward += reward
            
            # 5. 存入记忆库 (经验回放)
            memory.append((state, action, reward, next_state, done))
            state = next_state # 进入下一个状态
            
            # 6. 大脑学习过程 (如果记忆库的数据足够了)
            if len(memory) > BATCH_SIZE:
                # 随机抽出32条记忆
                batch = random.sample(memory, BATCH_SIZE)
                
                # 拆包数据
                states = torch.FloatTensor(np.array([b[0] for b in batch]))
                actions = torch.LongTensor([b[1] for b in batch]).unsqueeze(1)
                rewards = torch.FloatTensor([b[2] for b in batch])
                next_states = torch.FloatTensor(np.array([b[3] for b in batch]))
                dones = torch.FloatTensor([b[4] for b in batch])
                
                # 计算当前Q值和目标Q值
                current_q = model(states).gather(1, actions).squeeze()
                max_next_q = model(next_states).max(1)[0]
                target_q = rewards + (1 - dones) * GAMMA * max_next_q
                
                # 计算误差并更新权重
                loss = loss_fn(current_q, target_q.detach())
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
            if done:
                print(f"第 {episode} 局结束 | 总得分: {total_reward:.2f} | 乱按概率: {epsilon:.2f}")
                print("💀 血条见底！正在等待 '死' 字出现...")
                
                # 1. 动态检测“死”字
                timeout = 100 
                while timeout > 0:
                    raw_frame, _ = env.vision.get_frame() 
                    if env.detect_death_character(raw_frame):
                        print("🩸 确认死亡！")
                        break 
                    time.sleep(0.1)
                    timeout -= 1
                
                # 2. “死”字出现后，只等 1.5 秒即可按 RB（不用等3秒那么久）
                time.sleep(0.1) 
                
                print("🔄 尝试按 RB 回生！")
                env.controller.take_action(1) 
                
                # ==========================================
                # 🌟 极速响应核心：动态监测血条恢复
                # ==========================================
                print("⏳ 动态监测起身动作...")
                wait_up = 40 # 最多等4秒
                while wait_up > 0:
                    rf, _ = env.vision.get_frame()
                    # 直接调用 env 里的找血条方法，坐标用你之前量好的：644, 667, 70, 490
                    current_hp = env.get_bar_value(rf, 644, 667, 70, 490, 'red')
                    
                    # 只要血条超过 150 像素（回生会恢复一半血量，绝对大于150）
                    if current_hp > 150: 
                        print("🤺 AI 已站起！立刻恢复战斗！")
                        break # 立刻跳出等待，不浪费一毫秒！
                        
                    time.sleep(0.1)
                    wait_up -= 1
                # ==========================================

                print("🎯 重新锁定敌人！")
                env.controller.take_action(8) # 按下R3
            
                # 每 10 局保存一次大脑（权重）
                if episode % 10 == 0:
                    torch.save(model.state_dict(), f"sekiro_dqn_ep{episode}.pth")
                    print("💾 脑子已保存！")
                break

        if stop_training:
            break # 跳出外层循环，结束训练！

        # 每局结束，降低乱按的概率，让AI多用脑子
        if epsilon > EPSILON_END:
            epsilon *= EPSILON_DECAY

if __name__ == "__main__":
    train()