import gymnasium as gym
from stable_baselines3 import PPO, DQN, A2C, SAC
from training_enviroment import CarAIEnv
import time
import os


def enjoy():
    # Uncomment the pair you want to watch:
    
    # 1. The Weak One (DQN)
    #algo_name = "DQN_Weak_1M"; AlgoClass = DQN; is_discrete = True
    
    # 2. The Medium One (A2C)
    #algo_name = "A2C_Medium_1M"; AlgoClass = A2C; is_discrete = False
    
    # 3. The Strong One (PPO) - LIKELY THE BEST
    #algo_name = "PPO_Strong_1M"; AlgoClass = PPO; is_discrete = False
    
    # 4. The Rival (SAC)
    algo_name = "SAC_Stronger_1M_v2"; AlgoClass = SAC; is_discrete = False  # Needs deterministic=False

    # ---------------------

    model_path = f"models/comparison/{algo_name}.zip"
    
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return

    print(f"--- WATCHING {algo_name} ---")
    
    # Load the environment in RENDER mode
    env = CarAIEnv(render_mode=True, discrete=is_discrete)

    # Load the trained brain
    model = AlgoClass.load(model_path, env=env)

    episodes = 5
    for ep in range(episodes):
        obs, _ = env.reset()
        done = False
        score = 0
        
        while not done:
            #deterministic=True means no randomness
            action, _ = model.predict(obs, deterministic=False)
            
            obs, reward, done, truncated, info = env.step(action)
            score += reward
            
            time.sleep(0.01)

        print(f"Episode {ep + 1}: Score = {score:.2f}")

    env.close()

if __name__ == "__main__":
    enjoy()