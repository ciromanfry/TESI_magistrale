import logging
import os
import matplotlib.pyplot as plt
import numpy as np

# Importazioni Keras e RL
from keras.models import Model
from keras.layers import Input, Flatten, Dense
from keras.optimizers import Adam
from rl.agents.dqn import DQNAgent
from rl.policy import BoltzmannQPolicy
from rl.memory import SequentialMemory

# Import dai tuoi file locali
from env.cant_stop_multiplayer import CantStopMultiplayer
from agents.interleaved import InterleavedAgent

# Configurazione Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_simulation():
    n_players = 4
    
    # Inizializzazione Ambiente
    env = CantStopMultiplayer(n_players)
    nb_actions = env.action_space.n
    nb_obs = env.observation_space.n

    # Definizione Architettura Rete Neurale
    input_layer = Input(shape=(1, nb_obs,))
    x = Flatten()(input_layer)
    x = Dense(50, activation='relu')(x)
    output_layer = Dense(nb_actions, activation='linear')(x)
    model = Model(inputs=input_layer, outputs=output_layer)

    # Configurazione Agente DQN
    memory = SequentialMemory(limit=1000000, window_length=1)
    policy = BoltzmannQPolicy()
    dqn = DQNAgent(model=model, nb_actions=nb_actions, policy=policy, memory=memory,
                   nb_steps_warmup=5000, gamma=.99, target_model_update=5000)

    # Inizializzazione Agente Multiplayer (Interleaved)
    agent = InterleavedAgent([dqn] * n_players)

    # Compilazione (usando learning_rate invece di lr per compatibilità)
    agent.compile([Adam(learning_rate=1e-3)] * n_players, metrics=[])

    # Caricamento Pesi
    weights_path = 'weights/cant_stop_multiplayer_{}.h5f'.format(n_players)
    
    # Verifica se i file dei pesi esistono prima di caricare
    # Nota: InterleavedAgent cerca file come nome_0.h5f, nome_1.h5f, ecc.
    base_check = weights_path.replace('.h5f', '0.h5f')
    if os.path.exists(base_check):
        agent.load_weights(weights_path)
        print(f"✅ Pesi caricati correttamente da: {weights_path}")
    else:
        print(f"⚠️ Attenzione: File dei pesi non trovato ({base_check}).")
        print("L'agente giocherà con mosse casuali.")

    # Avvio Test con Visualizzazione
    print("🚀 Avvio della simulazione grafica...")
    
    # agent.test aprirà la finestra tramite env.render()
    agent.test(env, nb_episodes=2, visualize=True)

    # Mantiene la finestra aperta alla fine della partita
    print("Simulazione terminata. Chiudi la finestra del grafico per uscire.")
    plt.show(block=True)

if __name__ == "__main__":
    run_simulation()