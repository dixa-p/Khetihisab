from models import db

class Budget(db.Model):
    __tablename__ = 'budgets'

    id = db.Column(db.Integer, primary_key=True)
    season_id = db.Column(db.Integer, db.ForeignKey('seasons.id'), nullable=False)
    
    a1_cost_per_hectare = db.Column(db.Float, nullable=False)
    hectares = db.Column(db.Float, nullable=False)
    initial_estimated_budget = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(255), nullable=False)

    def __repr__(self):
        return f"<Budget Season {self.season_id}: ₹{self.initial_estimated_budget}>"