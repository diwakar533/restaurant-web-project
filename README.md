# 🍽️ DineFlow – Smart Restaurant Reservation System

A full-stack restaurant reservation application that simplifies table booking, seating allocation and customer check-in through an interactive web interface.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

## 🌐 Live Demo

**[Visit DineFlow](https://radiant-semolina-a8227b.netlify.app/)**

---

## 📌 Project Overview

DineFlow is a full-stack restaurant reservation system designed to simplify the dining experience for customers and restaurant staff.

Customers can explore the restaurant, browse food menus, check table availability, select preferred seating areas and make reservations online.

Restaurant administrators can manage reservations, monitor seating demand, update booking statuses and verify customers using QR-based digital booking receipts.

The application uses Python Flask for backend operations, SQLite for database management and JavaScript for interactive frontend functionality.

---

## 🎯 Problem Statement

Traditional restaurant reservation processes often involve manual booking, telephone communication and uncertainty regarding table availability.

These processes can lead to:

- Double bookings
- Inefficient seating allocation
- Unnecessary customer waiting time
- Difficulty tracking reservations
- Manual reservation verification

DineFlow addresses these challenges through a centralized digital reservation platform.

---

## 🚀 Key Features

### 👤 Customer Features

- Customer registration and login
- Guest booking without registration
- Interactive restaurant interface
- Categorized food menu
- Special offers and restaurant gallery
- Customer reviews
- Google Maps navigation
- Table availability checking
- Interactive table selection
- Automatic table allocation
- Dining area preferences
- Digital booking receipts
- QR-based reservation passes
- Reservation history and tracking
- Eligible reservation cancellation

### 🛠️ Administrator Features

- Password-protected staff login
- Centralized reservation dashboard
- View customer reservation details
- Confirm or cancel reservations
- Filter reservations by status
- Monitor booking statistics
- View demand by arrival time
- QR code scanning and verification
- Customer check-in management

### 🔐 Security Features

- Customer password hashing using Werkzeug
- Session-based authentication
- Server-side input validation
- Parameterized SQL queries
- Access-controlled booking receipts
- One-time QR entry verification
- Database transactions to prevent double bookings
- CSRF protection for form submissions

---

## 📊 Project Highlights

| Feature | Details |
|---------|---------|
| Restaurant Type | Single Restaurant |
| Total Dining Tables | 12 |
| Total Seating Capacity | 60 |
| Dining Areas | 3 |
| Menu Items | 30 |
| Menu Categories | 6 |
| Maximum Guests per Booking | 8 |
| Reservation Duration | 90 Minutes |
| Booking Time Interval | 30 Minutes |
| Automated SQLite Tests Passed | 17/17 |

---

## 💻 Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend programming and business logic |
| Flask | Web framework and API development |
| HTML5 | Website structure |
| CSS3 | Styling and responsive design |
| JavaScript | Interactive table selection and API communication |
| SQLite | Database storage and management |
| SQL | Database queries and operations |
| sqlite3 | Communication between Python and SQLite |
| Werkzeug | Customer password hashing and verification |
| Jinja | Dynamic HTML template rendering |
| QRCode | QR code generation |
| Pillow | QR image processing |
| jsQR | QR code scanning |
| Pytest | Automated application testing |
| GitHub | Version control and source code management |
| Netlify | Static asset hosting and request routing |
| PythonAnywhere | Flask backend and database hosting |
| VS Code | Development environment |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[Frontend]
    B --> C[JavaScript API Requests]
    C --> D[Python Flask Backend]
    D --> E[Input Validation]
    E --> F[Table Allocation]
    F --> G[(SQLite Database)]
    G --> H[Admin Dashboard]
    H --> I[Reservation Confirmation]
    I --> J[Digital Booking Receipt]
    J --> K[QR Code Verification]
    K --> L[Customer Check-in]
```

---

## ⚙️ Project Workflow

### Step 1 – Explore the Restaurant

Customers visit the website and explore the restaurant's menu, ambience, special offers, reviews and location.

### Step 2 – Customer Authentication

Customers can register and log in to maintain their booking history or continue as guests.

### Step 3 – Check Table Availability

Customers select their preferred booking details.

- Booking date
- Booking time
- Number of guests
- Dining area

The frontend sends an API request to the Flask backend to retrieve available tables from SQLite.

### Step 4 – Select a Table

Customers can manually select an available table using the interactive seating layout or choose automatic table allocation.

### Step 5 – Submit Reservation

Customers provide their personal details.

- Customer name
- Phone number
- Email address
- Restaurant name
- Booking date
- Booking time
- Number of guests
- Seating preference

Flask validates the submitted information and checks table availability again before storing the reservation in SQLite.

### Step 6 – Reservation Management

The reservation is initially stored with a Pending status.

Restaurant staff review the reservation through the admin dashboard and update its status.

| Status | Description |
|--------|-------------|
| Pending | Reservation awaiting staff approval |
| Confirmed | Reservation approved by staff |
| Cancelled | Reservation cancelled and table released |

### Step 7 – Digital Booking Receipt

Customers receive a digital booking receipt containing their reservation details and unique booking ID.

After confirmation, a QR pass becomes available on the receipt.

### Step 8 – Customer Check-in

Restaurant staff scan the customer's QR code and verify the reservation through the backend before recording their arrival.

---

## 🧠 Algorithm Used

### Best-Fit Greedy Table Allocation

DineFlow uses a Best-Fit Greedy approach to automatically assign a suitable dining table while minimizing unused seating capacity for each request.

The algorithm follows these steps.

1. Retrieve the dining tables from the database.
2. Exclude tables with overlapping reservations.
3. Filter tables based on the preferred dining area.
4. Remove tables with insufficient seating capacity.
5. Arrange suitable tables by capacity and table number.
6. Assign the smallest available table that accommodates the customer.

### Example

A customer requests a reservation for three guests in the window seating area.

| Table | Capacity | Availability |
|-------|----------|--------------|
| T1 | 2 | Available |
| T2 | 4 | Available |
| T3 | 6 | Available |
| T4 | 8 | Available |

**Allocated Table – T2**

The algorithm selects T2 because it accommodates all three guests while leaving only one unused seat.

If T2 is unavailable, the algorithm considers the next suitable table.

This approach makes efficient use of available seating for each incoming reservation.

---

## 🪑 Interactive Seating Management

DineFlow provides three dining areas with different seating capacities.

| Dining Area | Tables | Seating Capacity |
|-------------|--------|------------------|
| Window Seating | T1–T4 | 20 |
| Indoor Seating | T5–T8 | 20 |
| Garden Seating | T9–T12 | 20 |
| **Total** | **12 Tables** | **60 Seats** |

Each dining area contains one table for each of the following capacities.

- 2 guests
- 4 guests
- 6 guests
- 8 guests

### Table Availability Indicators

| Indicator | Meaning |
|-----------|---------|
| 🟢 Green | Available |
| 🔴 Red | Reserved |
| 🟡 Yellow | Selected |
| ⚪ Grey | Insufficient capacity |

When no suitable table is available, the application can suggest alternative booking times.

---

## 🔄 Double Booking Prevention

DineFlow uses database transactions and reservation overlap validation to prevent conflicting bookings.

Each reservation occupies a table for 90 minutes.

### Example

A customer reserves Table T2 at 7:00 PM.

| Requested Time | Availability |
|----------------|--------------|
| 7:00 PM | Unavailable |
| 7:30 PM | Unavailable |
| 8:00 PM | Unavailable |
| 8:30 PM | Available if no other booking exists |

The backend checks availability again before saving the reservation.

SQLite's `BEGIN IMMEDIATE` transaction ensures that competing reservation writes are processed in sequence.

If two customers attempt to reserve the same table simultaneously, the second request checks the updated availability and receives a conflict response when necessary.

---

## 📱 QR-Based Reservation Verification

DineFlow generates a unique QR entry pass for confirmed reservations.

### Verification Process

1. Staff confirm the reservation.
2. The backend generates a unique entry code.
3. The code is converted into a QR image.
4. The customer presents the digital receipt.
5. Staff scan the QR code.
6. Flask verifies the reservation against SQLite.
7. The customer's check-in time is recorded.

### QR Validation Rules

- Only confirmed reservations are eligible.
- Each QR pass can be used once.
- Cancelled reservations cannot be verified.
- Entry is allowed from 30 minutes before the reservation until the end of the booking period.
- Previously used QR passes are rejected.

The QR code contains a randomly generated entry code instead of personal customer information.

---

## 🗄️ Database Design

DineFlow uses SQLite as its primary database.

The database file is automatically created during application initialization.

**Database Name:** `dineflow_v2.db`

### Database Tables

| Table Name | Purpose |
|------------|---------|
| customers | Stores registered customer information and password hashes |
| dining_tables | Stores table numbers and seating capacities |
| reservations | Stores customer reservation details |
| customer_bookings | Links registered customers with their reservations |
| entry_passes | Stores QR verification codes and check-in timestamps |

### Database Relationships

```mermaid
erDiagram
    CUSTOMERS ||--o{ CUSTOMER_BOOKINGS : owns
    RESERVATIONS ||--o| CUSTOMER_BOOKINGS : links
    DINING_TABLES ||--o{ RESERVATIONS : receives
    RESERVATIONS ||--o| ENTRY_PASSES : generates
```

### SQL Operations

| Operation | SQL Command | Application |
|-----------|-------------|-------------|
| Create | INSERT | Create customer accounts and reservations |
| Read | SELECT | Retrieve bookings and table availability |
| Update | UPDATE | Modify reservation statuses and check-in details |
| Delete | DELETE | Remove invalidated entry passes where applicable |

Reservation cancellations are handled through status updates to preserve booking records.

---

## 🔌 API Endpoints

The frontend communicates with the Flask backend through HTTP requests.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Display restaurant homepage |
| GET | `/api/health` | Check backend availability |
| GET | `/api/availability` | Retrieve available dining tables |
| POST | `/api/reservations` | Create a reservation |
| GET, POST | `/register` | Customer registration |
| GET, POST | `/login` | Customer authentication |
| POST | `/logout` | End the user session |
| GET | `/bookings` | Retrieve customer booking history |
| POST | `/bookings/<id>/cancel` | Cancel an eligible reservation |
| GET | `/receipt/<id>` | Display digital booking receipt |
| GET, POST | `/admin/login` | Staff authentication |
| GET, POST | `/admin` | Manage reservations |
| GET, POST | `/admin/check-in` | Verify QR entry passes |

### HTTP Response Codes

| Status Code | Meaning |
|-------------|---------|
| 200 | Successful request |
| 201 | Reservation created |
| 400 | Invalid input |
| 404 | Resource unavailable |
| 409 | Reservation conflict |
| 415 | Unsupported request format |

---

## 📂 Project Structure

```text
DineFlow/
│
├── static/
│   ├── dining.css
│   ├── dining.js
│   ├── portal.css
│   ├── scan.js
│   ├── jsQR.js
│   └── jsQR-LICENSE.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── login.html
│   ├── menu.html
│   ├── receipt.html
│   └── scan.html
│
├── app.py
├── storage.py
├── menu.py
├── notifications.py
├── schema.sql
├── local_demo.py
├── start.py
├── pa_entry.py
├── setup_host.py
├── setup_host.sh
├── test_booking.py
├── requirements.txt
├── run_windows.bat
├── PYTHONANYWHERE.txt
└── README.md
```

### Important Files

| File | Description |
|------|-------------|
| app.py | Main Flask application and backend routes |
| storage.py | Database operations and table allocation logic |
| schema.sql | Database tables and relationships |
| menu.py | Restaurant menu information |
| notifications.py | Email notification functionality |
| dining.js | Interactive seating and booking operations |
| scan.js | QR scanning functionality |
| test_booking.py | Automated application tests |
| local_demo.py | Local application initialization |
| requirements.txt | Required Python dependencies |

---

## 🛡️ Input Validation

The application performs server-side validation before creating reservations.

- Customer name is required.
- Email format is validated.
- Phone number format is validated.
- Past booking dates and times are rejected.
- Guest count must be between 1 and 8.
- Dining areas must be valid.
- Selected tables must accommodate the requested party size.
- Overlapping reservations are rejected.
- Booking times must match the available time slots.

All reservation times follow Indian Standard Time (IST).

---

## 🧪 Testing

Automated testing is performed using the Pytest framework.

### Test Coverage

- Customer input validation
- Table capacity validation
- Automatic table allocation
- Manual table selection
- Reservation overlap detection
- Concurrent booking conflicts
- Customer authentication
- Reservation access control
- Guest privacy
- Reservation cancellation
- Administrator functionality
- Alternative time suggestions
- Email handling
- QR code verification
- Duplicate check-in prevention

### Test Results

| Metric | Result |
|--------|--------|
| Testing Framework | Pytest |
| Database Tested | SQLite |
| Total Test Cases | 17 |
| Passed | 17 |
| Failed | 0 |
| Test Pass Rate | 100% |

These results represent a local automated test run and do not indicate production traffic or real-world usage.

---

## ⚡ Installation and Setup

### Prerequisites

- Python 3.11 or 3.12
- Git
- pip
- VS Code or another code editor

### 1. Clone the Repository

```bash
git clone https://github.com/diwakar533/restaurant-web-project.git
cd restaurant-web-project
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Application

```bash
python local_demo.py
```

Enter a temporary staff password when prompted.

### 6. Open the Application

| Interface | URL |
|-----------|-----|
| Customer Website | http://127.0.0.1:5000/ |
| Customer Login | http://127.0.0.1:5000/login |
| Admin Dashboard | http://127.0.0.1:5000/admin |
| QR Verification | http://127.0.0.1:5000/admin/check-in |
| Backend Health | http://127.0.0.1:5000/api/health |

Windows users can also double-click `run_windows.bat` to launch the local application.

---

## 🧪 Running Automated Tests

Install Pytest.

```bash
python -m pip install pytest
```

Run the test suite.

```bash
python -m pytest -q
```

The default test suite uses temporary SQLite databases to isolate test records from application data.

---

## ☁️ Deployment

DineFlow uses a combined deployment architecture.

| Component | Hosting Platform |
|-----------|------------------|
| Static Frontend Assets | Netlify |
| Request Routing | Netlify |
| Flask Backend | PythonAnywhere |
| SQLite Database | PythonAnywhere |
| Source Code | GitHub |

Netlify serves static assets and forwards application requests to the Flask backend hosted on PythonAnywhere.

The Flask backend processes requests, communicates with SQLite and returns the required responses.

### Deployment Architecture

```mermaid
flowchart TD
    A[Customer Browser] --> B[Netlify]
    B --> C[Static Assets]
    B --> D[PythonAnywhere]
    D --> E[Flask Application]
    E --> F[(SQLite Database)]
    E --> G[Reservation Management]
    E --> H[QR Verification]
```

---

## 💡 Technical Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| Preventing double bookings | Database transactions and overlap validation |
| Efficient seating allocation | Best-Fit Greedy Algorithm |
| Protecting customer passwords | Werkzeug password hashing |
| Connecting frontend and backend | Flask APIs and JavaScript Fetch API |
| Managing customer access | Session-based authentication |
| Preventing duplicate entry | One-time QR code verification |
| Maintaining reservation records | Persistent SQLite database |
| Handling unavailable tables | Alternative booking time suggestions |

---

## 📚 Key Concepts Applied

- Full-Stack Web Development
- REST-style APIs
- Database Management Systems
- SQL Operations
- Greedy Algorithms
- Database Transactions
- Concurrency Control
- Authentication and Authorization
- Session Management
- Password Hashing
- Input Validation
- QR Code Generation
- Automated Testing
- Cloud Deployment
- Version Control

---

## 🔮 Future Enhancements

- Online payment integration
- Live email and SMS notifications
- Customer feedback and rating submission
- Waiting list management
- Automatic reservation reminders
- Multi-restaurant support
- Advanced restaurant analytics
- Mobile application development
- Food pre-ordering

---

## 📌 Project Scope

DineFlow is a portfolio project designed for a single restaurant.

The application supports SQLite by default and includes optional MySQL connectivity.

Restaurant reviews, offers and location details are demonstration content. Email delivery requires SMTP configuration.

The application demonstrates reservation management, seating allocation and entry verification. It does not currently process real payments or food orders.

---

## 👨‍💻 Author

**Diwakar S**

B.Tech Information Technology  
St. Joseph's Institute of Technology, Chennai

- **GitHub:** [diwakar533](https://github.com/diwakar533)
- **Live Project:** [DineFlow](https://radiant-semolina-a8227b.netlify.app/)

---

## 🙏 Acknowledgements

- Flask
- SQLite
- Werkzeug
- Python QRCode
- jsQR
- Pytest
- Netlify
- PythonAnywhere

---

⭐ If you find this project useful, consider giving it a star!
