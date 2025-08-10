from crewai import Agent, Task, Crew, Process, LLM
from typing import Dict, List, Any
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LoupGarouCrewAI:
    """CrewAI-based implementation of Loup-Garou game with Ollama local LLM"""
    
    def __init__(self, player_names: List[str]):
        self.player_names = player_names
        self.game_state = {
            'phase': 'setup',
            'day_count': 0,
            'night_count': 0,
            'players': {},
            'discussion_messages': [],
            'votes': {},
            'game_over': False,
            'winner': None,
            'recent_events': [],
            'quick_mode': True  
        }
        
        # 🚀 Configuration Ollama - Local et gratuit!
        ollama_model = os.getenv('OLLAMA_MODEL', 'llama3.1:8b')  # Modèle par défaut
        ollama_base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        
        print(f"🦙 Utilisation d'Ollama: {ollama_model} sur {ollama_base_url}")
        
        # Configuration LLM pour Ollama
        self.llm = LLM(
            model=f"ollama/{ollama_model}",
            base_url=ollama_base_url,
            temperature=0.7,
            # Pas d'API key nécessaire pour Ollama local
        )
        
        # Create agents
        self.agents = {}
        self.crew = None
        self._create_agents()
    
    def _create_agents(self):
        """Create all game agents using CrewAI avec Ollama"""
        
        # 1. Game Manager (Narrator) - Orchestrates the entire game
        self.game_manager = Agent(
            role="Game Master and Narrator",
            goal="Orchestrate the Loup-Garou game efficiently with Ollama",
            backstory="""You are the Game Master of a Loup-Garou (Werewolf) game. 
            You have complete knowledge of all players' roles and must guide the game 
            through its phases while maintaining suspense. Keep responses concise and engaging.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm,
            max_iter=2,  # Limiter les itérations pour la performance
            memory=False  # Désactiver la mémoire pour économiser les ressources
        )
        
        # 2. Player Agents - Each player gets their own agent
        for player_name in self.player_names:
            # Create base player agent
            player_agent = Agent(
                role=f"Player: {player_name}",
                goal="Play strategically to win with concise actions",
                backstory=f"""You are {player_name}, playing Loup-Garou strategically. 
                Make quick, smart decisions. Keep responses brief and focused.""",
                verbose=False,
                allow_delegation=False,
                llm=self.llm,
                max_iter=1,  # Une seule itération pour les joueurs
                memory=False
            )
            self.agents[player_name] = player_agent
    
    def assign_roles(self, roles: Dict[str, str]):
        """Assign roles to players and update their backstories"""
        for player_name, role in roles.items():
            if player_name in self.agents:
                role_backstory = self._get_role_backstory(role)
                self.agents[player_name].backstory = f"""You are {player_name}, playing as a {role} in Loup-Garou.

{role_backstory}

Be strategic, concise, and stay in character."""
                
                # 🚨 FIX: Ne pas stocker l'agent dans game_state pour éviter les erreurs JSON
                self.game_state['players'][player_name] = {
                    'role': role,
                    'is_alive': True
                    # Pas d'agent ici pour la sérialisation JSON
                }
    
    def _get_role_backstory(self, role: str) -> str:
        """Get role-specific backstory - versions courtes pour Ollama"""
        role_backstories = {
            'loup': """WEREWOLF: Eliminate villagers at night. Blend in during day discussions. Coordinate with other werewolves.""",
            
            'villageois': """VILLAGER: Find and eliminate werewolves through discussion and voting. No special night abilities.""",
            
            'voyante': """SEER: Investigate one player each night to learn their role. Use info strategically. Don't reveal yourself too early.""",
            
            'sorciere': """WITCH: You have one healing potion and one poison potion. Use each once strategically to help your team.""",
            
            'chasseur': """HUNTER: If eliminated, you can take one player with you. Choose your final target carefully.""",
            
            'cupidon': """CUPID: On first night, choose two players as lovers. If one dies, the other dies too.""",
            
            'bouc_emissaire': """SCAPEGOAT: You die instead of others in voting ties. Try to prevent ties through influence."""
        }
        return role_backstories.get(role, "Special role player with unique abilities.")
    
    def run_game_phase(self, phase: str, context: str = "") -> Dict[str, Any]:
        """Run a specific game phase using Ollama"""
        
        if phase == "setup":
            return self._run_setup_phase()
        elif phase == "first_night":
            return self._run_first_night_phase()
        elif phase == "night":
            return self._run_night_phase()
        elif phase == "day":
            return self._run_day_phase()
        elif phase == "voting":
            return self._run_voting_phase()
        else:
            raise ValueError(f"Unknown phase: {phase}")
    
    def _run_setup_phase(self) -> Dict[str, Any]:
        """Run the game setup phase avec Ollama"""
        setup_task = Task(
            description="""Setup Loup-Garou game quickly:
            1. Welcome players
            2. Brief rules explanation  
            3. Announce role assignments
            4. Prepare first night
            Keep it concise and engaging.""",
            agent=self.game_manager,
            expected_output="Brief, engaging setup summary in 2-3 sentences"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[setup_task],
            process=Process.sequential,
            verbose=False  # Moins de logs pour la performance
        )
        
        try:
            result = crew.kickoff()
            return {
                'phase': 'setup',
                'result': str(result),
                'status': 'completed'
            }
        except Exception as e:
            print(f"⚠️ Erreur Ollama setup: {e}")
            return {
                'phase': 'setup',
                'result': f"🦙 Game setup completed with {len(self.player_names)} players using Ollama!",
                'status': 'completed'
            }
    
    def _run_first_night_phase(self) -> Dict[str, Any]:
        """Run the first night phase avec Ollama"""
        first_night_task = Task(
            description="""Execute first night briefly:
            1. Announce first night
            2. Handle Cupid action (choose lovers)
            3. Werewolf pack coordination
            4. Prepare regular gameplay
            Keep it short and atmospheric.""",
            agent=self.game_manager,
            expected_output="Concise first night summary in 2-3 sentences"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[first_night_task],
            process=Process.sequential,
            verbose=False
        )
        
        try:
            result = crew.kickoff()
            return {
                'phase': 'first_night',
                'result': str(result),
                'status': 'completed'
            }
        except Exception as e:
            print(f"⚠️ Erreur Ollama first night: {e}")
            return {
                'phase': 'first_night',
                'result': "🌙 The first night passes quietly as roles are revealed and alliances form.",
                'status': 'completed'
            }
    
    def _run_night_phase(self) -> Dict[str, Any]:
        """Run a regular night phase avec Ollama - Version simplifiée"""
        
        # 🚀 Version simplifiée pour éviter trop d'appels Ollama
        night_coordination_task = Task(
            description=f"""Coordinate night phase efficiently:
            Game state: Day {self.game_state['day_count']}, Night {self.game_state['night_count'] + 1}
            Alive players: {len([p for p in self.game_state['players'].values() if p['is_alive']])}
            
            Process night actions:
            1. Seer investigations
            2. Werewolf eliminations  
            3. Witch potions
            4. Announce results briefly
            
            Keep it atmospheric but concise.""",
            agent=self.game_manager,
            expected_output="Brief night phase summary with key actions and results"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[night_coordination_task],
            process=Process.sequential,
            verbose=False
        )
        
        try:
            result = crew.kickoff()
            self.game_state['night_count'] += 1
            return {
                'phase': 'night',
                'result': str(result),
                'status': 'completed'
            }
        except Exception as e:
            print(f"⚠️ Erreur Ollama night: {e}")
            self.game_state['night_count'] += 1
            return {
                'phase': 'night',
                'result': f"🌙 Night {self.game_state['night_count']} passes with mysterious activities in the shadows.",
                'status': 'completed'
            }
    
    def _run_day_phase(self) -> Dict[str, Any]:
        """Run the day discussion phase avec Ollama - Version allégée"""
        
        alive_players = [name for name, player in self.game_state['players'].items() if player['is_alive']]
        
        # 🚀 Un seul appel pour toute la discussion de jour
        discussion_task = Task(
            description=f"""Facilitate day discussion efficiently:
            Alive players: {alive_players}
            Recent events: {self.game_state['recent_events'][-3:] if self.game_state['recent_events'] else 'None'}
            
            Generate a brief but engaging day discussion summary:
            - Key accusations and defenses
            - Suspicious behaviors noted
            - Alliance formations
            - Tension in the village
            
            Keep it dramatic but concise.""",
            agent=self.game_manager,
            expected_output="Engaging day discussion summary in 3-4 sentences"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[discussion_task],
            process=Process.sequential,
            verbose=False
        )
        
        try:
            result = crew.kickoff()
            self.game_state['day_count'] += 1
            
            # Ajouter à l'historique des discussions
            discussion_summary = str(result)
            self.game_state['discussion_messages'].append(discussion_summary)
            
            return {
                'phase': 'day',
                'result': discussion_summary,
                'status': 'completed'
            }
        except Exception as e:
            print(f"⚠️ Erreur Ollama day: {e}")
            self.game_state['day_count'] += 1
            fallback_discussion = f"☀️ Day {self.game_state['day_count']}: The village gathers, tensions rise, and accusations fly."
            self.game_state['discussion_messages'].append(fallback_discussion)
            return {
                'phase': 'day',
                'result': fallback_discussion,
                'status': 'completed'
            }
    
    def _run_voting_phase(self) -> Dict[str, Any]:
        """Run the voting phase avec Ollama - Version simplifiée"""
        
        alive_players = [name for name, player in self.game_state['players'].items() if player['is_alive']]
        
        if len(alive_players) <= 1:
            return {
                'phase': 'voting',
                'result': "Not enough players to vote",
                'status': 'completed'
            }
        
        # 🚀 Un seul appel pour tout le processus de vote
        vote_processing_task = Task(
            description=f"""Process village voting efficiently:
            Alive players: {alive_players}
            Player roles (hidden): {[(name, player['role']) for name, player in self.game_state['players'].items() if player['is_alive']]}
            Recent discussion: {self.game_state['discussion_messages'][-1] if self.game_state['discussion_messages'] else 'None'}
            
            Simulate strategic voting:
            1. Each player votes based on their role and strategy
            2. Werewolves coordinate against villagers
            3. Villagers vote based on suspicions
            4. Determine elimination result
            5. Handle any special role effects (Hunter, etc.)
            
            Provide dramatic voting summary.""",
            agent=self.game_manager,
            expected_output="Complete voting results with elimination and drama in 3-4 sentences"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[vote_processing_task],
            process=Process.sequential,
            verbose=False
        )
        
        try:
            result = crew.kickoff()
            vote_result = str(result)
            
            # Ajouter l'événement aux événements récents
            self.game_state['recent_events'].append(f"Village voting completed: {vote_result}")
            
            return {
                'phase': 'voting',
                'result': vote_result,
                'status': 'completed'
            }
        except Exception as e:
            print(f"⚠️ Erreur Ollama voting: {e}")
            fallback_vote = f"🗳️ The village votes, but the decision remains unclear due to heated debates."
            self.game_state['recent_events'].append(fallback_vote)
            return {
                'phase': 'voting',
                'result': fallback_vote,
                'status': 'completed'
            }
    
    def check_ollama_connection(self) -> bool:
        """Vérifier si Ollama est disponible"""
        try:
            # Test simple avec le game manager
            test_task = Task(
                description="Say 'Ollama ready!' in one word.",
                agent=self.game_manager,
                expected_output="One word response"
            )
            
            crew = Crew(
                agents=[self.game_manager],
                tasks=[test_task],
                process=Process.sequential,
                verbose=False
            )
            
            result = crew.kickoff()
            print(f"✅ Ollama connection successful: {result}")
            return True
            
        except Exception as e:
            print(f"❌ Ollama connection failed: {e}")
            print("🔧 Vérifiez qu'Ollama est lancé avec: ollama serve")
            return False
    
    def get_agent(self, player_name: str):
        """Get agent for a specific player"""
        return self.agents.get(player_name)
    
    def get_game_state(self) -> Dict[str, Any]:
        """Get current game state - JSON serializable seulement"""
        return {
            'phase': self.game_state['phase'],
            'day_count': self.game_state['day_count'],
            'night_count': self.game_state['night_count'],
            'players': {
                name: {
                    'role': player['role'],
                    'is_alive': player['is_alive']
                } for name, player in self.game_state['players'].items()
            },
            'game_over': self.game_state['game_over'],
            'winner': self.game_state['winner'],
            'recent_events': self.game_state['recent_events'][-5:],
            'discussion_messages': self.game_state['discussion_messages'][-3:],
            'llm_type': '🦙 Ollama Local',
            'model_info': 'llama3.1:8b local'
        }
    
    def update_game_state(self, updates: Dict[str, Any]):
        """Update the game state with new information"""
        self.game_state.update(updates)
    
    def get_ollama_info(self) -> Dict[str, Any]:
        """Informations sur la configuration Ollama"""
        return {
            'model': self.llm.model if self.llm else 'Not configured',
            'base_url': getattr(self.llm, 'base_url', 'http://localhost:11434'),
            'status': 'Connected' if self.check_ollama_connection() else 'Disconnected',
            'advantages': [
                '✅ Gratuit et local',
                '✅ Pas de limites API',
                '✅ Données privées',
                '🚀 Performance dépend de votre machine'
            ]
        }