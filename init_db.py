from app import app, db, init_skills

# Create all tables
with app.app_context():
    db.create_all()
    init_skills()
    print("Database initialized successfully!")
    print("Default skills added to the database.")
