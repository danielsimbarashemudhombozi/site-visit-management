# Site Visit Manager

A Django-based web application for managing venue site visits and staff assignments. This system allows administrators to manage venues, assign site visits to staff members, and track the completion of venue inspection checklists.

## Features

- **Venue Management**: Create and manage venues with detailed information
- **Staff Management**: Manage staff members with role-based access
- **Site Visit Assignment**: Assign site visits to staff members
- **Checklist System**: Comprehensive checklist for venue inspections
- **Email Notifications**: Automatic email notifications for assignment
- **REST API**: Full REST API with Swagger documentation
- **Admin Panel**: Django admin interface for easy management
- **Authentication**: Built-in authentication system

## Technology Stack

- **Backend**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Documentation**: drf-yasg (Swagger)
- **Database**: SQLite (default)
- **Authentication**: Django's built-in authentication

## Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd site_visit_manager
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

4. **Environment Variables** (Optional)
   Create a `.env` file in the project root:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   
   # Email settings (optional)
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_USE_TLS=True
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-app-password
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Admin Panel: http://127.0.0.1:8000/admin/
   - API Documentation: http://127.0.0.1:8000/swagger/
   - ReDoc Documentation: http://127.0.0.1:8000/redoc/

## API Endpoints

### Authentication
- All API endpoints require authentication
- Use Django session authentication or basic authentication
- Create staff accounts through the admin panel or API

### Venues API
```
GET    /api/venues/                 # List all venues
POST   /api/venues/                 # Create new venue
GET    /api/venues/{id}/            # Get specific venue
PUT    /api/venues/{id}/            # Update venue
DELETE /api/venues/{id}/            # Delete venue
POST   /api/venues/bulk_status_update/  # Bulk status update
GET    /api/venues/{id}/site_visits/    # Get venue's site visits
```

### Staff API
```
GET    /api/staff/                  # List all staff
POST   /api/staff/                  # Create new staff member
GET    /api/staff/{id}/             # Get specific staff member
PUT    /api/staff/{id}/             # Update staff member
DELETE /api/staff/{id}/             # Delete staff member
GET    /api/staff/{id}/site_visits/ # Get staff's site visits
POST   /api/staff/{id}/activate/    # Activate staff member
POST   /api/staff/{id}/deactivate/  # Deactivate staff member
GET    /api/staff/statistics/       # Get staff statistics
```

### Site Visits API
```
GET    /api/sitevisits/                    # List all site visits
POST   /api/sitevisits/                    # Create new site visit
GET    /api/sitevisits/{id}/               # Get specific site visit
PUT    /api/sitevisits/{id}/               # Update site visit
DELETE /api/sitevisits/{id}/               # Delete site visit
GET    /api/sitevisits/{id}/form/          # Get checklist form
POST   /api/sitevisits/{id}/complete_checklist/  # Complete checklist
POST   /api/sitevisits/bulk_assign/        # Bulk assign visits
GET    /api/sitevisits/my_visits/          # Get my assigned visits
GET    /api/sitevisits/statistics/         # Get visit statistics
```

## Models

### Venue
- Basic venue information (name, location, status, contact details)
- Status tracking (pending, approved, rejected, needs_revisit)
- Contact information for venue representatives

### Staff
- Linked to Django User model
- Role-based access (admin, site_inspector, manager, coordinator)
- Contact information and department assignment

### SiteVisit
- Links venues to assigned staff members
- Comprehensive checklist (power, internet, PA system, accessibility, parking)
- Status tracking (assigned, in_progress, completed, rejected, cancelled)
- Photo upload capability
- Notes and capacity tracking

## Workflow

1. **Admin creates venues** in the system
2. **Admin assigns site visits** to staff members
3. **Staff receives email notification** with form link
4. **Staff completes checklist** using the provided form
5. **System updates venue status** based on checklist results
6. **Admin reviews** completed visits and venue statuses

## Testing with Postman

1. **Import the API collection**:
   - Use the Swagger JSON export: http://127.0.0.1:8000/swagger.json
   - Or manually create requests using the endpoint documentation

2. **Authentication**:
   - Use Basic Auth with your Django username/password
   - Or use session authentication by logging in through the admin panel first

3. **Sample API calls**:

   **Create a venue**:
   ```json
   POST /api/venues/
   {
     "name": "Grand Convention Center",
     "location": "123 Main St, Downtown",
     "contact_person": "John Manager",
     "contact_email": "john@venue.com",
     "contact_phone": "+1234567890"
   }
   ```

   **Assign a site visit**:
   ```json
   POST /api/sitevisits/
   {
     "venue_id": 1,
     "assigned_staff_id": 1,
     "scheduled_date": "2024-01-15T14:00:00Z",
     "notes": "Check all facilities before event"
   }
   ```

   **Complete checklist**:
   ```json
   POST /api/sitevisits/1/complete_checklist/
   {
     "power_available": true,
     "internet_available": true,
     "pa_system_available": true,
     "accessibility_compliant": true,
     "parking_available": true,
     "capacity": 500,
     "notes": "All facilities are in excellent condition"
   }
   ```

## Admin Panel Features

- **Venue Management**: Create, edit, and manage venue information
- **Staff Management**: Manage staff accounts and roles
- **Site Visit Tracking**: Assign visits, track progress, and review results
- **Bulk Actions**: Bulk status updates and email reminders
- **Filtering and Search**: Advanced filtering options for all models
- **Statistics Dashboard**: Overview of system statistics

## Development

### Project Structure
```
site_visit_manager/
├── site_visit_manager/          # Main project directory
├── venues/                      # Venues app
├── staff/                       # Staff management app
├── sitevisits/                 # Site visits app
├── templates/                   # HTML templates
├── media/                      # Uploaded files
├── requirements.txt            # Python dependencies
└── manage.py                   # Django management script
```

### Adding New Features

1. **Models**: Add new fields to existing models or create new models
2. **Serializers**: Update serializers to handle new fields
3. **Views**: Add new API endpoints or modify existing ones
4. **Admin**: Update admin configuration for new fields
5. **Tests**: Add tests for new functionality

### Database Migrations

When modifying models:
```bash
python manage.py makemigrations
python manage.py migrate
```

## Production Deployment

1. **Set DEBUG=False** in settings
2. **Configure proper database** (PostgreSQL recommended)
3. **Set up static file serving**
4. **Configure email backend**
5. **Set secure SECRET_KEY**
6. **Configure ALLOWED_HOSTS**

## Support

For issues and questions:
1. Check the API documentation at `/swagger/`
2. Review the Django admin interface
3. Check server logs for error details
4. Ensure all migrations are applied

## License

This project is licensed under the MIT License.