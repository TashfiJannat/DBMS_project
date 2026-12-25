CREATE TABLE CUSTOMER (
    CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Email TEXT UNIQUE,
    Phone TEXT,
    Address TEXT
);

CREATE TABLE AUTHOR (
    AuthorID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Country TEXT
);

CREATE TABLE CATEGORY (
    CategoryID INTEGER PRIMARY KEY AUTOINCREMENT,
    CategoryName TEXT NOT NULL,
    Description TEXT
);

CREATE TABLE BOOK (
    BookID INTEGER PRIMARY KEY AUTOINCREMENT,
    Title TEXT NOT NULL,
    Price REAL NOT NULL,
    Stock INTEGER NOT NULL,
    ISBN TEXT UNIQUE,
    AuthorID INTEGER,
    CategoryID INTEGER,
    FOREIGN KEY (AuthorID) REFERENCES AUTHOR(AuthorID),
    FOREIGN KEY (CategoryID) REFERENCES CATEGORY(CategoryID)
);

CREATE TABLE ORDERS (
    OrderID INTEGER PRIMARY KEY AUTOINCREMENT,
    CustomerID INTEGER,
    BookID INTEGER,
    Quantity INTEGER NOT NULL,
    OrderDate TEXT NOT NULL,
    TotalAmount REAL NOT NULL,
    FOREIGN KEY (CustomerID) REFERENCES CUSTOMER(CustomerID),
    FOREIGN KEY (BookID) REFERENCES BOOK(BookID)
);

INSERT INTO CUSTOMER (Name, Email, Phone, Address)
VALUES
('Rahim Ahmed', 'rahim@gmail.com', '01711111111', 'Sylhet'),
('Karim Hasan', 'karim@gmail.com', '01822222222', 'Dhaka');

INSERT INTO AUTHOR (Name, Country)
VALUES
('J.K. Rowling', 'United Kingdom'),
('Robert C. Martin', 'United States'),
('Paulo Coelho', 'Brazil');

INSERT INTO CATEGORY (CategoryName, Description)
VALUES
('Fiction', 'Fictional literature'),
('Science', 'Scientific books'),
('Technology', 'Computer and programming books');

INSERT INTO BOOK (Title, Price, Stock, ISBN, AuthorID, CategoryID)
VALUES
('Harry Potter', 550.00, 20, '9780001', 1, 1),
('Clean Code', 750.00, 15, '9780002', 2, 3),
('The Alchemist', 400.00, 25, '9780003', 3, 1);

INSERT INTO ORDERS (CustomerID, BookID, Quantity, OrderDate, TotalAmount)
VALUES
(1, 1, 2, '2026-12-20', 1100.00),
(2, 2, 1, '2026-12-21', 750.00);

INSERT INTO BOOK (Title, Price, Stock, ISBN, AuthorID, CategoryID)
VALUES ('Java Programming', 600, 10, '9780004', 2, 3);

SELECT * FROM CUSTOMER;
SELECT * FROM AUTHOR;
SELECT * FROM CATEGORY;
SELECT * FROM BOOK;
SELECT * FROM ORDERS;

UPDATE BOOK
SET Price = 650
WHERE BookID = 1;

SELECT
    BOOK.Title,
    AUTHOR.Name AS AuthorName,
    CATEGORY.CategoryName,
    BOOK.Price,
    BOOK.Stock
FROM BOOK
JOIN AUTHOR ON BOOK.AuthorID = AUTHOR.AuthorID
JOIN CATEGORY ON BOOK.CategoryID = CATEGORY.CategoryID;

SELECT
    ORDERS.OrderID,
    CUSTOMER.Name AS CustomerName,
    BOOK.Title,
    ORDERS.Quantity,
    ORDERS.OrderDate,
    ORDERS.TotalAmount
FROM ORDERS
JOIN CUSTOMER ON ORDERS.CustomerID = CUSTOMER.CustomerID
JOIN BOOK ON ORDERS.BookID = BOOK.BookID;

SELECT * FROM BOOK
WHERE Title LIKE '%Java%';

SELECT * FROM BOOK
WHERE Stock < 10;

SELECT SUM(TotalAmount) AS TotalSales
FROM ORDERS;

SELECT COUNT(*) AS TotalBooks
FROM BOOK;

SELECT COUNT(*) AS TotalCustomers
FROM CUSTOMER;

DELETE FROM BOOK
WHERE BookID = 1;
