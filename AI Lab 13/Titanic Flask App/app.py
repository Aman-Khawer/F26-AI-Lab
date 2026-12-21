
from flask import Flask, render_template, request
import pandas as pd
import joblib

app = Flask(__name__)

# Load the saved machine learning model
model = joblib.load('titanic_best_model.pkl')


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():

    try:
        pclass = int(request.form['Pclass'])
        sex = request.form['Sex']
        age = float(request.form['Age'])
        sibsp = int(request.form['SibSp'])
        parch = int(request.form['Parch'])
        fare = float(request.form['Fare'])
        embarked = request.form['Embarked']

        # Validate input values
        if pclass not in [1, 2, 3]:
            raise ValueError

        if sex not in ['male', 'female']:
            raise ValueError

        if embarked not in ['C', 'Q', 'S']:
            raise ValueError

        if age < 0 or sibsp < 0 or parch < 0 or fare < 0:
            raise ValueError

        # Prepare passenger data
        passenger = pd.DataFrame([{
            'Pclass': pclass,
            'Sex': sex,
            'Age': age,
            'SibSp': sibsp,
            'Parch': parch,
            'Fare': fare,
            'Embarked': embarked
        }])

        # Make prediction
        prediction = model.predict(passenger)[0]

        if prediction == 1:
            result = "Predicted: Survived"
        else:
            result = "Predicted: Did Not Survive"

        return render_template('index.html', prediction=result)

    except (ValueError, TypeError):
        return render_template(
            'index.html',
            error="Please enter valid information in all fields."
        )


if __name__ == '__main__':
    app.run(debug=True)
