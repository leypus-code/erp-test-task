-- 2.3.1 View: Топ-5 самых покупаемых товаров за последний месяц (по количеству штук в заказах)
-- В отчете: Наименование товара, Категория 1-го уровня, Общее количество проданных штук.

CREATE OR REPLACE VIEW v_top5_products_last_month AS
WITH RECURSIVE cat_roots AS (
  SELECT
    id, name, parent_id,
    id   AS root_id,
    name AS root_name
  FROM categories
  WHERE parent_id IS NULL

  UNION ALL

  SELECT
    c.id, c.name, c.parent_id,
    r.root_id,
    r.root_name
  FROM categories c
  JOIN cat_roots r ON c.parent_id = r.id
)
SELECT
  p.name      AS product_name,
  r.root_name AS level1_category,
  SUM(oi.qty) AS total_qty
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p     ON p.id = oi.product_id
JOIN cat_roots r    ON r.id = p.category_id
WHERE o.created_at >= (now() - interval '1 month')
GROUP BY p.id, p.name, r.root_name
ORDER BY total_qty DESC
LIMIT 5;

-- 2.3.2 Оптимизация (комментарии)
-- 1) Индексы:
--    - orders(created_at) для фильтра по последнему месяцу
--    - order_items(product_id) для агрегации по товарам
--    - при необходимости: order_items(order_id), order_items(product_id, order_id)
-- 2) Убрать рекурсивный CTE из отчёта:
--    - Денормализовать level1 (root) категорию (например, categories.root_id или products.level1_category_id)
-- 3) При больших объёмах:
--    - Партиционировать orders/order_items по created_at (месячные партиции)
--    - Сделать витрину продаж: product_sales_daily(product_id, day, qty) или materialized view
