from models import db
from datetime import datetime

class Income(db.Model):
    __tablename__ = 'incomes'

    id = db.Column(db.Integer, primary_key=True)
    season_id = db.Column(db.Integer, db.ForeignKey('seasons.id'), nullable=False)
    
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    product = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.String(50), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<Income {self.product}: ₹{self.amount}>"