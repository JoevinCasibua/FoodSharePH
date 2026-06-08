# FoodSharePH: AI-Powered Food Waste Reduction System 🍃

FoodSharePH is a comprehensive web platform designed to tackle food waste by connecting local food businesses (donors) with charities and community kitchens (recipients). It utilizes Machine Learning to predict food demand and Geolocation (Leaflet.js) to instantly match surplus food with nearby organizations.

## 🌟 Key Features

* **3-Tier Role Architecture**: 
  * **System Admin**: Manages the platform, views global waste reduction analytics, approves new accounts, and oversees food requests.
  * **Donor (e.g., Bakeries)**: Lists surplus inventory and fulfills incoming food requests.
  * **Recipient (e.g., Charities)**: Views available food nearby on an interactive map and submits urgent Food Requests.
* **AI Demand Prediction**: Uses a Scikit-Learn Random Forest model to analyze simulated historical sales data and predict future demand.
* **Geolocation Matching**: Integrates Leaflet.js maps so charities can easily find verified donors in their vicinity.
* **Modern UI/UX**: Built with Bootstrap 5, featuring smooth animations, custom gradients, and role-specific dashboards.

## 💻 Tech Stack
* **Frontend**: HTML5, CSS3 (Bootstrap 5, Custom CSS, FontAwesome), JavaScript (Leaflet.js)
* **Backend**: Python, Flask
* **Database**: SQLite (via Flask-SQLAlchemy)
* **Machine Learning**: Scikit-Learn, Pandas, NumPy

## 🔑 Demo Accounts
The system automatically generates mock data and accounts on the first run. All passwords are **`password`**:

| Role | Username |
| :--- | :--- |
| **System Admin** | `admin` |
| **Donor (Bakery)** | `bakery` |
| **Recipient (Charity)** | `charity` |

---

## 🚀 How to Run the Application Locally

Follow these steps to run the application in your own terminal (PowerShell or Command Prompt):

### 1. Open your terminal and navigate to the project folder:
```powershell
cd c:\Users\jayja\Downloads\here\startup\anything\FoodSharePH
```

### 2. Activate the Virtual Environment:
The project uses a Python virtual environment to manage dependencies. You must activate it before running the app.
```powershell
.\venv\Scripts\activate
```
*(You should see `(venv)` appear at the beginning of your terminal prompt).*

### 3. (Optional) Re-train the Machine Learning Model:
If you want to re-generate the synthetic dataset and train the Random Forest model:
```powershell
python ml_model.py
```

### 4. Start the Flask Server:
Run the main application file:
```powershell
python app.py
```

### 5. View the App:
Once the terminal says `* Running on http://127.0.0.1:5000`, open your web browser and go to:
**[http://127.0.0.1:5000](http://127.0.0.1:5000)**

To stop the server at any time, go back to your terminal and press `CTRL + C`.
