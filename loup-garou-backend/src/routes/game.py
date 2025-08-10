from flask import Blueprint, request, jsonify
import sys
import os
import json

# Add parent directory to path to import crew_game_controller
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from crew_game_controller import CrewGameController
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

game_bp = Blueprint('game', __name__)

# Global game controller instance
game_controller = None

@game_bp.route('/start', methods=['POST'])
def start_game():
    """Start a new game with specified players or default players"""
    global game_controller
    
    try:
        data = request.get_json() or {}
        player_names = data.get('players', [])
        
        # If no players provided, use default names
        if not player_names:
            player_names = [
                "Alice", "Bob", "Charlie", "David", 
                "Eve", "Frank", "Grace", "Henry"
            ]
        
        if len(player_names) < 7:
            return jsonify({
                'error': 'At least 7 players are required to start a game'
            }), 400
        
        # Initialize CrewAI game controller (OpenRouter API key is handled in crew_agents.py)
        game_controller = CrewGameController(player_names)
        
        # Start the game
        start_result = game_controller.start_new_game()
        
        return jsonify({
            'message': 'Game started successfully',
            'game_id': id(game_controller),
            'players': player_names,
            'roles': start_result['roles'],
            'next_phase': start_result['next_phase']
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to start game: {str(e)}'
        }), 500

@game_bp.route('/start-default', methods=['GET'])
def start_default_game():
    """Start a new game with default players (GET method for easy testing)"""
    global game_controller
    
    try:
        # Use default names
        player_names = [
            "Alice", "Bob", "Charlie", "David", 
            "Eve", "Frank", "Grace", "Henry"
        ]
        
        # Initialize CrewAI game controller
        game_controller = CrewGameController(player_names)
        
        # Start the game
        start_result = game_controller.start_new_game()
        
        return jsonify({
            'message': 'Default game started successfully',
            'game_id': id(game_controller),
            'players': player_names,
            'roles': start_result['roles'],
            'next_phase': start_result['next_phase']
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to start default game: {str(e)}'
        }), 500

@game_bp.route('/status', methods=['GET'])
def get_game_status():
    """Get current game status"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        raw_status = game_controller.get_game_status()
        
        # Convertir les objets non-sérialisables
        serializable_status = make_serializable(raw_status)
        
        return jsonify(serializable_status)
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get game status: {str(e)}'
        }), 500

def make_serializable(obj):
    """Convertit récursivement les objets en structures JSON-sérialisables"""
    if hasattr(obj, '__dict__'):
        # Si c'est un objet avec des attributs (comme Agent)
        if hasattr(obj, 'to_dict'):
            return obj.to_dict()
        else:
            # Convertir les attributs principaux
            return {
                'name': getattr(obj, 'name', str(obj)),
                'role': getattr(obj, 'role', None),
                'id': getattr(obj, 'id', None),
                'is_alive': getattr(obj, 'is_alive', True),
                'status': getattr(obj, 'status', None),
            }
    elif isinstance(obj, dict):
        return {key: make_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [make_serializable(item) for item in obj]
    else:
        try:
            json.dumps(obj)  # Test si c'est sérialisable
            return obj
        except (TypeError, ValueError):
            return str(obj)  # Convertir en string si pas sérialisable
@game_bp.route('/phase/<phase_name>', methods=['POST'])
def run_game_phase(phase_name):
    """Run a specific game phase"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        if phase_name == 'first_night':
            result = game_controller.run_first_night()
        elif phase_name == 'night':
            result = game_controller.run_night_phase()
        elif phase_name == 'day':
            result = game_controller.run_day_phase()
        elif phase_name == 'voting':
            result = game_controller.run_voting_phase()
        elif phase_name == 'cycle':
            result = game_controller.run_full_game_cycle()
        else:
            return jsonify({
                'error': f'Unknown phase: {phase_name}'
            }), 400
        
        # Check if game is over
        game_over_check = game_controller.check_game_over()
        
        return jsonify({
            'phase': phase_name,
            'result': result,
            'game_over': game_over_check['game_over'],
            'winner': game_over_check['winner'],
            'next_phase': 'night' if phase_name in ['day', 'voting'] else 'day'
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to run phase {phase_name}: {str(e)}'
        }), 500

