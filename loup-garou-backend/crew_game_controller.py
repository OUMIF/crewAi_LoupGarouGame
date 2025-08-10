from crew_agents import LoupGarouCrewAI
from typing import Dict, List, Any
import json
import time

class CrewGameController:
    """Main game controller using CrewAI for multi-agent coordination"""
    
    def __init__(self, player_names: List[str], openai_api_key: str = None):
        # OpenRouter API key is now handled in crew_agents.py
        self.crew_game = LoupGarouCrewAI(player_names)
        self.game_history = []
        self.current_phase = 'setup'
        
    def start_new_game(self) -> Dict[str, Any]:
        """Initialize and start a new game"""
        print("🎮 Starting new Loup-Garou game with CrewAI...")
        
        # Run setup phase
        setup_result = self.crew_game.run_game_phase('setup')
        self.game_history.append(setup_result)
        
        # Assign roles based on player count
        roles = self._assign_roles_by_count(len(self.crew_game.player_names))
        self.crew_game.assign_roles(roles)
        
        print(f"✅ Game setup complete! Roles assigned: {roles}")
        
        return {
            'status': 'game_started',
            'setup_result': setup_result,
            'roles': roles,
            'next_phase': 'first_night'
        }
    
    def _assign_roles_by_count(self, player_count: int) -> Dict[str, str]:
        """Assign roles based on the original game logic"""
        # Original role distribution logic
        role_distributions = {
            7: {'loup': 2, 'villageois': 3, 'voyante': 1, 'sorciere': 1},
            8: {'loup': 2, 'villageois': 3, 'voyante': 1, 'sorciere': 1, 'cupidon': 1},
            9: {'loup': 2, 'villageois': 4, 'voyante': 1, 'sorciere': 1, 'cupidon': 1},
            10: {'loup': 2, 'villageois': 4, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1},
            11: {'loup': 2, 'villageois': 5, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1},
            12: {'loup': 3, 'villageois': 5, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1},
            13: {'loup': 3, 'villageois': 6, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1},
            14: {'loup': 3, 'villageois': 6, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1},
            15: {'loup': 3, 'villageois': 7, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1},
            16: {'loup': 3, 'villageois': 8, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1},
            17: {'loup': 4, 'villageois': 8, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1},
            18: {'loup': 4, 'villageois': 9, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1},
            19: {'loup': 4, 'villageois': 9, 'voyante': 1, 'sorciere': 1, 'cupidon': 1, 'chasseur': 1, 'bouc_emissaire': 1, 'loup_garou_ancien': 1}
        }
        
        if player_count not in role_distributions:
            # Default distribution for other counts
            werewolves = max(2, player_count // 4)
            villagers = player_count - werewolves - 2  # -2 for basic special roles
            return {
                'loup': werewolves,
                'villageois': villagers,
                'voyante': 1,
                'sorciere': 1
            }
        
        # Create role list
        roles = {}
        player_names = self.crew_game.player_names.copy()
        
        for role, count in role_distributions[player_count].items():
            for _ in range(count):
                if player_names:
                    player_name = player_names.pop(0)
                    roles[player_name] = role
        
        return roles
    
    def run_first_night(self) -> Dict[str, Any]:
        """Run the first night phase"""
        print("🌙 Running first night phase...")
        
        first_night_result = self.crew_game.run_game_phase('first_night')
        self.game_history.append(first_night_result)
        self.current_phase = 'first_night'
        
        print("✅ First night complete!")
        return first_night_result
    
    def run_night_phase(self) -> Dict[str, Any]:
        """Run a regular night phase"""
        print("🌙 Running night phase...")
        
        # Update night count
        self.crew_game.game_state['night_count'] += 1
        
        night_result = self.crew_game.run_game_phase('night')
        self.game_history.append(night_result)
        self.current_phase = 'night'
        
        print("✅ Night phase complete!")
        return night_result
    
    def run_day_phase(self) -> Dict[str, Any]:
        """Run the day discussion phase"""
        print("☀️ Running day discussion phase...")
        
        # Update day count
        self.crew_game.game_state['day_count'] += 1
        
        day_result = self.crew_game.run_game_phase('day')
        self.game_history.append(day_result)
        self.current_phase = 'day'
        
        print("✅ Day discussion complete!")
        return day_result
    
    def run_voting_phase(self) -> Dict[str, Any]:
        """Run the voting and elimination phase"""
        print("🗳️ Running voting phase...")
        
        voting_result = self.crew_game.run_game_phase('voting')
        self.game_history.append(voting_result)
        self.current_phase = 'voting'
        
        # Process elimination
        self._process_elimination(voting_result)
        
        print("✅ Voting phase complete!")
        return voting_result
    
    def _process_elimination(self, voting_result: Dict[str, Any]):
        """Process the voting results and eliminate players"""
        # Get the player with most votes
        vote_counts = {}
        for voter, target in self.crew_game.game_state['votes'].items():
            vote_counts[target] = vote_counts.get(target, 0) + 1
        
        if vote_counts:
            # Find player with most votes
            eliminated_player = max(vote_counts, key=vote_counts.get)
            max_votes = vote_counts[eliminated_player]
            
            # Check for ties
            tied_players = [player for player, votes in vote_counts.items() if votes == max_votes]
            
            if len(tied_players) > 1:
                # Handle tie - eliminate scapegoat if exists, otherwise random choice
                scapegoat = None
                for player_name, player in self.crew_game.game_state['players'].items():
                    if player['role'] == 'bouc_emissaire' and player['is_alive']:
                        scapegoat = player_name
                        break
                
                if scapegoat:
                    eliminated_player = scapegoat
                    print(f"🤝 Tie detected! Scapegoat {scapegoat} is eliminated.")
                else:
                    eliminated_player = tied_players[0]
                    print(f"🤝 Tie detected! {eliminated_player} is randomly eliminated.")
            else:
                print(f"🗳️ {eliminated_player} is eliminated with {max_votes} votes.")
            
            # Mark player as dead
            if eliminated_player in self.crew_game.game_state['players']:
                self.crew_game.game_state['players'][eliminated_player]['is_alive'] = False
                
                # Check for hunter's revenge
                if self.crew_game.game_state['players'][eliminated_player]['role'] == 'chasseur':
                    self._handle_hunter_revenge(eliminated_player)
            
            # Clear votes for next round
            self.crew_game.game_state['votes'] = {}
            
            # Add to recent events
            self.crew_game.game_state['recent_events'].append({
                'type': 'elimination',
                'player': eliminated_player,
                'phase': 'voting',
                'day': self.crew_game.game_state['day_count']
            })
    
    def _handle_hunter_revenge(self, hunter_name: str):
        """Handle hunter's revenge ability"""
        print(f"🏹 Hunter {hunter_name} can take revenge! Choosing target...")
        
        # Create hunter revenge task
        hunter_agent = self.crew_game.agents[hunter_name]
        revenge_task = self.crew_game._create_task(
            description=f"""As the Hunter, you have been eliminated and can take revenge.
            Choose one player to eliminate with you.
            Available targets: {[name for name, player in self.crew_game.game_state['players'].items() if player['is_alive'] and name != hunter_name]}
            
            Consider who would be most beneficial to eliminate for your team.""",
            agent=hunter_agent,
            expected_output="The name of the player you want to eliminate with you"
        )
        
        # Run hunter revenge
        crew = self.crew_game._create_crew([hunter_agent], [revenge_task])
        revenge_result = crew.kickoff()
        
        if revenge_result and hasattr(revenge_result[0], 'output'):
            revenge_target = revenge_result[0].output.strip()
            if revenge_target in self.crew_game.game_state['players']:
                self.crew_game.game_state['players'][revenge_target]['is_alive'] = False
                print(f"🏹 Hunter {hunter_name} eliminates {revenge_target}!")
                
                # Add to recent events
                self.crew_game.game_state['recent_events'].append({
                    'type': 'hunter_revenge',
                    'hunter': hunter_name,
                    'target': revenge_target,
                    'phase': 'voting',
                    'day': self.crew_game.game_state['day_count']
                })
    
    def check_game_over(self) -> Dict[str, Any]:
        """Check if the game is over and determine winner"""
        alive_players = {name: player for name, player in self.crew_game.game_state['players'].items() if player['is_alive']}
        
        # Count alive players by role
        werewolves_alive = sum(1 for player in alive_players.values() if player['role'] == 'loup')
        villagers_alive = sum(1 for player in alive_players.values() if player['role'] != 'loup')
        
        game_over = False
        winner = None
        
        if werewolves_alive == 0:
            game_over = True
            winner = 'villageois'
            print("🏆 Village wins! All werewolves eliminated!")
        elif werewolves_alive >= villagers_alive:
            game_over = True
            winner = 'loup'
            print("🏆 Werewolves win! They outnumber the villagers!")
        
        if game_over:
            self.crew_game.game_state['game_over'] = True
            self.crew_game.game_state['winner'] = winner
            
            # Add game over event
            self.crew_game.game_state['recent_events'].append({
                'type': 'game_over',
                'winner': winner,
                'final_state': {
                    'werewolves_alive': werewolves_alive,
                    'villagers_alive': villagers_alive,
                    'total_alive': len(alive_players)
                }
            })
        
        return {
            'game_over': game_over,
            'winner': winner,
            'alive_counts': {
                'werewolves': werewolves_alive,
                'villagers': villagers_alive,
                'total': len(alive_players)
            }
        }
    
    def run_full_game_cycle(self) -> Dict[str, Any]:
        """Run a complete day/night cycle"""
        print("🔄 Running full game cycle...")
        
        # Night phase
        night_result = self.run_night_phase()
        
        # Check for game over after night
        game_over_check = self.check_game_over()
        if game_over_check['game_over']:
            return {
                'cycle_complete': True,
                'game_over': True,
                'winner': game_over_check['winner'],
                'night_result': night_result
            }
        
        # Day phase
        day_result = self.run_day_phase()
        
        # Voting phase
        voting_result = self.run_voting_phase()
        
        # Check for game over after voting
        game_over_check = self.check_game_over()
        
        return {
            'cycle_complete': True,
            'game_over': game_over_check['game_over'],
            'winner': game_over_check['winner'],
            'night_result': night_result,
            'day_result': day_result,
            'voting_result': voting_result
        }
    
    def get_game_status(self) -> Dict[str, Any]:
        """Get comprehensive game status"""
        return {
            'current_phase': self.current_phase,
            'game_state': self.crew_game.get_game_state(),
            'game_over': self.crew_game.game_state['game_over'],
            'winner': self.crew_game.game_state['winner'],
            'day_count': self.crew_game.game_state['day_count'],
            'night_count': self.crew_game.game_state['night_count'],
            'alive_players': {name: player for name, player in self.crew_game.game_state['players'].items() if player['is_alive']},
            'recent_events': self.crew_game.game_state['recent_events'][-5:],  # Last 5 events
            'game_history': [phase['phase'] for phase in self.game_history]
        }
    
    def save_game_state(self, filename: str = None):
        """Save current game state to file"""
        if not filename:
            timestamp = int(time.time())
            filename = f"game_state_{timestamp}.json"
        
        game_data = {
            'timestamp': time.time(),
            'game_status': self.get_game_status(),
            'full_game_state': self.crew_game.game_state,
            'game_history': self.game_history
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(game_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Game state saved to {filename}")
        return filename

# Example usage and testing
if __name__ == "__main__":
    # Test the CrewAI game controller
    player_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace"]
    
    print("🎮 Testing CrewAI Loup-Garou Game Controller")
    print("=" * 50)
    
    # Initialize game
    controller = CrewGameController(player_names)
    
    # Start game
    start_result = controller.start_new_game()
    print(f"Game started: {start_result}")
    
    # Run first night
    first_night = controller.run_first_night()
    print(f"First night: {first_night}")
    
    # Run a few cycles
    for cycle in range(3):
        print(f"\n🔄 Running cycle {cycle + 1}")
        cycle_result = controller.run_full_game_cycle()
        print(f"Cycle {cycle + 1} result: {cycle_result}")
        
        if cycle_result['game_over']:
            print(f"🎉 Game Over! Winner: {cycle_result['winner']}")
            break
    
    # Get final status
    final_status = controller.get_game_status()
    print(f"\n📊 Final game status: {final_status}")
    
    # Save game state
    controller.save_game_state("test_game.json")
