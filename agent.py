import requests
import json
import random
from typing import Dict, List, Optional, Any

class LoupGarouAgent:
    """Base class for Loup-Garou AI agents using OpenRouter API"""
    
    def __init__(self, name: str, role: str = None):
        self.name = name
        self.role = role
        self.is_alive = True
        self.known_info = {
            'players': [],
            'dead_players': [],
            'suspected_roles': {},
            'voting_history': [],
            'night_events': [],
            'day_events': []
        }
        self.api_key = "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"
        self.api_base = "https://openrouter.ai/api/v1"
        self.model = "qwen/qwq-32b:free"
        
    def call_llm(self, prompt: str, system_prompt: str = None) -> str:
        """Make a call to the OpenRouter API with rate limiting and fallbacks"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        try:
            response = requests.post(f"{self.api_base}/chat/completions", 
                                   headers=headers, json=data, timeout=10)
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                # Rate limited - use fallback response
                return self._get_fallback_response(prompt)
            else:
                print(f"HTTP Error calling LLM for {self.name}: {e}")
                return self._get_fallback_response(prompt)
        except Exception as e:
            print(f"Error calling LLM for {self.name}: {e}")
            return self._get_fallback_response(prompt)
    
    def _get_fallback_response(self, prompt: str) -> str:
        """Generate fallback responses when LLM is unavailable"""
        if "vote" in prompt.lower():
            return "I'll vote strategically based on my observations."
        elif "discussion" in prompt.lower() or "say" in prompt.lower():
            fallback_messages = [
                "I'm watching everyone carefully for suspicious behavior.",
                "We need to think about who might be the werewolf.",
                "Let's analyze the voting patterns from yesterday.",
                "I have some suspicions but need more information.",
                "We should work together to find the truth."
            ]
            return random.choice(fallback_messages)
        elif "night" in prompt.lower() or "target" in prompt.lower():
            return "I need to make a strategic choice."
        else:
            return "I'm thinking carefully about this situation."
    
    def update_game_state(self, event_type: str, event_data: Dict[str, Any]):
        """Update the agent's knowledge of the game state"""
        if event_type == "player_death":
            if event_data['player'] not in self.known_info['dead_players']:
                self.known_info['dead_players'].append(event_data['player'])
                if event_data['player'] in self.known_info['players']:
                    self.known_info['players'].remove(event_data['player'])
        
        elif event_type == "vote_result":
            self.known_info['voting_history'].append(event_data)
        
        elif event_type == "night_event":
            self.known_info['night_events'].append(event_data)
        
        elif event_type == "day_event":
            self.known_info['day_events'].append(event_data)
        
        elif event_type == "role_reveal":
            self.known_info['suspected_roles'][event_data['player']] = event_data['role']
    
    def get_system_prompt(self) -> str:
        """Get the system prompt based on the agent's role"""
        base_prompt = f"""You are playing Loup-Garou (Werewolf) as {self.name} with the role of {self.role}.
        
Game Rules:
- Werewolves (loups) try to eliminate all villagers
- Villagers try to identify and eliminate all werewolves
- Special roles have unique abilities that can help their team
- The game alternates between night phases (special actions) and day phases (discussion and voting)

Your current status: {'Alive' if self.is_alive else 'Dead'}
Known players: {', '.join(self.known_info['players'])}
Dead players: {', '.join(self.known_info['dead_players'])}

You should act according to your role and try to achieve your team's victory condition.
Be strategic, observant, and engage in natural conversation with other players.
"""
        
        role_specific = {
            'loup': "You are a WEREWOLF. Your goal is to eliminate villagers. Coordinate with other werewolves at night and blend in during the day. Don't reveal your identity!",
            'villageois': "You are a VILLAGER. Your goal is to identify and eliminate werewolves. Use logic and observation to find suspicious behavior.",
            'voyante': "You are the SEER. You can see one player's true role each night. Use this information wisely to guide the village without revealing yourself too early.",
            'sorciere': "You are the WITCH. You have a healing potion and a poison potion (one use each). Use them strategically to help your team.",
            'chasseur': "You are the HUNTER. If you die, you can take one player with you. Choose carefully!",
            'cupidon': "You are CUPID. On the first night, you choose two players to be lovers. If one dies, the other dies too.",
            'bouc_emissaire': "You are the SCAPEGOAT. If there's a voting tie, you die instead. Try to avoid ties and stay alive!"
        }
        
        return base_prompt + "\n\n" + role_specific.get(self.role, "")
    
    def make_day_discussion(self, current_discussion: List[str]) -> str:
        """Generate a discussion message during the day phase"""
        prompt = f"""Current discussion so far:
{chr(10).join(current_discussion[-10:])}  # Show last 10 messages

Based on the discussion and your knowledge, what would you like to say? 
Keep it natural and in character. You can:
- Share observations
- Make accusations or defend yourself
- Ask questions
- Respond to what others have said

Respond with just your message (no quotes or extra formatting):"""
        
        return self.call_llm(prompt, self.get_system_prompt())
    
    def make_vote_decision(self, candidates: List[str], voting_context: str) -> str:
        """Decide who to vote for"""
        prompt = f"""Voting phase: {voting_context}

Available candidates to vote for: {', '.join(candidates)}

Based on your role, knowledge, and the discussions, who do you want to vote for?
Consider:
- Your team's objectives
- Suspicious behavior you've observed
- Information you've gathered
- Strategic implications

Respond with just the name of the player you want to vote for:"""
        
        response = self.call_llm(prompt, self.get_system_prompt())
        
        # Extract the vote from the response
        for candidate in candidates:
            if candidate.lower() in response.lower():
                return candidate
        
        # Fallback to random if no clear choice
        return random.choice(candidates)
    
    def make_night_action(self, action_type: str, available_targets: List[str], context: str = "") -> str:
        """Make a decision for night actions"""
        if not self.is_alive:
            return None
            
        role_actions = {
            'loup': "Choose a player to eliminate tonight. Coordinate with other werewolves if possible.",
            'voyante': "Choose a player whose role you want to discover.",
            'sorciere': "Decide whether to use your healing potion (to save tonight's victim) or poison potion (to kill someone), or do nothing.",
            'chasseur': "You're dying! Choose someone to take with you.",
            'cupidon': "Choose two players to become lovers (first night only)."
        }
        
        action_prompt = role_actions.get(self.role, "Make your night action.")
        
        prompt = f"""{action_prompt}

Context: {context}
Available targets: {', '.join(available_targets)}

Based on your strategy and current game state, what is your decision?
Respond with just the name(s) of your target(s):"""
        
        response = self.call_llm(prompt, self.get_system_prompt())
        
        # Extract target from response
        for target in available_targets:
            if target.lower() in response.lower():
                return target
        
        # Fallback to random if no clear choice
        return random.choice(available_targets) if available_targets else None


