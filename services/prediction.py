import numpy as np
from sklearn.linear_model import LinearRegression
from models import db
from models.season import Season
from models.expense import Expense

def predict_next_season_spending(farmer_id):
    seasons = Season.query.filter_by(farmer_id=farmer_id).order_by(Season.year.asc(), Season.id.asc()).all()

    if len(seasons) < 2:
        return {
            "has_sufficient_data": False,
            "message": "Not enough past seasons to make a reliable prediction yet. At least 2 recorded seasons are needed.",
            "predicted_total": None,
            "historical_count": len(seasons)
        }

    X = []
    y = []

    for index, season in enumerate(seasons, start=1):
        expenses = Expense.query.filter_by(season_id=season.id).all()
        total_spent = sum(e.amount for e in expenses)
        X.append([index])
        y.append(total_spent)

    X_arr = np.array(X)
    y_arr = np.array(y)

    model = LinearRegression()
    model.fit(X_arr, y_arr)

    next_season_index = np.array([[len(seasons) + 1]])
    prediction = model.predict(next_season_index)[0]
    predicted_total = max(0.0, round(float(prediction), 2))

    return {
        "has_sufficient_data": True,
        "message": f"Based on your past {len(seasons)} seasons, here is your expected spending for the next season.",
        "predicted_total": predicted_total,
        "historical_count": len(seasons)
    }