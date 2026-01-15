import numpy as np
import matplotlib.pyplot as plt

# --- CLASSE VISUALIZZAZIONE ---
class PlotsViewer():
    def __init__(self, limits, n_players):
        self.n_players = n_players
        self.fig = plt.figure(figsize=(8, 5))
        self.board_ax = self.fig.add_subplot(111)
        plt.ion() 

        self.x = np.arange(2, 13, 1)
        self.lim = [limits[x] for x in self.x]
        self.colours = ['red', 'blue', 'green', 'purple']
        self.fig.show()

    def render_graphics(self, board, current_choices, phase, current_player, blocked):
        self.board_ax.clear()
        
        # Disegna i traguardi (se la colonna è chiusa diventa grigia)
        for i, x_val in enumerate(self.x):
            color = 'lightgrey' if x_val in blocked else 'green'
            self.board_ax.plot(x_val, self.lim[i], marker='o', color=color, markersize=10)

        # Disegna le posizioni consolidate dei giocatori
        for player in range(self.n_players):
            y_pos = [board[x][player] for x in self.x]
            self.board_ax.plot(self.x, y_pos, marker='o', linestyle='None',
                               label=f'Giocatore {player}', color=self.colours[player], alpha=0.6)

        # Disegna la proiezione (i marker bianchi temporanei)
        y_projected = []
        for x, limit in zip(self.x, self.lim):
            avanzamento = current_choices.count(x)
            y_projected.append(min(board[x][current_player] + avanzamento, limit))
        
        self.board_ax.plot(self.x, y_projected, marker='x', linestyle='None',
                           label='Marker Turno', color='black', markersize=12, markeredgewidth=2)

        self.board_ax.set_ylim([0, 14])
        self.board_ax.set_xticks(self.x)
        self.board_ax.set_yticks(np.arange(0, 14, 1))
        self.board_ax.grid(True, linestyle='--', alpha=0.3)
        
        titolo = f"GIOCATORE {current_player} | "
        titolo += "SCELTA DADI" if phase == 1 else "STOP (0) o CONTINUA (1)?"
        self.board_ax.set_title(titolo)
        self.board_ax.legend(loc='upper right', fontsize='small')
        self.fig.canvas.draw()
        plt.pause(0.1)

# --- CLASSE LOGICA DI GIOCO ---
class CantStopGame():
    def __init__(self, n_players):
        self.n_players = n_players
        # Estensione colonne standard
        self.limits = {i: 13 - 2 * abs(7 - i) for i in range(2, 13)}
        self.viewer = None
        self.reset()

    def reset(self):
        self.current_player = 0
        self.board = {i: [0] * self.n_players for i in range(2, 13)}
        self.blocked_states = []
        self.n_complete_columns = [0] * self.n_players
        self.current_choices = []
        self.phase = 1 
        self.roll_dice()
        return self.get_state()

    def get_state(self):
        return [self.current_player, self.phase, self.roll, self.current_choices, self.individual_dice]

    def roll_dice(self):
        self.individual_dice = np.random.randint(1, 7, 4).tolist()
        d = self.individual_dice
        self.roll = [d[0]+d[1], d[2]+d[3], d[0]+d[2], d[1]+d[3], d[0]+d[3], d[1]+d[2]]

    def is_move_legal(self, r, temp_choices):
        if r in self.blocked_states: return False
        avanzamento = temp_choices.count(r)
        if self.board[r][self.current_player] + avanzamento >= self.limits[r]: return False
        if r in temp_choices: return True
        if len(set(temp_choices)) < 3: return True
        return False

    def play_step(self, action, selected_dice=None):
        done = False
        if self.phase == 0:
            if action == 0: # STOP
                for c in set(self.current_choices):
                    count = self.current_choices.count(c)
                    self.board[c][self.current_player] += count
                    if self.board[c][self.current_player] >= self.limits[c]:
                        self.blocked_states.append(c)
                        self.n_complete_columns[self.current_player] += 1
                        # Rimuovi altri giocatori dalla colonna chiusa
                        for p in range(self.n_players):
                            if p != self.current_player: self.board[c][p] = 0
                
                if self.n_complete_columns[self.current_player] >= 3:
                    done = True
                else:
                    self.current_choices = []
                    self.current_player = (self.current_player + 1) % self.n_players
                    self.phase = 1
                    self.roll_dice()
            else: # CONTINUA
                self.phase = 1
                self.roll_dice()
                # Verifica sballo
                any_legal = False
                for i in range(0, 6, 2):
                    if self.is_move_legal(self.roll[i], self.current_choices) or \
                       self.is_move_legal(self.roll[i+1], list(self.current_choices) + [self.roll[i]]):
                        any_legal = True
                if not any_legal:
                    print(f"\n>>> SBALLATO! Dadi: {self.individual_dice}")
                    self.current_choices = []
                    self.current_player = (self.current_player + 1) % self.n_players
                    self.phase = 1
                    self.roll_dice()
        elif self.phase == 1 and selected_dice is not None:
            self.current_choices.extend(selected_dice)
            self.phase = 0
        return self.get_state(), done

    def display(self):
        if self.viewer is None:
            self.viewer = PlotsViewer(self.limits, self.n_players)
        self.viewer.render_graphics(self.board, self.current_choices, self.phase, self.current_player, self.blocked_states)

# --- MAIN ---
def main():
    game = CantStopGame(n_players=2)
    print("--- CAN'T STOP AVVIATO ---")
    
    while True:
        game.display()
        curr_p, phase, rolls, current_choices, ind_dice = game.get_state()
        
        if phase == 1:
            print(f"\nGIOCATORE {curr_p} | Marker attivi: {list(set(current_choices))}")
            print(f"Lancio: {ind_dice}")
            print(f"Coppie: [1]:({rolls[0]},{rolls[1]}) | [2]:({rolls[2]},{rolls[3]}) | [3]:({rolls[4]},{rolls[5]})")
            
            try:
                scelta = int(input("Scegli coppia (1, 2, 3): "))
                if scelta not in [1, 2, 3]: raise ValueError
                idx = (scelta - 1) * 2
                coppia = [rolls[idx], rolls[idx+1]]
                
                # Calcolo dadi legali
                legali = []
                temp = list(current_choices)
                if game.is_move_legal(coppia[0], temp):
                    legali.append(coppia[0])
                temp_2 = temp + ([coppia[0]] if coppia[0] in legali else [])
                if game.is_move_legal(coppia[1], temp_2):
                    legali.append(coppia[1])

                if not legali:
                    print("MOSSA NON VALIDA! Riprova."); continue

                final_selection = legali
                
                # LOGICA RICHIESTA: Se hai 2 pedine e la coppia offre 2 nuove colonne
                pedine_usate = len(set(current_choices))
                nuovi_dadi = [d for d in legali if d not in current_choices]
                
                if pedine_usate == 2 and len(set(nuovi_dadi)) == 2:
                    print(f"\nHai solo un marker rimasto! Quale colonna vuoi aprire?")
                    print(f"1) Solo {legali[0]} | 2) Solo {legali[1]}")
                    dec = int(input("Scegli (1 o 2): "))
                    final_selection = [legali[0]] if dec == 1 else [legali[1]]
                
                game.play_step(None, selected_dice=final_selection)
            except:
                print("Input non valido."); continue
        else:
            try:
                azione = int(input("\n0: STOP | 1: LANCIA ANCORA: "))
                _, done = game.play_step(azione)
                if done:
                    print(f"\n*** IL GIOCATORE {curr_p} VINCE LA PARTITA! ***")
                    plt.ioff()
                    plt.show()
                    break
            except: continue

if __name__ == "__main__":
    main()