class WerewolfAgent(LoupGarouAgent):
    """Specialized agent for werewolf role"""
    
    def __init__(self, name: str):
        super().__init__(name, 'loup')
        self.pack_members = []
    
    def set_pack_members(self, pack_members: List[str]):
        """Set the list of other werewolves"""
        self.pack_members = [member for member in pack_members if member != self.name]
    
    def coordinate_with_pack(self, available_targets: List[str]) -> str:
        """Coordinate with other werewolves to choose a target"""
        prompt = f"""You are coordinating with your werewolf pack: {', '.join(self.pack_members)}

Available targets for elimination: {', '.join(available_targets)}

Who should the pack target tonight? Consider:
- Threats to werewolves (like the Seer)
- Strategic eliminations
- Players who are suspicious of werewolves

Suggest a target:"""
        
        return self.call_llm(prompt, self.get_system_prompt())


class VillagerAgent(LoupGarouAgent):
    """Specialized agent for villager role"""
    
    def __init__(self, name: str, role: str = 'villageois'):
        super().__init__(name, role)


class SeerAgent(LoupGarouAgent):
    """Specialized agent for seer role"""
    
    def __init__(self, name: str, role: str = 'voyante'):
        super().__init__(name, role)
        self.revealed_roles = {}
    
    def record_vision(self, player: str, role: str):
        """Record the result of a seer vision"""
        self.revealed_roles[player] = role
        self.known_info['suspected_roles'][player] = role


class WitchAgent(LoupGarouAgent):
    """Specialized agent for witch role"""
    
    def __init__(self, name: str, role: str = 'sorciere'):
        super().__init__(name, role)
        self.has_healing_potion = True
        self.has_poison_potion = True
    
    def use_potion(self, potion_type: str):
        """Mark a potion as used"""
        if potion_type == 'healing':
            self.has_healing_potion = False
        elif potion_type == 'poison':
            self.has_poison_potion = False


# Factory function to create agents
def create_agent(name: str, role: str) -> LoupGarouAgent:
    """Factory function to create the appropriate agent type"""
    agent_classes = {
        'loup': WerewolfAgent,
        'voyante': SeerAgent,
        'sorciere': WitchAgent,
        'villageois': VillagerAgent,
        'chasseur': LoupGarouAgent,
        'cupidon': LoupGarouAgent,
        'bouc_emissaire': LoupGarouAgent,
        'voleur': LoupGarouAgent
    }
    
    agent_class = agent_classes.get(role, LoupGarouAgent)
    if role == 'loup':
        return agent_class(name)
    else:
        return agent_class(name, role)

