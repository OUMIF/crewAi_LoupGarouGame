import sys
import os
sys.path.append('/home/ubuntu/Jeu-du-loup-garou-python')

from loup_garou import Loup
from agent import create_agent, WerewolfAgent
import json
import time
from typing import Dict, List, Any
import threading
import queue

class GameController:
    """Controls the game flow and manages AI agents"""
    
    def __init__(self, player_names: List[str]):
        self.player_names = player_names
        self.game = Loup(player_names)
        self.agents = {}
        self.game_log = []
        self.current_phase = "setup"
        self.day_count = 0
        self.night_count = 0
        self.discussion_messages = []
        self.votes = {}
        self.game_over = False
        self.winner = None
        
        # Create agents based on assigned roles
        self._create_agents()
        
        # Set up werewolf pack coordination
        self._setup_werewolf_pack()
    
    def _create_agents(self):
        """Create AI agents for each player based on their assigned role"""
        roles = self.game.nom_role()
        for player_name in self.player_names:
            if player_name in roles and roles[player_name] != 'mj':
                role = roles[player_name]
                agent = create_agent(player_name, role)
                agent.known_info['players'] = [p for p in self.player_names if roles.get(p) != 'mj']
                self.agents[player_name] = agent
                
                self.log_event("setup", f"{player_name} assigned role: {role}")
    
    def _setup_werewolf_pack(self):
        """Set up coordination between werewolf agents"""
        werewolves = []
        for name, agent in self.agents.items():
            if isinstance(agent, WerewolfAgent):
                werewolves.append(name)
        
        for name, agent in self.agents.items():
            if isinstance(agent, WerewolfAgent):
                agent.set_pack_members(werewolves)
    
    def log_event(self, event_type: str, message: str, data: Dict[str, Any] = None):
        """Log a game event"""
        event = {
            'timestamp': time.time(),
            'type': event_type,
            'message': message,
            'data': data or {}
        }
        self.game_log.append(event)
        print(f"[{event_type.upper()}] {message}")
    
    def update_all_agents(self, event_type: str, event_data: Dict[str, Any]):
        """Update all agents with new game information"""
        for agent in self.agents.values():
            if agent.is_alive:
                agent.update_game_state(event_type, event_data)
    
    def run_game(self):
        """Run the complete game"""
        self.log_event("game_start", f"Game starting with {len(self.player_names)} players")
        
        # First night (special roles like Cupidon, Voleur)
        first_night_order = self.game.ordre_premiere_nuit()
        if first_night_order:
            self.log_event("phase", "First night begins")
            self._run_first_night(first_night_order)
        
        # Main game loop
        while not self.game_over:
            self.day_count += 1
            
            # Night phase
            self.night_count += 1
            self.current_phase = f"night_{self.night_count}"
            self.log_event("phase", f"Night {self.night_count} begins")
            self._run_night()
            
            # Check win condition
            if self._check_win_condition():
                break
            
            # Day phase
            self.current_phase = f"day_{self.day_count}"
            self.log_event("phase", f"Day {self.day_count} begins")
            self._run_day()
            
            # Check win condition
            if self._check_win_condition():
                break
        
        self.log_event("game_end", f"Game over! Winner: {self.winner}")
        return self.winner
    
    def _run_first_night(self, order: List[str]):
        """Run the first night with special roles"""
        for role in order:
            if role == 'voleur':
                self._handle_voleur()
            elif role == 'cupidon':
                self._handle_cupidon()
    
    def _run_night(self):
        """Run a regular night phase"""
        night_order = self.game.ordre_nuits()
        
        for role in night_order:
            if role == 'voyante':
                self._handle_voyante()
            elif role == 'loup':
                self._handle_werewolves()
            elif role == 'sorciere':
                self._handle_sorciere()
        
        # Process deaths
        death_message = self.game.tuer()
        if death_message:
            self.log_event("death", death_message)
            self._update_agent_deaths()
    
    def _run_day(self):
        """Run the day phase with discussion and voting"""
        # Announce night results
        alive_players = [name for name, agent in self.agents.items() if agent.is_alive]
        
        if not alive_players:
            return
        
        # Discussion phase
        self.log_event("discussion", "Day discussion begins")
        self._run_discussion(alive_players)
        
        # Voting phase
        self.log_event("voting", "Voting phase begins")
        self._run_voting(alive_players)
    
    def _run_discussion(self, alive_players: List[str], rounds: int = 3):
        """Run the discussion phase"""
        self.discussion_messages = []
        
        for round_num in range(rounds):
            self.log_event("discussion", f"Discussion round {round_num + 1}")
            
            for player_name in alive_players:
                if player_name in self.agents:
                    agent = self.agents[player_name]
                    if agent.is_alive:
                        try:
                            message = agent.make_day_discussion(self.discussion_messages)
                            full_message = f"{player_name}: {message}"
                            self.discussion_messages.append(full_message)
                            self.log_event("chat", full_message)
                            time.sleep(0.5)  # Small delay for readability
                        except Exception as e:
                            self.log_event("error", f"Error getting discussion from {player_name}: {e}")
    
    def _run_voting(self, alive_players: List[str]):
        """Run the voting phase"""
        self.votes = {}
        
        for player_name in alive_players:
            if player_name in self.agents:
                agent = self.agents[player_name]
                if agent.is_alive:
                    try:
                        vote = agent.make_vote_decision(alive_players, "Day phase elimination vote")
                        if vote in alive_players:
                            self.votes[player_name] = vote
                            self.log_event("vote", f"{player_name} votes for {vote}")
                        else:
                            # Random fallback
                            import random
                            vote = random.choice([p for p in alive_players if p != player_name])
                            self.votes[player_name] = vote
                            self.log_event("vote", f"{player_name} votes for {vote} (fallback)")
                    except Exception as e:
                        self.log_event("error", f"Error getting vote from {player_name}: {e}")
        
        # Count votes
        vote_counts = {}
        for voter, target in self.votes.items():
            vote_counts[target] = vote_counts.get(target, 0) + 1
        
        # Handle voting result
        max_votes = max(vote_counts.values()) if vote_counts else 0
        tied_players = [player for player, votes in vote_counts.items() if votes == max_votes]
        
        if len(tied_players) == 1:
            eliminated = tied_players[0]
            self.log_event("elimination", f"{eliminated} is eliminated by vote")
            self._eliminate_player(eliminated)
        else:
            # Handle tie (bouc emissaire or captain decides)
            self.log_event("tie", f"Vote tie between: {', '.join(tied_players)}")
            self._handle_vote_tie(tied_players)
    
    def _handle_werewolves(self):
        """Handle werewolf night action"""
        werewolves = [name for name, agent in self.agents.items() 
                     if isinstance(agent, WerewolfAgent) and agent.is_alive]
        
        if not werewolves:
            return
        
        # Get potential targets (non-werewolves)
        targets = [name for name, agent in self.agents.items() 
                  if agent.is_alive and not isinstance(agent, WerewolfAgent)]
        
        if not targets:
            return
        
        # Let werewolves coordinate (simplified - use first werewolf's decision)
        primary_wolf = self.agents[werewolves[0]]
        target = primary_wolf.make_night_action("eliminate", targets, "Choose a player to eliminate")
        
        if target:
            self.game._Loup__tue.append(target)
            self.log_event("werewolf_action", f"Werewolves target {target}")
    
    def _handle_voyante(self):
        """Handle seer night action"""
        seer_name = None
        for name, agent in self.agents.items():
            if agent.role == 'voyante' and agent.is_alive:
                seer_name = name
                break
        
        if not seer_name:
            return
        
        seer = self.agents[seer_name]
        targets = [name for name, agent in self.agents.items() 
                  if agent.is_alive and name != seer_name]
        
        if targets:
            target = seer.make_night_action("investigate", targets, "Choose a player to investigate")
            if target and target in self.game.nom_role():
                revealed_role = self.game.nom_role()[target]
                seer.record_vision(target, revealed_role)
                self.log_event("seer_action", f"Seer investigates {target} (role: {revealed_role})")
    
    def _handle_sorciere(self):
        """Handle witch night action"""
        witch_name = None
        for name, agent in self.agents.items():
            if agent.role == 'sorciere' and agent.is_alive:
                witch_name = name
                break
        
        if not witch_name:
            return
        
        witch = self.agents[witch_name]
        
        # Check if there's someone to save
        if self.game._Loup__tue and witch.has_healing_potion:
            victim = self.game._Loup__tue[-1]
            context = f"The werewolves targeted {victim}. Do you want to save them with your healing potion?"
            decision = witch.make_night_action("heal", [victim], context)
            
            if victim.lower() in decision.lower() and "yes" in decision.lower():
                self.game._Loup__tue.remove(victim)
                witch.use_potion('healing')
                self.log_event("witch_action", f"Witch saves {victim}")
        
        # Check if witch wants to poison someone
        if witch.has_poison_potion:
            targets = [name for name, agent in self.agents.items() 
                      if agent.is_alive and name != witch_name]
            context = "Do you want to use your poison potion on someone?"
            decision = witch.make_night_action("poison", targets, context)
            
            for target in targets:
                if target.lower() in decision.lower():
                    self.game._Loup__tue.append(target)
                    witch.use_potion('poison')
                    self.log_event("witch_action", f"Witch poisons {target}")
                    break
    
    def _handle_cupidon(self):
        """Handle cupid first night action"""
        cupid_name = None
        for name, agent in self.agents.items():
            if agent.role == 'cupidon' and agent.is_alive:
                cupid_name = name
                break
        
        if not cupid_name:
            return
        
        cupid = self.agents[cupid_name]
        targets = [name for name, agent in self.agents.items() 
                  if agent.is_alive and name != cupid_name]
        
        if len(targets) >= 2:
            # Simplified: let cupid choose two players
            decision = cupid.make_night_action("cupid", targets, "Choose two players to be lovers")
            # For simplicity, just pick first two mentioned or random
            import random
            lovers = random.sample(targets, 2)
            self.game._Loup__amoureux = tuple(lovers)
            self.log_event("cupid_action", f"Cupid makes {lovers[0]} and {lovers[1]} lovers")
    
    def _handle_voleur(self):
        """Handle thief first night action (simplified)"""
        # This is complex to implement properly, skipping for now
        pass
    
    def _eliminate_player(self, player_name: str):
        """Eliminate a player from the game"""
        if player_name in self.agents:
            self.agents[player_name].is_alive = False
            
            # Handle special death effects (hunter, lovers)
            role = self.agents[player_name].role
            if role == 'chasseur':
                self._handle_hunter_death(player_name)
            
            # Update all agents
            self.update_all_agents("player_death", {"player": player_name, "role": role})
    
    def _handle_hunter_death(self, hunter_name: str):
        """Handle hunter's final shot"""
        hunter = self.agents[hunter_name]
        targets = [name for name, agent in self.agents.items() 
                  if agent.is_alive and name != hunter_name]
        
        if targets:
            target = hunter.make_night_action("final_shot", targets, "You're dying! Choose someone to take with you")
            if target:
                self.log_event("hunter_action", f"Hunter {hunter_name} shoots {target}")
                self._eliminate_player(target)
    
    def _handle_vote_tie(self, tied_players: List[str]):
        """Handle voting ties"""
        # Check for scapegoat
        scapegoat = None
        for name, agent in self.agents.items():
            if agent.role == 'bouc_emissaire' and agent.is_alive:
                scapegoat = name
                break
        
        if scapegoat:
            self.log_event("scapegoat", f"Scapegoat {scapegoat} is eliminated due to tie")
            self._eliminate_player(scapegoat)
        else:
            # Random choice for simplicity
            import random
            eliminated = random.choice(tied_players)
            self.log_event("tie_resolution", f"{eliminated} eliminated by random choice")
            self._eliminate_player(eliminated)
    
    def _update_agent_deaths(self):
        """Update agent status based on game deaths"""
        for dead_player in self.game._Loup__tue:
            if dead_player in self.agents:
                self.agents[dead_player].is_alive = False
    
    def _check_win_condition(self):
        """Check if the game should end"""
        werewolves_alive = sum(1 for agent in self.agents.values() 
                              if isinstance(agent, WerewolfAgent) and agent.is_alive)
        villagers_alive = sum(1 for agent in self.agents.values() 
                             if not isinstance(agent, WerewolfAgent) and agent.is_alive)
        
        if werewolves_alive == 0:
            self.winner = "Villagers"
            self.game_over = True
            return True
        elif werewolves_alive >= villagers_alive:
            self.winner = "Werewolves"
            self.game_over = True
            return True
        
        return False
    
    def get_game_state(self):
        """Get current game state for frontend"""
        return {
            'phase': self.current_phase,
            'day_count': self.day_count,
            'night_count': self.night_count,
            'players': {
                name: {
                    'role': agent.role,
                    'is_alive': agent.is_alive
                } for name, agent in self.agents.items()
            },
            'discussion_messages': self.discussion_messages[-20:],  # Last 20 messages
            'votes': self.votes,
            'game_over': self.game_over,
            'winner': self.winner,
            'recent_events': self.game_log[-10:]  # Last 10 events
        }


if __name__ == "__main__":
    # Test the game controller
    player_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace"]
    controller = GameController(player_names)
    winner = controller.run_game()
    print(f"Game finished! Winner: {winner}")

