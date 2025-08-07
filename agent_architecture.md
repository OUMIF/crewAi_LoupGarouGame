# AI Agent Architecture for Loup-Garou Game

## 1. Introduction

This document outlines the proposed AI agent architecture for playing the Loup-Garou (Werewolf) game, leveraging the existing Python backend. The goal is to enable autonomous agents to participate in the game, making decisions based on their assigned roles and the evolving game state. A frontend will be developed to visualize their interactions and the game's progression.

## 2. Game Analysis Summary

The core game logic resides in `loup_garou.py`, which defines the `Loup` class managing game setup, roles, night actions, and day actions (voting). The `NextBot.py` file provides a Discord bot integration, demonstrating how external entities can interact with the game. The `jour.py` contains helper functions related to day-time actions like voting.

Key functions for agent interaction include:
- `Loup.__init__(self, pseudos)`: Game initialization, role assignment.
- `Loup.tuer()`: Handles player deaths.
- `Loup.assign_capitaine(votes)`: Assigns the captain role based on votes.
- `Loup.vote(votes)`: Manages the voting process during the day and night.
- `Loup.voleur()`, `Loup.cupidon()`, `Loup.voyante()`, `Loup.loup()`, `Loup.sorciere()`, `Loup.chasseur()`: Role-specific night actions.
- `Loup.ordre_premiere_nuit()` and `Loup.ordre_nuits()`: Determine the order of night actions.

## 3. Agent Roles and Decision-Making

Each AI agent will embody a specific role within the game. Their decision-making process will be driven by their role's objectives, available information, and the current game state. The OpenRouter API with the `qwen/qwq-32b:free` model will be used to facilitate complex reasoning and natural language interactions for agents.

### 3.1. General Agent Structure

Each agent will maintain its own internal state, including:
- **Role**: The assigned role (e.g., 'loup', 'villageois', 'voyante').
- **Known Information**: Players known to be alive/dead, suspected roles of other players, voting history, and any special information gained through their role's abilities (e.g., Voyante's insights).
- **Objective**: The primary goal based on their role (e.g., Werewolves want to eliminate villagers, Villagers want to eliminate werewolves).

### 3.2. Decision-Making Process

Agents will follow a general decision-making loop:
1. **Perceive Game State**: Receive updates on game events (e.g., who died, who was saved, current phase - day/night).
2. **Update Internal State**: Incorporate new information into their `Known Information`.
3. **Reason**: Based on their `Role`, `Known Information`, and `Objective`, the agent will use the LLM to reason about the best course of action. This will involve:
    - **Strategic Planning**: Considering long-term goals.
    - **Tactical Decisions**: Choosing immediate actions (e.g., who to vote for, who to target with a special ability).
    - **Communication**: Generating natural language statements for discussions, accusations, or defenses.
4. **Act**: Execute the chosen action by interacting with the game backend (e.g., submitting a vote, using a special ability).

### 3.3. Specific Role Behaviors (Examples)

#### 3.3.1. Loup (Werewolf)
- **Objective**: Eliminate villagers and other non-werewolf roles until werewolves outnumber villagers.
- **Night Action**: Collaborate with other werewolves (if known) to choose a victim. The LLM will facilitate this 


collaboration by allowing agents to discuss and agree on a target.
- **Day Action**: Blend in with villagers, deflect suspicion, and vote for non-werewolf players.

#### 3.3.2. Villageois (Villager)
- **Objective**: Identify and eliminate werewolves.
- **Night Action**: None.
- **Day Action**: Participate in discussions, share observations, and vote for suspected werewolves. The LLM will help them analyze information and form suspicions.

#### 3.3.3. Voyante (Seer)
- **Objective**: Use their ability to uncover werewolf identities and guide villagers.
- **Night Action**: Choose a player to reveal their role. The LLM will help them decide who to investigate based on discussions and suspicions.
- **Day Action**: Strategically reveal information (or keep it secret) to influence votes, while avoiding being targeted by werewolves.

#### 3.3.4. Sorciere (Witch)
- **Objective**: Use their potions (healing and poisoning) to influence the game's outcome.
- **Night Action**: Decide whether to use the healing potion on the night's victim or the poisoning potion on any player. The LLM will assist in evaluating the game state to make optimal potion usage decisions.
- **Day Action**: Participate in discussions and voting, potentially using their knowledge of who was targeted at night.

#### 3.3.5. Chasseur (Hunter)
- **Objective**: If eliminated, take one last player with them.
- **Night Action**: None.
- **Day Action**: Participate in discussions and voting. If eliminated, the LLM will help them choose a target for their final shot based on their understanding of the game and who they believe is a werewolf.

#### 3.3.6. Cupidon (Cupid)
- **Objective**: Pair two players as lovers. If one lover dies, the other dies of a broken heart.
- **Night Action (First Night Only)**: Choose two players to be lovers. The LLM will help them select players who might create interesting game dynamics.
- **Day Action**: Participate in discussions and voting, potentially protecting their lovers.

#### 3.3.7. Bouc Emissaire (Scapegoat)
- **Objective**: If there's a tie in votes, they are eliminated instead of anyone else.
- **Night Action**: None.
- **Day Action**: Participate in discussions and voting. Their LLM will be aware of their role and potential for elimination in case of a tie.

## 4. Agent Communication and Interaction

Agents will communicate primarily through text-based messages, simulating human conversation. This communication will be facilitated by the LLM, allowing for dynamic and context-aware dialogue. Key aspects include:

- **Public Chat**: Agents will participate in a public chat during the day phase, where they can make accusations, defend themselves, share observations, and discuss suspicions. The LLM will generate natural language responses based on their role and internal state.
- **Private Communication**: Werewolves will have a private channel during the night to coordinate their attacks. The LLM will enable them to strategize effectively.
- **Voting**: Agents will submit their votes to the game backend. The LLM will inform their voting decisions based on their deductions from public discussions and private information.
- **Role-Specific Actions**: When a role's special ability is activated (e.g., Voyante's vision, Sorciere's potions), the agent's LLM will determine the target or action.

## 5. OpenRouter API Integration

The OpenRouter API will be used to access the `qwen/qwq-32b:free` model for agent intelligence. Each agent will make API calls to the LLM to generate responses, make decisions, and formulate their actions. The API key will be securely managed within the agent environment.

## 6. Frontend Visualization

The frontend will provide a visual representation of the game, including:
- **Player List**: Displaying active players and their status (alive/dead).
- **Chat Log**: A real-time log of all public and private (where applicable) agent communications.
- **Vote Tracker**: Visualizing current votes during the day phase.
- **Game Events**: Announcing night actions (e.g., 


who died, who was saved) and day events (e.g., who was lynched).
- **Role-Specific Views**: Potentially, a view for the 


Master of the Game (MJ) to see all roles and hidden information.

## 7. Conclusion

This architecture provides a framework for developing intelligent AI agents capable of playing Loup-Garou. By integrating with the existing Python backend and leveraging the OpenRouter API for LLM capabilities, these agents will offer a dynamic and engaging simulation of the game. The accompanying frontend will make the agent interactions transparent and the game flow easily understandable.

