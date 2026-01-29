INSERT INTO categories (name, parent_id) VALUES
('Бытовая техника', NULL),          -- id 1
('Компьютеры', NULL),               -- id 2
('Стиральные машины', 1),           -- id 3
('Холодильники', 1),                -- id 4
('Ноутбуки', 2),                    -- id 5
('Моноблоки', 2),                   -- id 6
('17"', 5),                         -- id 7
('19"', 5);                         -- id 8

INSERT INTO products (name, category_id, stock_qty, price) VALUES
('Холодильник двухкамерный A', 4, 50, 499.99),
('Стиральная машина B', 3, 50, 299.90),
('Ноутбук 17" X', 7, 50, 999.99),
('Ноутбук 19" Z', 8, 50, 1299.00),
('Моноблок M', 6, 50, 799.00);

INSERT INTO clients (name, address) VALUES
('ООО Ромашка', 'Москва'),
('ИП Иванов', 'Санкт-Петербург');

-- Несколько заказов "за последний месяц"
INSERT INTO orders (client_id, created_at, status) VALUES
(1, now() - interval '10 days', 'confirmed'), -- id 1
(1, now() - interval '5 days',  'confirmed'), -- id 2
(2, now() - interval '20 days', 'confirmed'); -- id 3

-- Позиции заказов (unit_price фиксируем)
INSERT INTO order_items (order_id, product_id, qty, unit_price) VALUES
(1, 1, 3, 499.99),
(1, 3, 2, 999.99),
(2, 3, 4, 999.99),
(2, 2, 1, 299.90),
(3, 5, 5, 799.00);
