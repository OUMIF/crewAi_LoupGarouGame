from crewai import Agent, Task, Crew, Process, LLM
from typing import Dict, List, Any
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LoupGarouCrewAI:
    """CrewAI-based implementation of Loup-Garou game with multi-agent coordination"""
    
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
            'recent_events': []
        }
        
        # Configuration LLM - Version simple avec OpenAI
        api_key = os.getenv('OPENAI_API_KEY') or os.getenv('OPENROUTER_API_KEY')
        base_url = os.getenv('OPENROUTER_BASE_URL') if os.getenv('OPENROUTER_API_KEY') else None
        default_model = os.getenv('DEFAULT_MODEL', 'gpt-3.5-turbo')
        temperature = float(os.getenv('DEFAULT_TEMPERATURE', '0.7'))

        if os.getenv('OPENROUTER_API_KEY'):
            # Configuration OpenRouter
            self.llm = LLM(
                model="openrouter/" + default_model,
                api_key=api_key,
                base_url=base_url,
                temperature=temperature
            )
        else:
            # Configuration OpenAI standard
            self.llm = LLM(
                model=default_model,
                api_key=api_key,
                temperature=temperature
            )
        
        # Create agents
        self.agents = {}
        self.crew = None
        self._create_agents()
    
    def _create_agents(self):
        """Create all game agents using CrewAI"""
        
        # 1. Game Manager (Narrator) - Orchestrates the entire game
        self.game_manager = Agent(
            role="Game Master and Narrator",
            goal="Orchestrate the Loup-Garou game, manage game flow, and ensure all rules are followed",
            backstory="""You are the Game Master of a Loup-Garou (Werewolf) game. 
            You have complete knowledge of all players' roles and must guide the game 
            through its phases while maintaining suspense and engagement. You are neutral 
            and must not reveal any hidden information to players.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )
        
        # 2. Player Agents - Each player gets their own agent
        for player_name in self.player_names:
            # Create base player agent
            player_agent = Agent(
                role=f"Player: {player_name}",
                goal="Play the game according to your assigned role and try to win",
                backstory=f"""You are {player_name}, a player in the Loup-Garou game. 
                You will be assigned a specific role and must play strategically to help 
                your team win. You can communicate with other players and make decisions 
                based on your role's abilities.""",
                verbose=False,
                allow_delegation=False,
                llm=self.llm
            )
            self.agents[player_name] = player_agent
    
    def assign_roles(self, roles: Dict[str, str]):
        """Assign roles to players and update their backstories"""
        for player_name, role in roles.items():
            if player_name in self.agents:
                role_backstory = self._get_role_backstory(role)
                self.agents[player_name].backstory = f"""You are {player_name}, playing as a {role} in the Loup-Garou game.

{role_backstory}

Your current goal is to help your team win while maintaining your role's secrecy if needed."""
                
                # Update game state
                self.game_state['players'][player_name] = {
                    'role': role,
                    'is_alive': True,
                    'agent': self.agents[player_name]
                }
    
    def _get_role_backstory(self, role: str) -> str:
        """Get role-specific backstory and instructions"""
        role_backstories = {
            'loup': """You are a WEREWOLF. Your goal is to eliminate all villagers and special roles.
            - At night, you can coordinate with other werewolves to choose a victim
            - During the day, you must blend in and avoid suspicion
            - You can communicate secretly with other werewolves
            - If all werewolves are eliminated, you lose""",
            
            'villageois': """You are a VILLAGER. Your goal is to identify and eliminate all werewolves.
            - You have no special abilities at night
            - During the day, you can discuss, accuse, and vote
            - Use logic and observation to find suspicious behavior
            - If all werewolves are eliminated, you win""",
            
            'voyante': """You are the SEER. Your goal is to help villagers identify werewolves.
            - Each night, you can investigate one player to learn their true role
            - Use this information strategically to guide the village
            - Be careful not to reveal yourself too early
            - If you die, the village loses valuable information""",
            
            'sorciere': """You are the WITCH. Your goal is to use your potions strategically.
            - You have a healing potion (can save someone from death)
            - You have a poison potion (can kill someone)
            - Each potion can only be used once
            - Use them wisely to help your team win""",
            
            'chasseur': """You are the HUNTER. Your goal is to help your team even in death.
            - If you are eliminated, you can take one player with you
            - Choose your final target carefully
            - Your death can still influence the game's outcome""",
            
            'cupidon': """You are CUPID. Your goal is to create interesting dynamics.
            - On the first night, you choose two players to become lovers
            - If one lover dies, the other dies of a broken heart
            - This can create unexpected alliances and betrayals""",
            
            'bouc_emissaire': """You are the SCAPEGOAT. Your goal is to avoid ties.
            - If there's a voting tie, you die instead
            - Try to prevent ties by influencing votes
            - Your survival can be crucial for your team"""
        }
        return role_backstories.get(role, "You are a player with a special role. Use your abilities wisely.")
    
    def run_game_phase(self, phase: str, context: str = "") -> Dict[str, Any]:
        """Run a specific game phase using CrewAI coordination"""
        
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
        """Run the game setup phase"""
        setup_task = Task(
            description="""Set up the Loup-Garou game:
            1. Welcome all players
            2. Explain the game rules and objectives
            3. Assign roles to players
            4. Set up the game environment
            5. Prepare for the first night phase""",
            agent=self.game_manager,
            expected_output="""A detailed setup report including:
            - Welcome message
            - Game rules summary
            - Role assignments
            - First night instructions"""
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[setup_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        return {
            'phase': 'setup',
            'result': result,
            'status': 'completed'
        }
    
    def _run_first_night_phase(self) -> Dict[str, Any]:
        """Run the first night phase with special roles"""
        first_night_task = Task(
            description="""Execute the first night phase:
            1. Announce the beginning of the first night
            2. Handle Cupid's action (choose lovers)
            3. Handle Thief's action (if applicable)
            4. Coordinate werewolf pack formation
            5. End the first night and prepare for regular gameplay""",
            agent=self.game_manager,
            expected_output="""A detailed first night report including:
            - Cupid's choices and lover pairs
            - Werewolf pack coordination
            - Any special role actions
            - Transition to regular gameplay"""
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[first_night_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        return {
            'phase': 'first_night',
            'result': result,
            'status': 'completed'
        }
    
    def _run_night_phase(self) -> Dict[str, Any]:
        """Run a regular night phase"""
        # Create tasks for each role that acts at night
        night_tasks = []
        
        # Seer task
        seer_players = [name for name, player in self.game_state['players'].items() 
                       if player['role'] == 'voyante' and player['is_alive']]
        if seer_players:
            seer_task = Task(
                description=f"""As the Seer, investigate one player tonight.
                Available players: {[name for name, player in self.game_state['players'].items() if player['is_alive'] and name not in seer_players]}
                Choose strategically based on your suspicions and previous discussions.""",
                agent=self.agents[seer_players[0]],
                expected_output="The name of the player you want to investigate tonight"
            )
            night_tasks.append(seer_task)
        
        # Werewolf task
        werewolf_players = [name for name, player in self.game_state['players'].items() 
                           if player['role'] == 'loup' and player['is_alive']]
        if werewolf_players:
            werewolf_task = Task(
                description=f"""As a Werewolf, coordinate with your pack to choose a victim.
                Your pack members: {werewolf_players}
                Available targets: {[name for name, player in self.game_state['players'].items() if player['is_alive'] and player['role'] != 'loup']}
                Choose strategically to eliminate threats to your team.""",
                agent=self.agents[werewolf_players[0]],
                expected_output="The name of the player you want to eliminate tonight"
            )
            night_tasks.append(werewolf_task)
        
        # Witch task
        witch_players = [name for name, player in self.game_state['players'].items() 
                        if player['role'] == 'sorciere' and player['is_alive']]
        if witch_players:
            witch_task = Task(
                description=f"""As the Witch, decide whether to use your potions tonight.
                You have a healing potion and a poison potion (one use each).
                Consider the current game state and use them strategically.""",
                agent=self.agents[witch_players[0]],
                expected_output="Your decision on potion usage: healing target, poison target, or do nothing"
            )
            night_tasks.append(witch_task)
        
        # Game manager coordinates the night
        night_coordination_task = Task(
            description="""Coordinate the night phase:
            1. Collect all night actions from special roles
            2. Process the actions in the correct order
            3. Announce any deaths or special events
            4. Prepare for the day phase""",
            agent=self.game_manager,
            expected_output="A complete night phase summary with all actions and results"
        )
        night_tasks.append(night_coordination_task)
        
        # Run all night tasks
        crew = Crew(
            agents=list(self.agents.values()) + [self.game_manager],
            tasks=night_tasks,
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        return {
            'phase': 'night',
            'result': result,
            'status': 'completed'
        }
    
    def _run_day_phase(self) -> Dict[str, Any]:
        """Run the day discussion phase"""
        # Create discussion tasks for all alive players
        discussion_tasks = []
        
        for player_name, player in self.game_state['players'].items():
            if player['is_alive']:
                discussion_task = Task(
                    description=f"""Participate in the day discussion:
                    Current discussion: {self.game_state['discussion_messages'][-5:] if self.game_state['discussion_messages'] else 'No discussion yet'}
                    
                    As {player_name} ({player['role']}), contribute to the discussion:
                    - Share your observations
                    - Make accusations or defend yourself
                    - Ask questions
                    - Respond to others' statements
                    
                    Stay in character and be strategic based on your role.""",
                    agent=player['agent'],
                    expected_output="Your contribution to the day discussion (1-2 sentences)"
                )
                discussion_tasks.append(discussion_task)
        
        # Run discussion
        crew = Crew(
            agents=[player['agent'] for player in self.game_state['players'].values() if player['is_alive']],
            tasks=discussion_tasks,
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        # Update discussion messages
        if hasattr(result, 'raw'):  # CrewAI result format
            self.game_state['discussion_messages'].append(str(result.raw))
        else:
            self.game_state['discussion_messages'].append(str(result))
        
        return {
            'phase': 'day',
            'result': result,
            'status': 'completed'
        }
    
    def _run_voting_phase(self) -> Dict[str, Any]:
        """Run the voting phase"""
        # Create voting tasks for all alive players
        voting_tasks = []
        
        alive_players = [name for name, player in self.game_state['players'].items() if player['is_alive']]
        
        for player_name, player in self.game_state['players'].items():
            if player['is_alive']:
                voting_task = Task(
                    description=f"""Cast your vote for elimination:
                    Available players to vote for: {[p for p in alive_players if p != player_name]}
                    
                    As {player_name} ({player['role']}), consider:
                    - Your team's objectives
                    - Suspicious behavior you've observed
                    - Information you've gathered
                    - Strategic implications
                    
                    Choose who you want to eliminate.""",
                    agent=player['agent'],
                    expected_output="The name of the player you want to vote for elimination"
                )
                voting_tasks.append(voting_task)
        
        # Run voting
        crew = Crew(
            agents=[player['agent'] for player in self.game_state['players'].values() if player['is_alive']],
            tasks=voting_tasks,
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        # Process votes - simplified for now
        if hasattr(result, 'raw'):
            vote_info = str(result.raw)
        else:
            vote_info = str(result)
            
        # Game manager processes the voting results
        vote_processing_task = Task(
            description=f"""Process the voting results:
            Vote information: {vote_info}
            
            Determine:
            1. Who received the most votes
            2. If there's a tie
            3. Who gets eliminated
            4. Update the game state accordingly""",
            agent=self.game_manager,
            expected_output="Voting results and elimination decision"
        )
        
        crew = Crew(
            agents=[self.game_manager],
            tasks=[vote_processing_task],
            process=Process.sequential,
            verbose=True
        )
        
        vote_result = crew.kickoff()
        
        return {
            'phase': 'voting',
            'result': result,
            'vote_processing': vote_result,
            'status': 'completed'
        }
    
    def get_game_state(self) -> Dict[str, Any]:
        """Get current game state for frontend"""
        return self.game_state.copy()
    
    def update_game_state(self, updates: Dict[str, Any]):
        """Update the game state with new information"""
        self.game_state.update(updates)