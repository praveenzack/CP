# Flask PostgreSQL Performance Analytics Tool

This project is a web application built with Flask that provides performance analytics for PostgreSQL databases. It integrates with the Claude API to allow users to generate custom reports using natural language queries.

## Features

- Custom reports page with a time picker
- Natural language query capabilities using the Claude API
- PostgreSQL database connection for performance data retrieval

## Project Structure

```
flask-postgres-analytics
├── app
│   ├── __init__.py
│   ├── models
│   │   ├── __init__.py
│   │   └── database.py
│   ├── routes
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── reports.py
│   ├── services
│   │   ├── __init__.py
│   │   ├── claude_api.py
│   │   └── analytics.py
│   ├── templates
│   │   ├── base.html
│   │   ├── index.html
│   │   └── reports.html
│   └── static
│       ├── css
│       │   └── style.css
│       └── js
│           └── app.js
├── config.py
├── requirements.txt
├── run.py
└── README.md
```

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd flask-postgres-analytics
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

4. Configure the application:
   - Update `config.py` with your PostgreSQL connection details and Claude API keys.

## Running the Application

To start the Flask application, run:
```
python run.py
```

The application will be available at `http://127.0.0.1:5000`.

## Usage

- Navigate to the home page to access the reports section.
- Use the time picker to select the desired timeframe for your report.
- Enter your query in natural language to retrieve performance analytics.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License.