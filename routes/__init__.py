from routes.farm_routes import farm_bp
from routes.expense_routes import expense_bp
from routes.income_routes import income_bp
from routes.dashboard_routes import dashboard_bp

def register_blueprints(app):
    app.register_blueprint(farm_bp)
    app.register_blueprint(expense_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(dashboard_bp)
    