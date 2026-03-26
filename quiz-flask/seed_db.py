"""
Database initialization and seed data script.
Run this to populate the database with sample quizzes and badges.
"""
from app import create_app
from models import db, Quiz, Question, Badge

def seed_database():
    """Populate database with sample data."""
    app = create_app()
    
    with app.app_context():
        # Create badges
        badges = [
            Badge(
                name='First Quiz',
                description='Complete your first quiz',
                icon='trophy',
                condition_type='quizzes_completed',
                condition_value=1
            ),
            Badge(
                name='Quiz Enthusiast',
                description='Complete 5 quizzes',
                icon='star',
                condition_type='quizzes_completed',
                condition_value=5
            ),
            Badge(
                name='High Scorer',
                description='Score 80% or higher on any quiz',
                icon='lightning',
                condition_type='high_score',
                condition_value=80
            ),
            Badge(
                name='Quiz Master',
                description='Complete 10 quizzes',
                icon='award',
                condition_type='quizzes_completed',
                condition_value=10
            ),
            Badge(
                name='Speed Demon',
                description='Complete a quiz in under 2 minutes',
                icon='rocket',
                condition_type='speed',
                condition_value=120
            ),
        ]
        
        for badge in badges:
            existing = Badge.query.filter_by(name=badge.name).first()
            if not existing:
                db.session.add(badge)
        
        db.session.commit()
        
        # Create sample quizzes
        quizzes_data = [
            {
                'title': 'Python Basics',
                'description': 'Test your knowledge of Python programming fundamentals including syntax, data types, and basic operations.',
                'category': 'Programming',
                'time_limit': 10,
                'questions': [
                    {
                        'question': 'What is the correct way to create a variable in Python?',
                        'options': ['var x = 5', 'x = 5', 'int x = 5', 'let x = 5'],
                        'correct': 'B'
                    },
                    {
                        'question': 'Which of the following is a valid Python data type?',
                        'options': ['int', 'number', 'decimal', 'character'],
                        'correct': 'A'
                    },
                    {
                        'question': 'How do you start a comment in Python?',
                        'options': ['//', '/*', '#', '--'],
                        'correct': 'C'
                    },
                    {
                        'question': 'What is the output of print(2 ** 3)?',
                        'options': ['6', '8', '9', '5'],
                        'correct': 'B'
                    },
                    {
                        'question': 'Which keyword is used to define a function in Python?',
                        'options': ['function', 'def', 'func', 'define'],
                        'correct': 'B'
                    },
                ]
            },
            {
                'title': 'JavaScript Essentials',
                'description': 'Evaluate your JavaScript skills covering variables, functions, DOM manipulation, and ES6 features.',
                'category': 'Web Development',
                'time_limit': 8,
                'questions': [
                    {
                        'question': 'Which keyword declares a block-scoped variable in JavaScript?',
                        'options': ['var', 'let', 'const', 'Both let and const'],
                        'correct': 'D'
                    },
                    {
                        'question': 'What does DOM stand for?',
                        'options': ['Document Object Model', 'Data Object Model', 'Document Oriented Model', 'Data Oriented Model'],
                        'correct': 'A'
                    },
                    {
                        'question': 'How do you write a single-line comment in JavaScript?',
                        'options': ['<!-- -->', '# comment', '// comment', '/* comment */'],
                        'correct': 'C'
                    },
                    {
                        'question': 'Which method adds an element to the end of an array?',
                        'options': ['append()', 'push()', 'add()', 'insert()'],
                        'correct': 'B'
                    },
                    {
                        'question': 'What is the result of typeof null?',
                        'options': ['null', 'undefined', 'object', 'NaN'],
                        'correct': 'C'
                    },
                ]
            },
            {
                'title': 'SQL Fundamentals',
                'description': 'Test your database skills including queries, joins, and data manipulation with SQL.',
                'category': 'Database',
                'time_limit': 12,
                'questions': [
                    {
                        'question': 'Which SQL statement is used to extract data from a database?',
                        'options': ['GET', 'SELECT', 'EXTRACT', 'QUERY'],
                        'correct': 'B'
                    },
                    {
                        'question': 'Which clause is used to filter grouped data?',
                        'options': ['WHERE', 'FILTER', 'HAVING', 'GROUP BY'],
                        'correct': 'C'
                    },
                    {
                        'question': 'What does PRIMARY KEY enforce?',
                        'options': ['Unique values only', 'No null values', 'Both unique and not null', 'Auto increment'],
                        'correct': 'C'
                    },
                    {
                        'question': 'Which join returns all rows when there is a match in either table?',
                        'options': ['INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'FULL OUTER JOIN'],
                        'correct': 'D'
                    },
                    {
                        'question': 'What is the default sort order of ORDER BY?',
                        'options': ['Descending', 'Ascending', 'Random', 'None'],
                        'correct': 'B'
                    },
                ]
            },
            {
                'title': 'General Knowledge',
                'description': 'A fun mix of trivia questions covering science, history, geography, and more!',
                'category': 'General',
                'time_limit': 15,
                'questions': [
                    {
                        'question': 'What is the capital of Australia?',
                        'options': ['Sydney', 'Melbourne', 'Canberra', 'Perth'],
                        'correct': 'C'
                    },
                    {
                        'question': 'Which planet is known as the Red Planet?',
                        'options': ['Venus', 'Mars', 'Jupiter', 'Saturn'],
                        'correct': 'B'
                    },
                    {
                        'question': 'What is the largest ocean on Earth?',
                        'options': ['Atlantic', 'Indian', 'Arctic', 'Pacific'],
                        'correct': 'D'
                    },
                    {
                        'question': 'In what year did World War II end?',
                        'options': ['1943', '1944', '1945', '1946'],
                        'correct': 'C'
                    },
                    {
                        'question': 'What is the chemical symbol for gold?',
                        'options': ['Go', 'Gd', 'Au', 'Ag'],
                        'correct': 'C'
                    },
                ]
            },
        ]
        
        from models import User
        admin = User.query.filter_by(email='admin@quiz.com').first()
        
        if admin:
            for quiz_data in quizzes_data:
                existing_quiz = Quiz.query.filter_by(title=quiz_data['title']).first()
                if not existing_quiz:
                    quiz = Quiz(
                        title=quiz_data['title'],
                        description=quiz_data['description'],
                        category=quiz_data['category'],
                        time_limit=quiz_data['time_limit'],
                        created_by=admin.id
                    )
                    db.session.add(quiz)
                    db.session.flush()
                    
                    for idx, q_data in enumerate(quiz_data['questions']):
                        question = Question(
                            quiz_id=quiz.id,
                            question_text=q_data['question'],
                            option_a=q_data['options'][0],
                            option_b=q_data['options'][1],
                            option_c=q_data['options'][2],
                            option_d=q_data['options'][3],
                            correct_answer=q_data['correct'],
                            points=10,
                            order=idx
                        )
                        db.session.add(question)
            
            db.session.commit()
            print('Database seeded successfully!')
        else:
            print('Admin user not found. Run the app first.')

if __name__ == '__main__':
    seed_database()
