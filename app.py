import os
from flask import Flask
from models import db
from routes import register_blueprints
from services.excel_importer import import_government_data

def create_app():
    app = Flask(__name__)
    
    # Instance directory setup
    instance_path = os.path.join(app.root_path, 'instance')
    os.makedirs(instance_path, exist_ok=True)
    
    app.config['SECRET_KEY'] = 'dev-secret-key-farm-expense-tracker'
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(instance_path, 'farm_expense.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Bind SQLAlchemy
    db.init_app(app)

    # Register application routes
    register_blueprints(app)

    # Healthcheck route
    @app.route('/health')
    def health_check():
        return {"status": "healthy", "app": "Farm Expense Tracker"}, 200

    with app.app_context():
        # Import models so SQLAlchemy creates tables
        import models.farmer
        import models.season
        import models.expense
        import models.income
        import models.budget
        import models.baseline_budget
        
        db.create_all()

        # Run Excel Importer automatically on startup
        import_government_data()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)