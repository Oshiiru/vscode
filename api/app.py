from flask import Flask, render_template, request, send_file
import math
import csv
import io
import matplotlib.pyplot as plt
import base64

app = Flask(__name__)

def fix_expression(expr):
    expr = expr.replace('^', '**')
    expr = expr.replace('²', '**2')
    return expr

def pretty_expression(expr):
    return expr.replace('**2', '²')

def f(expr, x, y):
    return eval(expr, {"x": x, "y": y, "math": math})

@app.route("/", methods=["GET", "POST"])
def index():
    steps = []
    error = None
    graph_url = None

    if request.method == "POST":
        try:
            func_raw = request.form["func"]
            func = fix_expression(func_raw)
            pretty_func = pretty_expression(func)

            x0 = float(request.form["x0"])
            y0 = float(request.form["y0"])
            h = float(request.form["h"])
            xn = float(request.form["xn"])

            x = x0
            y = y0

            x_vals = []
            y_vals = []

            steps.append((x, y))

            while x < xn:
                y = y + h * f(func, x, y)
                x = x + h

                x_vals.append(x)
                y_vals.append(y)

                steps.append((x, y))

            # SAVE steps for CSV
            app.config["last_steps"] = steps

            # CREATE GRAPH (no file saving)
            plt.figure()
            plt.plot(x_vals, y_vals, marker='o')
            plt.xlabel("x")
            plt.ylabel("y")
            plt.title("Euler Method Approximation")
            plt.grid()

            img = io.BytesIO()
            plt.savefig(img, format='png')
            img.seek(0)

            graph_url = "data:image/png;base64," + base64.b64encode(img.getvalue()).decode()

            plt.close()

            return render_template(
                "index.html",
                steps=steps,
                func=pretty_func,
                x0=x0, y0=y0, h=h, xn=xn,
                graph=graph_url
            )

        except Exception:
            error = "Invalid input. Please check your equation and values."

    return render_template("index.html", steps=None, error=error)


@app.route("/download")
def download():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["x", "y"])

    for row in app.config.get("last_steps", []):
        writer.writerow(row)

    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="euler_results.csv"
    )



if __name__ == "__main__":
    app.run(debug=True)