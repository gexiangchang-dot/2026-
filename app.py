from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from database.database import init_db, get_db
from database.models import User, LostItem, FoundItem, Match, Notification
from services.matcher_service import matcher

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/index.html')
def index_html():
    return render_template('index.html')

@app.route('/lost.html')
def lost():
    return render_template('lost.html')

@app.route('/found.html')
def found():
    return render_template('found.html')

@app.route('/matches.html')
def matches():
    return render_template('matches.html')

@app.route('/notifications.html')
def notifications():
    return render_template('notifications.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'model_loaded': matcher.is_loaded()
    })

@app.route('/api/users', methods=['POST'])
def create_user():
    db = next(get_db())
    try:
        data = request.json
        user = User(
            student_id=data['student_id'],
            name=data['name'],
            phone=data.get('phone'),
            email=data.get('email')
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return jsonify({
            'success': True,
            'user': {
                'id': user.id,
                'student_id': user.student_id,
                'name': user.name,
                'phone': user.phone,
                'email': user.email
            }
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
    finally:
        db.close()

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    db = next(get_db())
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': {
                'id': user.id,
                'student_id': user.student_id,
                'name': user.name,
                'phone': user.phone,
                'email': user.email
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/lost-items', methods=['POST'])
def create_lost_item():
    db = next(get_db())
    try:
        data = request.json
        student_id = data.get('user_id')
        
        if not student_id:
            return jsonify({'success': False, 'error': '学号不能为空'}), 400
        
        user = db.query(User).filter(User.student_id == student_id).first()
        
        if not user:
            user = User(
                student_id=student_id,
                name='用户' + student_id[-4:]
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        
        lost_item = LostItem(
            user_id=user.id,
            item_name=data['item_name'],
            category=data.get('category'),
            description=data.get('description', ''),
            location=data.get('location'),
            lost_time=datetime.fromisoformat(data['lost_time']) if data.get('lost_time') else None
        )
        db.add(lost_item)
        db.commit()
        db.refresh(lost_item)
        
        return jsonify({
            'success': True,
            'lost_item': {
                'id': lost_item.id,
                'item_name': lost_item.item_name,
                'category': lost_item.category,
                'description': lost_item.description,
                'location': lost_item.location,
                'status': lost_item.status
            }
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
    finally:
        db.close()

@app.route('/api/lost-items', methods=['GET'])
def get_lost_items():
    db = next(get_db())
    try:
        items = db.query(LostItem).filter(LostItem.status == 'pending').all()
        
        return jsonify({
            'success': True,
            'items': [{
                'id': item.id,
                'user_id': item.user_id,
                'item_name': item.item_name,
                'category': item.category,
                'description': item.description,
                'location': item.location,
                'lost_time': item.lost_time.isoformat() if item.lost_time else None,
                'status': item.status,
                'created_at': item.created_at.isoformat()
            } for item in items]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/found-items', methods=['POST'])
def create_found_item():
    db = next(get_db())
    try:
        data = request.json
        student_id = data.get('user_id')
        
        if not student_id:
            return jsonify({'success': False, 'error': '学号不能为空'}), 400
        
        user = db.query(User).filter(User.student_id == student_id).first()
        
        if not user:
            user = User(
                student_id=student_id,
                name='用户' + student_id[-4:]
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        
        found_item = FoundItem(
            user_id=user.id,
            item_name=data['item_name'],
            category=data.get('category'),
            description=data.get('description', ''),
            location=data.get('location'),
            found_time=datetime.fromisoformat(data['found_time']) if data.get('found_time') else None
        )
        db.add(found_item)
        db.commit()
        db.refresh(found_item)
        
        return jsonify({
            'success': True,
            'found_item': {
                'id': found_item.id,
                'item_name': found_item.item_name,
                'category': found_item.category,
                'description': found_item.description,
                'location': found_item.location,
                'status': found_item.status
            }
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400
    finally:
        db.close()

@app.route('/api/found-items', methods=['GET'])
def get_found_items():
    db = next(get_db())
    try:
        items = db.query(FoundItem).filter(FoundItem.status == 'pending').all()
        
        return jsonify({
            'success': True,
            'items': [{
                'id': item.id,
                'user_id': item.user_id,
                'item_name': item.item_name,
                'category': item.category,
                'description': item.description,
                'location': item.location,
                'found_time': item.found_time.isoformat() if item.found_time else None,
                'status': item.status,
                'created_at': item.created_at.isoformat()
            } for item in items]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/match', methods=['POST'])
def match_items():
    db = next(get_db())
    try:
        data = request.json
        lost_item_id = data['lost_item_id']
        
        lost_item = db.query(LostItem).filter(LostItem.id == lost_item_id).first()
        if not lost_item:
            return jsonify({'success': False, 'error': 'Lost item not found'}), 404
        
        found_items = db.query(FoundItem).filter(FoundItem.status == 'pending').all()
        
        if not found_items:
            return jsonify({'success': True, 'matches': []})
        
        lost_text = f"{lost_item.item_name} {lost_item.category} {lost_item.description} {lost_item.location}"
        found_texts = [f"{item.item_name} {item.category} {item.description} {item.location}" for item in found_items]
        
        matches = matcher.batch_match(lost_text, found_texts, threshold=0.6)
        
        saved_matches = []
        for match_result in matches[:5]:
            found_item = found_items[match_result['index']]
            
            existing_match = db.query(Match).filter(
                Match.lost_item_id == lost_item_id,
                Match.found_item_id == found_item.id
            ).first()
            
            if not existing_match:
                new_match = Match(
                    lost_item_id=lost_item_id,
                    found_item_id=found_item.id,
                    similarity_score=match_result['similarity']
                )
                db.add(new_match)
                db.commit()
                db.refresh(new_match)
                
                notification = Notification(
                    user_id=lost_item.user_id,
                    match_id=new_match.id,
                    message=f"发现与您的失物'{lost_item.item_name}'可能匹配的招领信息：{found_item.item_name}，相似度：{match_result['similarity']:.2%}"
                )
                db.add(notification)
                db.commit()
                
                saved_matches.append({
                    'match_id': new_match.id,
                    'found_item_id': found_item.id,
                    'item_name': found_item.item_name,
                    'similarity': match_result['similarity']
                })
        
        return jsonify({
            'success': True,
            'matches': saved_matches
        })
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/matches/<int:user_id>', methods=['GET'])
def get_user_matches(user_id):
    db = next(get_db())
    try:
        matches = db.query(Match).join(LostItem).filter(LostItem.user_id == user_id).all()
        
        result = []
        for match in matches:
            found_item = db.query(FoundItem).filter(FoundItem.id == match.found_item_id).first()
            lost_item = db.query(LostItem).filter(LostItem.id == match.lost_item_id).first()
            
            result.append({
                'match_id': match.id,
                'lost_item': {
                    'id': lost_item.id,
                    'item_name': lost_item.item_name,
                    'description': lost_item.description
                },
                'found_item': {
                    'id': found_item.id,
                    'item_name': found_item.item_name,
                    'description': found_item.description
                },
                'similarity': match.similarity_score,
                'status': match.status,
                'created_at': match.created_at.isoformat()
            })
        
        return jsonify({'success': True, 'matches': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/matches/<int:match_id>/confirm', methods=['POST'])
def confirm_match(match_id):
    db = next(get_db())
    try:
        match = db.query(Match).filter(Match.id == match_id).first()
        if not match:
            return jsonify({'success': False, 'error': 'Match not found'}), 404
        
        match.status = 'confirmed'
        
        lost_item = db.query(LostItem).filter(LostItem.id == match.lost_item_id).first()
        found_item = db.query(FoundItem).filter(FoundItem.id == match.found_item_id).first()
        
        if lost_item:
            lost_item.status = 'found'
        if found_item:
            found_item.status = 'returned'
        
        db.commit()
        
        return jsonify({'success': True, 'message': 'Match confirmed successfully'})
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/notifications/<int:user_id>', methods=['GET'])
def get_notifications(user_id):
    db = next(get_db())
    try:
        notifications = db.query(Notification).filter(
            Notification.user_id == user_id
        ).order_by(Notification.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'notifications': [{
                'id': notif.id,
                'message': notif.message,
                'is_read': notif.is_read,
                'created_at': notif.created_at.isoformat()
            } for notif in notifications]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/notifications/<int:notif_id>/read', methods=['PUT'])
def mark_notification_read(notif_id):
    db = next(get_db())
    try:
        notification = db.query(Notification).filter(Notification.id == notif_id).first()
        if not notification:
            return jsonify({'success': False, 'error': 'Notification not found'}), 404
        
        notification.is_read = True
        db.commit()
        
        return jsonify({'success': True, 'message': 'Notification marked as read'})
    except Exception as e:
        db.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

if __name__ == '__main__':
    print("Starting Flask server...")
    print("Loading RNN model...")
    matcher.load_model()
    print("Server ready!")
    app.run(debug=True, host='0.0.0.0', port=5000)
