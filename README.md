# Django Blog Application

A feature-rich blog application built with Django that includes user authentication, rich text editing, social sharing, and more.

## Features

- **User Authentication**
  - User registration, login, and logout
  - Profile management with avatar support
  - Password reset functionality

- **Blog Features**
  - Create, read, update, and delete blog posts
  - Rich text editing with CKEditor
  - Categories and tags for better organization
  - Search functionality
  - Comments with moderation

- **User Experience**
  - Responsive design that works on all devices
  - User dashboard with activity summary
  - Clean and intuitive interface

- **Social Features**
  - Social sharing for posts (Twitter, Facebook, LinkedIn, WhatsApp, Email)
  - Copy link functionality
  - Open Graph meta tags for better sharing previews

## Prerequisites

- Python 3.8+
- PostgreSQL (recommended) or SQLite
- pip (Python package manager)
- Node.js and npm (for frontend assets if needed)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd myproject
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root with the following variables:
   ```
   DEBUG=True
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=postgres://username:password@localhost:5432/dbname
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

5. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## Project Structure

```
myproject/
├── mainapp/                 # Main application
│   ├── migrations/          # Database migrations
│   ├── static/              # Static files (CSS, JS, images)
│   ├── templates/           # HTML templates
│   ├── __init__.py
│   ├── admin.py             # Admin configuration
│   ├── apps.py
│   ├── forms.py             # Form definitions
│   ├── models.py            # Database models
│   ├── tests.py             # Test cases
│   ├── urls.py              # Application URLs
│   └── views.py             # View functions
├── myproject/               # Project configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py
├── .env.example             # Example environment variables
├── .gitignore
├── manage.py                # Django management script
├── README.md                # This file
└── requirements.txt         # Python dependencies
```

## Deployment

### Production Deployment

1. **Set up a production-ready database**
   - For PostgreSQL:
     ```bash
     sudo apt update
     sudo apt install postgresql postgresql-contrib
     sudo -u postgres createdb myproject_db
     sudo -u postgres createuser --pwprompt myproject_user
     ```

2. **Install Gunicorn**
   ```bash
   pip install gunicorn
   ```

3. **Install Nginx**
   ```bash
   sudo apt install nginx
   ```

4. **Configure Nginx**
   Create a new configuration file at `/etc/nginx/sites-available/myproject`:
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com www.yourdomain.com;

       location = /favicon.ico { access_log off; log_not_found off; }
       
       location /static/ {
           root /path/to/your/project/root;
       }

       location /media/ {
           root /path/to/your/project/root;
       }

       location / {
           include proxy_params;
           proxy_pass http://unix:/run/gunicorn.sock;
       }
   }
   ```

5. **Enable the site**
   ```bash
   sudo ln -s /etc/nginx/sites-available/myproject /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **Set up Gunicorn service**
   Create a systemd service file at `/etc/systemd/system/gunicorn.service`:
   ```ini
   [Unit]
   Description=gunicorn daemon
   After=network.target

   [Service]
   User=yourusername
   Group=www-data
   WorkingDirectory=/path/to/your/project/root
   ExecStart=/path/to/venv/bin/gunicorn --access-logfile - --workers 3 --bind unix:/run/gunicorn.sock myproject.wsgi:application

   [Install]
   WantedBy=multi-user.target
   ```

7. **Start and enable Gunicorn**
   ```bash
   sudo systemctl start gunicorn
   sudo systemctl enable gunicorn
   ```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG` | Enable debug mode | `False` |
| `SECRET_KEY` | Django secret key | (generated) |
| `DATABASE_URL` | Database connection URL | `sqlite:///db.sqlite3` |
| `ALLOWED_HOSTS` | List of allowed hosts | `['*']` in development |
| `EMAIL_BACKEND` | Email backend | `django.core.mail.backends.console.EmailBackend` |

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Django](https://www.djangoproject.com/) - The web framework used
- [Bootstrap](https://getbootstrap.com/) - Frontend framework
- [CKEditor](https://ckeditor.com/) - Rich text editor
- [Font Awesome](https://fontawesome.com/) - Icons
