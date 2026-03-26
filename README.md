# Madad Kar Foundation

Welcome to the **Madad Kar Foundation** project repository! This is a Flask-based web application designed to support the foundation's operations, including managing donations, volunteer registrations, blogs, and awareness drives.

## Features
- **User Authentication**: Secure login and registration for users and administrators.
- **Admin Dashboard**: A comprehensive dashboard to manage activities, users, and content.
- **Donations**: Facilitates online donations to support the foundation's causes.
- **Volunteer Management**: Allows users to register as volunteers and participate in drives.
- **Blogs & Updates**: Keeps the community informed about the latest news and updates.

## Project Structure
- `app/`: Contains the core application logic, routes, models, and extensions.
- `app/static/`: Houses static files like CSS, JS, and images.
- `app/templates/`: Jinja2 HTML templates for the frontend.
- `requirements.txt`: Lists all Python dependencies required to run the application.
- `run.py`: The entry point script to start the Flask development server.

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Taaaruunnn/Madad-Kar-Foundation.git
   cd Madad-Kar-Foundation
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r "madad kar foundation/requirements.txt"
   ```

4. **Environment Variables**:
   Create a `.env` file in the root directory and add any necessary environment variables (e.g., Database URI, Secret Key).

5. **Run the application**:
   ```bash
   python "madad kar foundation/run.py"
   ```

## Contributing
Contributions are always welcome! Please feel free to submit a Pull Request.

## License
MIT License
