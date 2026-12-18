🤖 AI Python Coding Assistant

An AI-powered Python Coding Assistant built using Python, Gradio, and Google Gemini API.

This application helps users write, understand, debug, and improve Python programs using Artificial Intelligence.

✨ Features

* Generate Code: Generate Python programs from natural language prompts.
* Explain Code: Understand Python code with simple explanations.
* Debug Code: Identify errors and get suggestions to fix them.
* User-Friendly Interface: Easy-to-use web interface powered by Gradio.
* AI Integration: Uses Google Gemini API for intelligent responses.

🛠️ Technologies Used

* Python
* Gradio
* Google Gemini API
* Google AI Studio
* GitHub
* Render

📁 Project Structure

AI-Python-Coding-Assistant/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore

⚙️ Installation and Setup

1. Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate to the Project Folder

cd AI-Python-Coding-Assistant

3. Install Dependencies

pip install -r requirements.txt

4. Configure Gemini API Key

Get your API key from Google AI Studio.

Set the environment variable:

GEMINI_API_KEY=your_api_key_here

Never share or upload your API key publicly.

5. Run the Application

python app.py

Open the local Gradio URL displayed in your terminal.

☁️ Deployment on Render

This project can be deployed using Render.

1. Upload the project files to GitHub.
2. Open Render.
3. Create a new Web Service.
4. Connect your GitHub repository.
5. Set the following commands:

Build Command:

pip install -r requirements.txt

Start Command:

python app.py

6. Add the environment variable:

GEMINI_API_KEY = your_api_key

7. Deploy your application.

Make sure the Gradio application listens on 0.0.0.0 and Render’s assigned PORT.

🎯 Project Objective

The main objective of this project is to make Python programming easier for beginners and students by using Generative AI.

It helps users generate code, understand programming concepts, and solve common coding errors.

👨‍💻 Developer

AI Python Coding Assistant

Developed as a Python and Generative AI project.

📜 License

This project is open-source and available for educational and learning purposes.