@game_bp.route('/players', methods=['GET'])
def get_players():
    """Get all players and their current status"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        game_state = game_controller.crew_game.get_game_state()
        players = game_state.get('players', {})
        
        # Format player information for frontend
        player_list = []
        for name, player_info in players.items():
            player_list.append({
                'name': name,
                'role': player_info['role'],
                'is_alive': player_info['is_alive'],
                'team': 'werewolf' if player_info['role'] == 'loup' else 'village'
            })
        
        return jsonify({
            'players': player_list,
            'total_players': len(players),
            'alive_players': len([p for p in player_list if p['is_alive']])
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get players: {str(e)}'
        }), 500

@game_bp.route('/discussion', methods=['GET'])
def get_discussion():
    """Get current discussion messages"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        game_state = game_controller.crew_game.get_game_state()
        discussion = game_state.get('discussion_messages', [])
        
        return jsonify({
            'messages': discussion,
            'total_messages': len(discussion)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get discussion: {str(e)}'
        }), 500

@game_bp.route('/votes', methods=['GET'])
def get_votes():
    """Get current voting status"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        game_state = game_controller.crew_game.get_game_state()
        votes = game_state.get('votes', {})
        
        # Count votes
        vote_counts = {}
        for voter, target in votes.items():
            vote_counts[target] = vote_counts.get(target, 0) + 1
        
        return jsonify({
            'votes': votes,
            'vote_counts': vote_counts,
            'total_votes': len(votes)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get votes: {str(e)}'
        }), 500

@game_bp.route('/events', methods=['GET'])
def get_recent_events():
    """Get recent game events"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        game_state = game_controller.crew_game.get_game_state()
        events = game_state.get('recent_events', [])
        
        return jsonify({
            'events': events,
            'total_events': len(events)
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to get events: {str(e)}'
        }), 500

@game_bp.route('/save', methods=['POST'])
def save_game():
    """Save current game state"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        data = request.get_json()
        filename = data.get('filename') if data else None
        
        saved_file = game_controller.save_game_state(filename)
        
        return jsonify({
            'message': 'Game saved successfully',
            'filename': saved_file
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to save game: {str(e)}'
        }), 500

@game_bp.route('/reset', methods=['POST'])
def reset_game():
    """Reset the current game"""
    global game_controller
    
    try:
        game_controller = None
        return jsonify({
            'message': 'Game reset successfully'
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to reset game: {str(e)}'
        }), 500

@game_bp.route('/auto-play', methods=['POST'])
def auto_play():
    """Run the game automatically until completion"""
    global game_controller
    
    if not game_controller:
        return jsonify({
            'error': 'No active game'
        }), 404
    
    try:
        data = request.get_json()
        max_cycles = data.get('max_cycles', 10) if data else 10
        
        results = []
        cycle_count = 0
        
        # Run first night
        first_night = game_controller.run_first_night()
        results.append({
            'phase': 'first_night',
            'result': first_night
        })
        
        # Run cycles until game over or max cycles reached
        while cycle_count < max_cycles:
            cycle_count += 1
            
            cycle_result = game_controller.run_full_game_cycle()
            results.append({
                'cycle': cycle_count,
                'result': cycle_result
            })
            
            if cycle_result['game_over']:
                break
        
        final_status = game_controller.get_game_status()
        
        return jsonify({
            'message': 'Auto-play completed',
            'cycles_run': cycle_count,
            'game_over': final_status['game_over'],
            'winner': final_status['winner'],
            'results': results,
            'final_status': final_status
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to run auto-play: {str(e)}'
        }), 500
