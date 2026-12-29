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
- 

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

Environment Configuration

Create a ".env" file in the project root directory.

Add the following variables:

SECRET_KEY=your_django_secret_key
DB_PASSWORD=your_mysql_password

Replace the placeholder values with your own credentials.

Important: Never upload the ".env" file to GitHub.

How to Run the Project

1. Install Python.

2. Clone or download the project.

3. Open the project folder in VS Code.

4. Create a virtual environment:
   
   python -m venv venv

5. Activate the virtual environment:
   
   venv\Scripts\activate

6. Install required packages:
   
   pip install -r requirements.txt

7. Configure the MySQL database credentials in the ".env" file.

8. Run database migrations:
   
   python manage.py migrate

9. Start the development server:
   
   python manage.py runserver

10. Open "http://127.0.0.1:8000/" in your browser.

Note

Payment options are currently selections/records, not live payment gateway integrations. Email notifications currently use Django's console backend.

Project Screenshots

Products Page

"Products Page" (screenshots/products.png)

Shopping Cart

"Shopping Cart" (screenshots/cart.png)

Admin Dashboard

"Admin Dashboard" (screenshots/admin-dashboard.png)

My Orders

"My Orders" (screenshots/orders.png)

Product Details

"Product Details" (screenshots/product-detail.png)