import azure.functions as func
import json
import time
import math

def numerical_integration(lower, upper, N):
    dx = (upper - lower) / N
    total_area = 0
    for i in range(N):
        total_area += math.sin(lower + i * dx) * dx
    return total_area

app = func.FunctionApp()

@app.route(route="numericalintegralservice/{lower}/{upper}", auth_level=func.AuthLevel.ANONYMOUS)
def numericalintegral(req: func.HttpRequest) -> func.HttpResponse:

    lower_str = req.route_params.get('lower')
    upper_str = req.route_params.get('upper')

    try:
        lower_val = float(lower_str)
        upper_val = float(upper_str)
    except (ValueError, TypeError):
        return func.HttpResponse(
            f"Error: '{lower_str}' or '{upper_str}' is not a valid number.",
            status_code=400
        )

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
        
    return func.HttpResponse(
        json.dumps({
            "interval_lower": lower_val,
            "interval_upper": upper_val,
            "computations": results_list
        }),
        mimetype="application/json",
        status_code=200
    )
