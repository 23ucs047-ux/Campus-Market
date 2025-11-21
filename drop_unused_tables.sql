-- Drop unused tables from campus_market database
-- Run this in phpMyAdmin or MySQL client

USE campus_market;

-- Drop email_verifications table if exists
DROP TABLE IF EXISTS email_verifications;

-- Drop password_reset_tokens table if exists (old token-based system)
DROP TABLE IF EXISTS password_reset_tokens;

-- NOTE: password_reset_otps table is KEPT (used for forgot password with OTP)

-- Verify remaining tables
SHOW TABLES;
