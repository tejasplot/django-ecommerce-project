Django E-Commerce Website

Project Overview

A full-stack e-commerce website developed using Python and Django. Customers can browse products, manage their cart, place orders, make payment selections, and track deliveries.

Technologies Used

- Python
- Django
- MySQL
- HTML
- CSS
- JavaScript
- Bootstrap (if used)

Main Features

- Customer registration and login
- Product search, filtering, and sorting
- Shopping cart and wishlist
- Order placement and cancellation
- Product reviews and ratings
- Customer dashboard
- Admin dashboard and sales reports
- Order, payment, and delivery management
- Console-based email notifications

Database
MySQL

5. How to Run the Project

1. Install Python.

2. Clone or download the project.

3. Open the project folder in VS Code.

4. Create a virtual environment:
   
   "python -m venv venv"

5. Activate the virtual environment:
   
   "venv\Scripts\activate"

6. Install required packages:
   
   "pip install -r requirements.txt"

7. Configure the MySQL database in Django settings.

8. Run database migrations:
   
   "python manage.py migrate"

9. Start the development server:
   
   "python manage.py runserver"

10. Open "http://127.0.0.1:8000/" in your browser.

Note

Payment options are currently selections/records, not live payment gateway integrations. Email notifications currently use Django's console backend.

## Project Screenshots

### Products Page
![Products Page](screenshots/products.png)

### Shopping Cart
![Shopping Cart](screenshots/cart.png)

### Admin Dashboard
![Admin Dashboard](screenshots/admin-dashboard.png)

### My Orders
![My Orders](screenshots/orders.png)