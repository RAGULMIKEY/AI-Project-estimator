# 🤖 AI Project Estimator

A comprehensive web application that uses AI to generate accurate project estimations including cost, timeline, risk assessment, and team requirements. Built with Django, featuring JWT authentication, user management, and estimation history tracking.

![Django](https://img.shields.io/badge/Django-5.2.10-092E20?style=flat&logo=django)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat)

## ✨ Features

### 🎯 Core Functionality
- **AI-Powered Estimations**: Generate detailed project estimations using Groq AI
- **Comprehensive Analysis**: Get cost breakdowns, timeline phases, risk assessments, and confidence scores
- **Explainability Layer**: Understand how the AI arrived at each estimation with detailed explanations
- **PDF Export**: Download professional PDF reports of your estimations

### 🔐 Authentication & User Management
- **User Registration**: Secure sign-up with email validation
- **JWT Authentication**: Token-based authentication for API access
- **Session Management**: Web-based login/logout functionality
- **Password Security**: Password strength indicators and secure hashing

### 📊 Estimation Management
- **Auto-Save**: Automatically save estimations to your history
- **Estimation History**: View all your past estimations in one place
- **Shareable Links**: Public links to share estimations with others
- **Duplicate Estimations**: Clone existing estimations for variations

### 🎨 User Interface
- **Modern Dark Theme**: Beautiful, responsive dark-themed UI
- **Interactive Forms**: Dynamic form validation and real-time feedback
- **Collapsible Sections**: Organized information display
- **Mobile Responsive**: Works seamlessly on all devices

## 🛠️ Tech Stack

### Backend
- **Django 5.2.10**: Web framework
- **Django REST Framework**: API development
- **JWT Authentication**: Secure token-based auth
- **SQLite/PostgreSQL**: Database support

### AI & Processing
- **Groq API**: AI-powered estimation generation
- **WeasyPrint**: PDF generation
- **ReportLab**: Additional PDF utilities

### Frontend
- **HTML5/CSS3**: Modern web standards
- **JavaScript**: Interactive UI components
- **Responsive Design**: Mobile-first approach

## 📋 Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Groq API key (get one at [groq.com](https://groq.com))

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/RAGULMIKEY/AI-Project-estimator.git
cd AI-project-estimator
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
SECRET_KEY=your_django_secret_key_here
DEBUG=True
```

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Start Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

## 📖 Usage

### Web Interface

1. **Sign Up**: Create an account at `/signin/`
2. **Login**: Access your account at `/login/`
3. **Create Estimation**: Fill out the project details form
4. **View Results**: See detailed AI-generated estimation
5. **View History**: Access all your saved estimations from the home page
6. **Download PDF**: Export estimation reports as PDF

### API Usage

#### Register a User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123",
    "name": "John Doe"
  }'
```

#### Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

#### Create Estimation (Protected)

```bash
curl -X POST http://localhost:8000/api/estimations/create \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "project_type": "AI SaaS Platform",
    "industry": "IT Services",
    "team_size": "5-10",
    "features": ["Feature 1", "Feature 2"]
  }'
```

For complete API documentation, see [backend/API_DOCUMENTATION.md](backend/API_DOCUMENTATION.md)

## 📁 Project Structure

```
AI-project-estimator/
├── ai_project_estimator/      # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── backend/                    # Backend API module
│   ├── auth/                   # Authentication endpoints
│   │   ├── login.py
│   │   ├── register.py
│   │   └── middleware.py
│   ├── estimations/            # Estimation endpoints
│   │   ├── create.py
│   │   ├── list.py
│   │   ├── getById.py
│   │   └── duplicate.py
│   └── API_DOCUMENTATION.md
├── estimator/                  # Main app
│   ├── models.py              # User & Estimation models
│   ├── views.py               # Web views
│   ├── services/              # Business logic
│   │   ├── ai_estimator.py    # AI integration
│   │   ├── input_processor.py
│   │   ├── data_parser.py
│   │   └── pdf_generator.py
│   └── migrations/            # Database migrations
├── templates/                  # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── signin.html
│   ├── login.html
│   ├── estimate.html
│   ├── result.html
│   └── pdf_report.html
├── static/                     # Static files
├── requirements.txt            # Python dependencies
└── manage.py                   # Django management script
```

## 🔒 Security Features

- **Password Hashing**: PBKDF2 algorithm for secure password storage
- **JWT Tokens**: Secure token-based authentication
- **User Isolation**: Users can only access their own estimations
- **Input Validation**: All inputs validated before processing
- **UUID Primary Keys**: Non-sequential identifiers for security
- **CSRF Protection**: Built-in Django CSRF protection

## 🎯 Key Features Explained

### AI Estimation Generation
The system uses Groq AI to analyze project requirements and generate:
- **Cost Estimation**: Detailed cost breakdown by phase
- **Timeline**: Phased timeline with durations
- **Risk Assessment**: Identified risks and mitigation strategies
- **Confidence Score**: AI confidence level in the estimation
- **Team Requirements**: Recommended team composition
- **Tech Stack**: Suggested technologies and tools

### Explainability
Each estimation includes explanations showing:
- How industry selection influenced the estimate
- Impact of team composition
- Missing roles and their effects
- Strong roles that reduced effort

## 🧪 Testing

```bash
# Run Django tests
python manage.py test

# Check for issues
python manage.py check
```

## 📝 API Documentation

Complete API documentation is available at:
- [Backend API Documentation](backend/API_DOCUMENTATION.md)
- [Backend README](backend/README.md)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Groq](https://groq.com) for AI API
- [Django](https://www.djangoproject.com/) for the web framework
- [Django REST Framework](https://www.django-rest-framework.org/) for API development

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

## 🚧 Roadmap

- [ ] Add estimation update/delete endpoints
- [ ] Implement rate limiting
- [ ] Add email notifications
- [ ] Support for multiple AI providers
- [ ] Advanced filtering and search in history
- [ ] Export to Excel/CSV formats
- [ ] Team collaboration features
- [ ] Estimation templates

---

Made with ❤️ by RAGULMIKEY
