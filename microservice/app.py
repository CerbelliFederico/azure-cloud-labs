from flask import Flask, jsonify
import time
from numerical_integration import numerical_integration

app = Flask(__name__)

@app.route('/numericalintegralservice/<lower>/<upper>')
def integrate_service(lower, upper):
    
    # I manually convert them to floats here
    # This safely handles "0", "0.0", "3.14"
    try:
        lower_val = float(lower)
        upper_val = float(upper)
    except ValueError:
        return f"Error: '{lower}' or '{upper}' is not a valid number."

    Ns = [10, 100, 1000, 10000, 100000, 1000000]
    results_list = []
    
    for N in Ns:
        start_time = time.time()
        
        result = numerical_integration(lower_val, upper_val, N)
        elapsed = time.time() - start_time
        results_list.append({
            "N": N,
            "integral": result,
            "time_seconds": elapsed
        })
        
    return jsonify({
        "interval_lower": lower_val,
        "interval_upper": upper_val,
        "computations": results_list
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
