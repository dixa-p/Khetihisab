from models import db

class BaselineBudget(db.Model):
    __tablename__ = 'baseline_budgets'

    id = db.Column(db.Integer, primary_key=True)
    crop = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    year = db.Column(db.String(50), nullable=False, default="2021-22")
    a1_cost_per_hectare = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(255), nullable=False, default="DA&FW Govt of India 2021-22")

    components = db.relationship('BaselineBudgetComponent', backref='baseline', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<BaselineBudget {self.crop} ({self.state}) - A1: ₹{self.a1_cost_per_hectare}/Ha>"


class BaselineBudgetComponent(db.Model):
    __tablename__ = 'baseline_budget_components'

    id = db.Column(db.Integer, primary_key=True)
    baseline_budget_id = db.Column(db.Integer, db.ForeignKey('baseline_budgets.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    source_category = db.Column(db.String(100), nullable=False)
    cost_per_hectare = db.Column(db.Float, nullable=False)
    year = db.Column(db.String(50), nullable=False, default="2021-22")

    def __repr__(self):
        return f"<BaselineComponent {self.category} ({self.source_category}): ₹{self.cost_per_hectare}/Ha>"