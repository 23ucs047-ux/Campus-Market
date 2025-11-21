-- Fix the 'approved' column to allow NULL values
-- This fixes the "Column 'approved' cannot be null" error

USE campus_market;

-- Modify the approved column to allow NULL
ALTER TABLE products MODIFY COLUMN approved TINYINT(1) NULL DEFAULT NULL;

-- Verify the change
DESCRIBE products;
