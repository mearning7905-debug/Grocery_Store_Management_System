-- MySQL schema & seed data for Grocery Store Management System
CREATE DATABASE IF NOT EXISTS grocery_store;
USE grocery_store;

CREATE TABLE IF NOT EXISTS uom (
    uom_id INT NOT NULL AUTO_INCREMENT,
    uom_name VARCHAR(45) NOT NULL UNIQUE,
    PRIMARY KEY (uom_id)
);

CREATE TABLE IF NOT EXISTS products (
    product_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    uom_id INT NOT NULL,
    price_per_unit DOUBLE NOT NULL,
    PRIMARY KEY (product_id),
    CONSTRAINT fk_products_uom FOREIGN KEY (uom_id) REFERENCES uom (uom_id)
        ON UPDATE NO ACTION ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INT NOT NULL AUTO_INCREMENT,
    customer_name VARCHAR(100) NOT NULL,
    total DOUBLE NOT NULL,
    datetime DATETIME NOT NULL,
    PRIMARY KEY (order_id)
);

CREATE TABLE IF NOT EXISTS order_details (
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity DOUBLE NOT NULL,
    total_price DOUBLE NOT NULL,
    PRIMARY KEY (order_id, product_id),
    CONSTRAINT fk_order_details_order FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON UPDATE NO ACTION ON DELETE CASCADE,
    CONSTRAINT fk_order_details_product FOREIGN KEY (product_id) REFERENCES products (product_id)
        ON UPDATE NO ACTION ON DELETE RESTRICT
);

INSERT IGNORE INTO uom (uom_name) VALUES
    ('each'),
    ('kg'),
    ('litre'),
    ('dozen'),
    ('pack');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Rice', uom_id, 65.0 FROM uom WHERE uom_name = 'kg'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Rice');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Milk', uom_id, 54.0 FROM uom WHERE uom_name = 'litre'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Milk');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Eggs', uom_id, 72.0 FROM uom WHERE uom_name = 'dozen'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Eggs');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Bread', uom_id, 40.0 FROM uom WHERE uom_name = 'pack'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Bread');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Tomatoes', uom_id, 30.0 FROM uom WHERE uom_name = 'kg'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Tomatoes');

INSERT INTO products (name, uom_id, price_per_unit)
SELECT 'Toothpaste', uom_id, 95.0 FROM uom WHERE uom_name = 'each'
AND NOT EXISTS (SELECT 1 FROM products WHERE name = 'Toothpaste');

