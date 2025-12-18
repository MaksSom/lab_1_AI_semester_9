import gymnasium as gym
from stable_baselines3 import PPO, A2C, DQN, SAC
from stable_baselines3.common.vec_env import SubprocVecEnv
from stable_baselines3.common.monitor import Monitor
from training_enviroment import CarAIEnv 
import os

# Create directories to save models and logs
models_dir = "models/comparison"
log_dir = "logs"

if not os.path.exists(models_dir):
    os.makedirs(models_dir)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

def make_env(discrete):
    """
    Utility function for multiprocess env.
    :param discrete: Boolean, True for DQN, False for PPO/SAC/A2C
    """
    def _init():
        env = CarAIEnv(render_mode=False, discrete=discrete)
        env = Monitor(env)
        return env
    return _init

def train_all():

    # SAC Optimized Settings
    sac_hyperparams = dict(
        policy_kwargs=dict(net_arch=[64, 64]), # Small brain (Fast!)
        train_freq=(4, "step"),                # Update only every 4 frames
        gradient_steps=1                       # One math step per update
    )

    a2c_hyperparams = dict(
    learning_rate=3e-4,         # Lower than default
    n_steps=256,                # Larger rollout buffer
    gae_lambda=0.95,            # Enable GAE smoothing
    ent_coef=0.05,              # More exploration
    vf_coef=0.25,               # Lower value function weight
    normalize_advantage=True     # Stabilize training
    )


    # 1. Define the contenders
    # Format: ("AlgoName", Class, run_discrete, num_cpus, kwargs)
    algorithms = [
        # ADDED {} at the end of these three lines so they match the format!
        ("DQN_Weak_200k", DQN, True, 4, {}),      
        #("A2C_Medium_200k", A2C, False, 12, a2c_hyperparams),
        ("PPO_Strong_200k", PPO, False, 12, {}),
        
        # SAC has the custom params
        ("SAC_Stronger_200k", SAC, False, 4, sac_hyperparams) 
    ]

    TIMESTEPS = 200_000

    # Now the loop works because every item has exactly 5 elements
    for name, AlgoClass, is_discrete, cpu_count, kwargs in algorithms:
        print(f"\n{'='*30}")
        print(f"STARTING: {name}")
        
        env = SubprocVecEnv([make_env(is_discrete) for i in range(cpu_count)])
        
        # We unpack **kwargs here. 
        # For PPO, it unpacks {}, which does nothing (Default settings).
        # For SAC, it unpacks your optimization settings.
        model = AlgoClass("MlpPolicy", env, verbose=1, tensorboard_log=log_dir, **kwargs)

        try:
            model.learn(total_timesteps=TIMESTEPS, tb_log_name=name)
            model.save(f"{models_dir}/{name}")
        except Exception as e:
            print(f"FAILED {name}: {e}")
        
        env.close()
        del model

if __name__ == '__main__':
    train_all()