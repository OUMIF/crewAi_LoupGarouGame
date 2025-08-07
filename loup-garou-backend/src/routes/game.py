import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from flask import Blueprint, jsonify, request
from flask_cors import cross_origin
import threading
import time
from game_controller import GameController

game_bp = Blueprint('game', __name__)

# Global game state
current_game = None
game_thread = None
game_lock = threading.Lock()

@game_bp.route('/start', methods=['POST'])
@cross_origin()
def start_game():
    """Start a new game with AI agents"""
    global current_game, game_thread
    
    data = request.get_json()
    player_names = data.get('players', ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Frank', 'Grace'])
    
    with game_lock:
        if current_game and not current_game.game_over:
            return jsonify({'error': 'Game already in progress'}), 400
        
        # Create new game
        current_game = GameController(player_names)
        
        # Start game in background thread
        def run_game():
            try:
                winner = current_game.run_game()
                print(f"Game finished! Winner: {winner}")
            except Exception as e:
                print(f"Game error: {e}")
        
        game_thread = threading.Thread(target=run_game)
        game_thread.daemon = True
        game_thread.start()
        
        return jsonify({
            'message': 'Game started successfully',
            'players': player_names,
            'game_id': id(current_game)
        })

@game_bp.route('/status', methods=['GET'])
@cross_origin()
def get_game_status():
    """Get current game state"""
    global current_game
    
    with game_lock:
        if not current_game:
            return jsonify({'error': 'No game in progress'}), 404
        
        game_state = current_game.get_game_state()
        return jsonify(game_state)

@game_bp.route('/events', methods=['GET'])
@cross_origin()
def get_game_events():
    """Get recent game events"""
    global current_game
    
    with game_lock:
        if not current_game:
            return jsonify({'error': 'No game in progress'}), 404
        
        # Get last N events
        limit = request.args.get('limit', 20, type=int)
        events = current_game.game_log[-limit:] if current_game.game_log else []
        
        return jsonify({
            'events': events,
            'total_events': len(current_game.game_log)
        })

@game_bp.route('/players', methods=['GET'])
@cross_origin()
def get_players():
    """Get player information"""
    global current_game
    
    with game_lock:
        if not current_game:
            return jsonify({'error': 'No game in progress'}), 404
        
        players_info = {}
        for name, agent in current_game.agents.items():
            players_info[name] = {
                'name': name,
                'role': agent.role,
                'is_alive': agent.is_alive,
                'known_info': {
                    'dead_players': agent.known_info['dead_players'],
                    'suspected_roles': agent.known_info['suspected_roles']
                }
            }
        
        return jsonify({'players': players_info})

@game_bp.route('/discussion', methods=['GET'])
@cross_origin()
def get_discussion():
    """Get discussion messages"""
    global current_game
    
    with game_lock:
        if not current_game:
            return jsonify({'error': 'No game in progress'}), 404
        
        limit = request.args.get('limit', 50, type=int)
        messages = current_game.discussion_messages[-limit:] if current_game.discussion_messages else []
        
        return jsonify({
            'messages': messages,
            'total_messages': len(current_game.discussion_messages)
        })

@game_bp.route('/votes', methods=['GET'])
@cross_origin()
def get_votes():
    """Get current voting information"""
    global current_game
    
    with game_lock:
        if not current_game:
            return jsonify({'error': 'No game in progress'}), 404
        
        # Count votes
        vote_counts = {}
        for voter, target in current_game.votes.items():
            vote_counts[target] = vote_counts.get(target, 0) + 1
        
        return jsonify({
            'votes': current_game.votes,
            'vote_counts': vote_counts,
            'phase': current_game.current_phase
        })

@game_bp.route('/reset', methods=['POST'])
@cross_origin()
def reset_game():
    """Reset/stop current game"""
    global current_game, game_thread
    
    with game_lock:
        if current_game:
            current_game.game_over = True
        current_game = None
        game_thread = None
        
        return jsonify({'message': 'Game reset successfully'})

@game_bp.route('/health', methods=['GET'])
@cross_origin()
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'game_active': current_game is not None and not current_game.game_over if current_game else False,
        'timestamp': time.time()
    })

