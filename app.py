import os
from flask import Flask, render_template, request, redirect, url_for, session
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# In-memory data store (slop tier: no persistence)
listings = [
    {
        'id': '1',
        'title': 'Looking for CS 101 Study Buddy',
        'description': 'I\'m a freshman in Computer Science. Need someone to go over problem sets and practice active recall with. We can meet in the library or on Zoom.',
        'category': 'Study Group',
        'course': 'CS 101',
        'study_method': 'Active Recall',
        'posted_by': 'Alice',
        'interested_count': 2,
        'status': 'open'
    },
    {
        'id': '2',
        'title': 'Math 201 Group Discussion',
        'description': 'Looking for 2-3 people in Math 201 (Calculus III) to form a weekly group discussion. We can work through problems together and explain concepts to each other.',
        'category': 'Study Group',
        'course': 'MATH 201',
        'study_method': 'Group Discussion',
        'posted_by': 'Bob',
        'interested_count': 1,
        'status': 'open'
    },
    {
        'id': '3',
        'title': 'Physics 101 Problem Set Partner',
        'description': 'Struggling with Physics 101 problem sets. Want to pair up with someone who also likes working through problems step-by-step. Active recall style preferred.',
        'category': 'Study Group',
        'course': 'PHYS 101',
        'study_method': 'Problem Sets',
        'posted_by': 'Carol',
        'interested_count': 0,
        'status': 'open'
    },
    {
        'id': '4',
        'title': 'Bio 202: Exam Prep Squad',
        'description': 'Forming a study squad for Bio 202 midterm. We meet twice a week, do active recall sessions and quiz each other. All learning styles welcome, but we focus on memorization and concept mapping.',
        'category': 'Study Group',
        'course': 'BIO 202',
        'study_method': 'Active Recall',
        'posted_by': 'Diana',
        'interested_count': 3,
        'status': 'open'
    },
    {
        'id': '5',
        'title': 'Chem 301: Practice Problems Exchange',
        'description': 'I have a bunch of practice problems for Chem 301. Looking for a partner to swap solutions and explain tricky concepts. We can meet in the chemistry building lounge.',
        'category': 'Study Group',
        'course': 'CHEM 301',
        'study_method': 'Problem Sets',
        'posted_by': 'Eve',
        'interested_count': 1,
        'status': 'open'
    },
    {
        'id': '6',
        'title': 'English 110: Essay Peer Review',
        'description': 'Need someone to swap essays with for English 110. I\'m good at grammar and structure, you can help me with thesis development. In-person or over Google Docs.',
        'category': 'Study Group',
        'course': 'ENG 110',
        'study_method': 'Group Discussion',
        'posted_by': 'Frank',
        'interested_count': 0,
        'status': 'open'
    }
]

# Simple matching algorithm: count course overlap + compatible study methods
compatible_methods = {
    'Active Recall': ['Active Recall', 'Problem Sets'],
    'Group Discussion': ['Group Discussion', 'Problem Sets'],
    'Problem Sets': ['Active Recall', 'Problem Sets', 'Group Discussion']
}

def get_matches(user_courses, user_method):
    """Return listings sorted by match score."""
    scored = []
    for item in listings:
        score = 0
        # Course overlap (max 3 points)
        if item['course'] in user_courses:
            score += 3
        # Study method compatibility (max 2 points)
        if user_method in compatible_methods and item['study_method'] in compatible_methods[user_method]:
            score += 2
        elif user_method == item['study_method']:
            score += 1
        scored.append((score, item))
    scored.sort(reverse=True, key=lambda x: x[0])
    return [item for _, item in scored]

@app.route('/')
def index():
    category_filter = request.args.get('category')
    search_query = request.args.get('q', '').lower()
    
    filtered = listings
    if category_filter:
        filtered = [l for l in filtered if l['category'] == category_filter]
    if search_query:
        filtered = [l for l in filtered if search_query in l['title'].lower() or search_query in l['description'].lower() or search_query in l['course'].lower()]
    
    # If user is logged in (has username in session), show matches
    username = session.get('username')
    if username and request.args.get('view') == 'matches':
        # dummy user data — in real app would come from profile
        user_courses = ['CS 101', 'MATH 201']
        user_method = 'Active Recall'
        filtered = get_matches(user_courses, user_method)
    
    categories = list(set(l['category'] for l in listings))
    return render_template('index.html', listings=filtered, categories=categories, username=username)

@app.route('/items/<item_id>')
def detail(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if not item:
        return 'Listing not found', 404
    return render_template('detail.html', item=item)

@app.route('/post', methods=['GET', 'POST'])
def post():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        course = request.form.get('course')
        study_method = request.form.get('study_method')
        posted_by = session.get('username', 'Anonymous')
        
        new_listing = {
            'id': str(uuid.uuid4()),
            'title': title,
            'description': description,
            'category': category,
            'course': course,
            'study_method': study_method,
            'posted_by': posted_by,
            'interested_count': 0,
            'status': 'open'
        }
        listings.append(new_listing)
        return redirect(url_for('index'))
    
    return render_template('post.html')

@app.route('/items/<item_id>/interested', methods=['POST'])
def interested(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if item and item['status'] == 'open':
        item['interested_count'] += 1
        # In a real app, we'd record who is interested
    return redirect(url_for('detail', item_id=item_id))

@app.route('/items/<item_id>/sold', methods=['POST'])
def mark_sold(item_id):
    item = next((l for l in listings if l['id'] == item_id), None)
    if item:
        item['status'] = 'closed'
    return redirect(url_for('detail', item_id=item_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['username'] = request.form.get('username')
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
