from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return '''
    <html>
        <body style="font-family: Arial; text-align: center; margin-top: 100px;">
            <h1>🍽️ ServeSmart</h1>
            <p>AI-Based Food Demand Prediction System</p>
            <p style="color: green;">System is running!</p>
        </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)