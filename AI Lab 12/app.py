
from flask import Flask, render_template, request
import pandas as pd
import joblib

app = Flask(__name__)

# Load the saved model
model = joblib.load('student_grade_model.pkl')

# Load the dataset
data = pd.read_csv('student_data.csv')

# Target column
target = 'G3'

# Get all input feature names
feature_columns = [col for col in data.columns if col != target]

# Identify categorical and numerical columns
categorical_columns = data[feature_columns].select_dtypes(
    include=['object']
).columns.tolist()

numeric_columns = [
    col for col in feature_columns
    if col not in categorical_columns
]

# Get the exact feature order used during training
model_features = model.feature_names_in_

# Prepare form fields
fields = []

for column in feature_columns:

    if column in categorical_columns:

        options = sorted(
            data[column].dropna().astype(str).unique().tolist()
        )

        fields.append({
            'name': column,
            'label': column.replace('_', ' ').title(),
            'type': 'select',
            'options': options
        })

    else:

        fields.append({
            'name': column,
            'label': column.replace('_', ' ').title(),
            'type': 'number',
            'options': []
        })


@app.route('/', methods=['GET', 'POST'])
def home():

    prediction = None
    error = None

    if request.method == 'POST':

        try:

            input_values = {}

            # Get values from the HTML form
            for column in feature_columns:

                value = request.form.get(column, '').strip()

                if value == '':
                    raise ValueError(
                        'Please fill in all fields.'
                    )

                if column in categorical_columns:

                    allowed_values = (
                        data[column].dropna().astype(str).unique()
                    )

                    if value not in allowed_values:
                        raise ValueError(
                            'Invalid value for ' + column
                        )

                    input_values[column] = value

                else:

                    input_values[column] = float(value)

            # Convert input into a DataFrame
            input_data = pd.DataFrame(
                [input_values],
                columns=feature_columns
            )

            # Apply the same encoding used in Lab 11
            input_data = pd.get_dummies(
                input_data,
                drop_first=True,
                dtype=int
            )

            # Match the exact training feature names and order
            input_data = input_data.reindex(
                columns=model_features,
                fill_value=0
            )

            # Predict the final grade
            result = model.predict(input_data)

            prediction = round(float(result[0]), 2)

        except ValueError as e:

            error = str(e)

        except Exception:

            error = 'Something went wrong. Please check your inputs.'

    return render_template(
        'index.html',
        fields=fields,
        prediction=prediction,
        error=error
    )


if __name__ == '__main__':
    app.run(debug=True)
