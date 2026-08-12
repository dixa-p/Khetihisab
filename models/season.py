from models import db

class Season(db.Model):
    __tablename__ = 'seasons'

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('farmers.id'), nullable=False)
    
    crop = db.Column(db.String(100), nullable=False)
    season_name = db.Column(db.String(50), nullable=False)  # e.g., Kharif, Rabi, Summer
    year = db.Column(db.Integer, nullable=False)
    state = db.Column(db.String(100), nullable=False)
    land_area_acres = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='ACTIVE')  # ACTIVE / COMPLETED

    # Relationships
    expenses = db.relationship('Expense', backref='season', lazy=True, cascade="all, delete-orphan")
    incomes = db.relationship('Income', backref='season', lazy=True, cascade="all, delete-orphan")
    budgets = db.relationship('Budget', backref='season', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Season {self.crop} ({self.year}) - {self.land_area_acres} Acres>"