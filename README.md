🤖 AI Python Coding Assistant

An AI-powered Python Coding Assistant built using Python, Gradio, and Google Gemini API.

This application helps users write, understand, debug, and improve Python programs using Generative AI through an interactive web interface.

✨ Features

* Generate Code: Generate Python programs from natural language prompts.
* Explain Code: Understand Python code with simple explanations.
* Debug Code: Identify programming errors and receive suggestions to fix them.
* Python Code Editor: Write and edit Python programs.
* Run Python Code: Execute Python code and view program output.
* Copy Code: Copy generated code easily.
* Save Python Files: Save your Python programs.
* User-Friendly Interface: Interactive web interface powered by Gradio.
* AI Integration: Intelligent responses using Google Gemini API.

🛠️ Technologies Used

* Python
* Gradio
* Google Gemini API
* Google AI Studio
* Git and GitHub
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

git clone https://github.com/uveldho1927-collab/AI-Python-Coding-Assistant.git

2. Navigate to the Project Folder

cd AI-Python-Coding-Assistant

3. Install Dependencies

pip install -r requirements.txt

4. Configure Gemini API Key

* Visit Google AI Studio.
* Generate your Gemini API key.
* Configure it as an environment variable named GEMINI_API_KEY.

Never publish your API key or commit it to GitHub.

5. Run the Application

python app.py

Open the local Gradio URL displayed in your terminal.

☁️ Deployment on Render

This application can be deployed using Render.

1. Upload the project files to GitHub.
2. Open Render.
3. Create a new Web Service.
4. Connect your GitHub repository.
5. Configure the build command:

pip install -r requirements.txt

6. Configure the start command:

python app.py

7. Add the environment variable:

GEMINI_API_KEY = your_api_key

8. Ensure your Gradio application listens on 0.0.0.0 and Render’s assigned PORT.
9. Deploy the application.

🎯 Project Objective

The main objective of this project is to make Python programming easier for beginners and students by using Generative AI.

It helps users generate code, understand programming concepts, execute Python programs, and solve common coding errors.

🔮 Future Improvements

* Support for additional programming languages.
* Improved code suggestions.
* Enhanced debugging capabilities.
* Additional AI-powered programming tools.

👨‍💻 Developer

Eldho U V

B.Sc. Computer Science Student
IHRD College of Applied Science, Pazhayannur
University of Calicut

* GitHub: uveldho1927-collab
* Portfolio: Visit My Portfolio

📜 License

This project is intended for educational and learning purposes. See the repository’s LICENSE file for applicable license terms.
