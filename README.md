# Barivara - Property Rental Management System

A comprehensive Django-based property rental management platform that connects property owners with tenants, featuring real-time communication, payment integration, and property reviews.

## 🏠 Features

### For Property Owners
- **Property Listings**: List properties with multiple types (Family Rent, Student Rent, Sale, Real Estate, Studio Apartment)
- **Property Management**: Upload multiple images, videos, and detailed property information
- **Rental Request Management**: Review and approve/reject rental requests from tenants
- **Real-time Chat**: Communicate with potential tenants through built-in chat system
- **Transaction Tracking**: Monitor all payment transactions
- **Review Management**: View and manage property reviews

### For Tenants
- **Property Search**: Browse and search available properties
- **Rental Requests**: Submit rental requests for desired properties
- **Chat with Owners**: Direct messaging with property owners
- **Payment Integration**: Secure payment processing with SSLCommerz
- **Booking Management**: Track rental bookings and history
- **Property Reviews**: Rate and review properties after rental

### For Roommate Seekers
- **Roommate Posts**: Create and browse roommate matching posts
- **Applications**: Apply to become roommates with others
- **Roommate Chat**: Dedicated chat system for roommate connections

### Core Features
- **User Authentication**: Secure registration and login system with role-based access (Owner, Tenant, Admin)
- **Notifications**: Real-time notification system for all important events
- **Payment System**: Integrated SSLCommerz payment gateway for advance payments
- **Admin Dashboard**: Comprehensive superadmin panel for platform management
- **Responsive Design**: Mobile-friendly interface
- **Media Management**: Support for property images and videos

## 🛠️ Technology Stack

- **Framework**: Django 5.2.8
- **Database**: SQLite (Development) / PostgreSQL (Production Ready)
- **API**: Django REST Framework 3.16.1
- **Payment Gateway**: SSLCommerz
- **File Storage**: Django Media Files with Pillow for image processing
- **Static Files**: WhiteNoise 6.11.0
- **Environment Management**: django-environ

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd barivara
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv myenv
myenv\Scripts\activate

# Linux/Mac
python3 -m venv myenv
source myenv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
SSLCOMMERZ_IS_SANDBOX=True
SSLCOMMERZ_STORE_ID=your-store-id
SSLCOMMERZ_STORE_PASSWORD=your-store-password
```

### 5. Database Setup
```bash
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### 8. Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to access the application.

## 📁 Project Structure

```
barivara/
├── authentication/          # User authentication & management
├── barivara/               # Project settings & configuration
├── barivara_management/    # Core rental management app
├── superadmin/             # Admin dashboard
├── media/                  # User uploaded files
│   ├── home_images/
│   └── profile_pictures/
├── static/                 # Static assets
│   ├── css/
│   ├── js/
│   └── img/
├── templates/              # HTML templates
├── manage.py
├── requirements.txt
└── db.sqlite3
```

## 📦 Database Models

### Key Models
- **User**: Custom user model with roles (Owner, Tenant, Admin)
- **Home**: Property listings with details and images
- **RentalRequest**: Tenant rental applications
- **Booking**: Confirmed rental bookings
- **ChatMessage**: Real-time messaging between users
- **Notification**: System notifications
- **PropertyReview**: Property ratings and reviews
- **RoommatePost**: Roommate seeking posts
- **Transaction**: Payment transaction records

## 🔑 User Roles

1. **Property Owner**
   - Can list properties
   - Manage rental requests
   - Chat with tenants
   - View earnings and transactions

2. **Tenant**
   - Browse properties
   - Submit rental requests
   - Make payments
   - Leave reviews

3. **Super Admin**
   - Full platform access
   - User management
   - Content moderation
   - System configuration

## 💾 Database Backup

Use the included backup script to create database backups:

```bash
python backup_db.py
```

This creates:
- JSON backup (portable, can be used with loaddata)
- SQLite file backup (direct database copy)
- Automatic cleanup of old backups (keeps last 10)

Backups are stored in the `backups/` directory.

## 🧪 Testing

Run the test suite:
```bash
python manage.py test
```

Test specific apps:
```bash
python manage.py test authentication
python manage.py test barivara_management
```

## 🚢 Deployment

### Environment Variables for Production
Update your `.env` file:
```env
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SECRET_KEY=your-production-secret-key
SSLCOMMERZ_IS_SANDBOX=False
```

### Static Files
```bash
python manage.py collectstatic --noinput
```

### Database Migration
For production, consider using PostgreSQL:
```bash
pip install psycopg2-binary
# Update DATABASES in settings.py
python manage.py migrate
```

## 📱 API Endpoints

The project includes REST API endpoints via Django REST Framework:
- Property listings
- Rental requests
- User authentication
- Notifications

## 🔒 Security Features

- CSRF protection enabled
- Secure password hashing
- Role-based access control
- SQL injection prevention through Django ORM
- XSS protection with template escaping
- Secure payment processing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Support

For support, email support@barivara.com or open an issue in the repository.

## 🗺️ Roadmap

- [ ] Mobile app development
- [ ] Advanced search filters
- [ ] Property comparison feature
- [ ] Virtual property tours
- [ ] Multi-language support
- [ ] Email notifications
- [ ] SMS notifications integration
- [ ] Advanced analytics dashboard
- [ ] Document management for tenancy agreements
- [ ] Maintenance request system

## 📊 Development Status

Current Version: 1.0.0 (Development)

---

**Note**: This project is under active development. Features and documentation may change.
