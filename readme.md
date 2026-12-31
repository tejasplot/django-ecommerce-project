Django E-Commerce Website

Project Overview

A full-stack e-commerce web application developed using Python and Django. It allows customers to browse products, manage shopping carts and wishlists, place orders, submit product reviews, and track deliveries.

The project includes customer and administrator functionality with MySQL database integration.

Technologies Used

- Python
- Django
- MySQL
- HTML5
- CSS3
- JavaScript
- Git and GitHub

Main Features

Customer Features

- Customer registration, login, and logout
- Product browsing and product details
- Product search, category filtering, and sorting
- Shopping cart management
- Wishlist management
- Order placement and cancellation
- Order history and order details
- Product reviews and ratings
- Customer profile management
- Delivery status tracking

Admin Features

- Admin dashboard
- Product and category management
- Customer and order management
- Payment and delivery management
- Sales and revenue reports
- Low-stock product monitoring
- Best-selling product information

Database

MySQL

Environment Configuration

Create a ".env" file in the project root directory.

Add the following variables:

SECRET_KEY=your_django_secret_key
DB_PASSWORD=your_mysql_password

Replace the placeholder values with your actual credentials.

Security: Never upload your ".env" file or secret credentials to GitHub.

How to Run the Project

1. Install Python and MySQL.

2. Clone the repository:
   
   git clone https://github.com/tejasplot/django-ecommerce-project.git

3. Open the project folder in VS Code.

4. Create a virtual environment:
   
   python -m venv venv

5. Activate the virtual environment:
   
   venv\Scripts\activate

6. Install dependencies:
   
   pip install -r requirements.txt

7. Create the MySQL database and configure your ".env" file.

8. Run migrations:
   
   python manage.py migrate

9. Start the development server:
   
   python manage.py runserver

10. Open the application:
    
    "http://127.0.0.1:8000/"

Project Limitations

- Payment methods are currently recorded as selections; live payment gateway integration is not implemented.
- Email notifications use Django's console email backend for development.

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

Author
Developed as a full-stack Django e-commerce project for learning and portfolio purposes.