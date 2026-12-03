import csv
import json
import math
from pathlib import Path

from flask import Flask, jsonify, request


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)

with (BASE_DIR / 'model.json').open('r', encoding='utf-8') as model_file:
    model = json.load(model_file)


def parse_positive_int(name):
    value = request.args.get(name)
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@app.route('/predict', methods=['GET'])
def predict():
    day_of_week = parse_positive_int('day_of_week')
    airport_id = parse_positive_int('airport_id')

    if day_of_week is None or not 1 <= day_of_week <= 7:
        return jsonify({'error': 'day_of_week must be an integer from 1 to 7'}), 400
    if airport_id is None or airport_id <= 0:
        return jsonify({'error': 'airport_id must be a positive integer'}), 400

    score = model['intercept'][0]
    for coefficient, feature in zip(model['coefficients'][0], (day_of_week, airport_id)):
        score += coefficient * feature

    delay = 1 / (1 + math.exp(-score))
    certainty = max(delay, 1 - delay)
    return jsonify({'certainty': certainty, 'delay': delay})


@app.route('/airports', methods=['GET'])
def airports():
    airport_list = []
    with (BASE_DIR / 'airports.csv').open('r', encoding='utf-8', newline='') as airport_file:
        for row in csv.DictReader(airport_file):
            try:
                airport_id = int(row['OriginAirportID'])
                airport_name = row['OriginAirportName'].strip()
            except (KeyError, TypeError, ValueError):
                continue
            if airport_name:
                airport_list.append({'id': airport_id, 'name': airport_name})

    return jsonify(sorted(airport_list, key=lambda airport: airport['name']))


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)