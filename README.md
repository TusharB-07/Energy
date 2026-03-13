# Energy Forecast Project

This project provides a web interface to forecast energy consumption. It consists of a React frontend and a Python backend with a machine learning model.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Docker and Docker Compose:** For the containerized setup.
- **Node.js and npm:** For the manual frontend setup.
- **Python 3.12:** For the manual backend setup.

You will also need an API key from [OpenWeatherMap](https://openweathermap.org/api) to fetch weather data.

## Docker Setup (Recommended)

This is the easiest way to get the project running.

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/TusharB-07/Energy.git
    cd energy-forecast
    ```

2.  **Build and run with Docker Compose:**
    ```bash
    docker-compose up --build
    ```

3.  **Access the application:**
    -   Frontend: [http://localhost:3000](http://localhost:3000)
    -   Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)

## Environment Setup

Create a `.env` file in the `energy-forecast` directory and add your OpenWeatherMap API key:
```
OPENWEATHER_API_KEY=your_api_key
```

## Manual Setup

**Note:** Before running the manual setup, make sure you have created the `.env` file as described in the Environment Setup section.

If you prefer to run the project without Docker, follow these steps.

### Backend Setup

**macOS/Linux:**

1.  **Create and activate a virtual environment:**
    ```bash
    python3.12 -m venv venv
    source venv/bin/activate
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r backend/requirements.txt
    ```

3.  **Generate data and train the model:**
    ```bash
    python backend/data/generate_synthetic_data.py
    python backend/train.py
    ```

4.  **Run the backend server:**
    ```bash
    uvicorn backend.main:app --host 0.0.0.0 --port 8000
    ```

**Windows:**

1.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r backend\requirements.txt
    ```

3.  **Generate data and train the model:**
    ```bash
    python backend\data\generate_synthetic_data.py
    python backend\train.py
    ```

4.  **Run the backend server:**
    ```bash
    uvicorn backend.main:app --host 0.0.0.0 --port 8000
    ```

### Frontend Setup

1.  **Navigate to the frontend directory:**
    ```bash
    cd frontend
    ```

2.  **Install dependencies:**
    ```bash
    npm install
    ```

3.  **Start the frontend development server:**
    ```bash
    npm start
    ```

The frontend will be available at [http://localhost:3000](http://localhost:3000).