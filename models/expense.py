from models import db
from datetime import datetime

class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    season_id = db.Column(db.Integer, db.ForeignKey('seasons.id'), nullable=False)
    
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    phase = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    unusual = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Expense {self.category}: ₹{self.amount}>"