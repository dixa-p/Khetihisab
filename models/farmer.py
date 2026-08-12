from models import db

class Farmer(db.Model):
    __tablename__ = 'farmers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)

    # Relationship to seasons
    seasons = db.relationship('Season', backref='farmer', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Farmer {self.name} - {self.state}>"