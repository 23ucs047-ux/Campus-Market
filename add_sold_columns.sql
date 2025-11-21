-- Add sold and sold_at columns to products table
ALTER TABLE `products` 
ADD COLUMN `sold` TINYINT(1) NOT NULL DEFAULT 0 AFTER `approved`,
ADD COLUMN `sold_at` DATETIME NULL AFTER `sold`;

-- Verify the columns were added
SELECT * FROM `products` LIMIT 1;
