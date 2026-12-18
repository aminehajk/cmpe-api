-- ============================================
-- STEP 1: Create Database
-- ============================================
USE master;
GO

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'CMPE_MAIN_NI')
BEGIN
    CREATE DATABASE CMPE_MAIN_NI;
    PRINT 'Database CMPE_MAIN_NI created successfully';
END
ELSE
BEGIN
    PRINT 'Database CMPE_MAIN_NI already exists';
END
GO

-- ============================================
-- STEP 2: Create SQL Logins (Server Level Accounts)
-- ============================================
IF NOT EXISTS (SELECT name FROM sys.sql_logins WHERE name = 'CMPE_MAIN_NI_IAC')
BEGIN
    CREATE LOGIN CMPE_MAIN_NI_IAC
    WITH PASSWORD = 'Password123',
         DEFAULT_DATABASE = CMPE_MAIN_NI,
         CHECK_EXPIRATION = OFF,
         CHECK_POLICY = OFF;
    PRINT 'Login CMPE_MAIN_NI_IAC created successfully';
END
ELSE
BEGIN
    PRINT 'Login CMPE_MAIN_NI_IAC already exists';
END
GO

IF NOT EXISTS (SELECT name FROM sys.sql_logins WHERE name = 'CMPE_MAIN_NI_IAC_DBO')
BEGIN
    CREATE LOGIN CMPE_MAIN_NI_IAC_DBO
    WITH PASSWORD = 'Password123',
         DEFAULT_DATABASE = CMPE_MAIN_NI,
         CHECK_EXPIRATION = OFF,
         CHECK_POLICY = OFF;
    PRINT 'Login CMPE_MAIN_NI_IAC_DBO created successfully';
END
ELSE
BEGIN
    PRINT 'Login CMPE_MAIN_NI_IAC_DBO already exists';
END
GO

-- ============================================
-- STEP 3: Switch to Target Database
-- ============================================
USE CMPE_MAIN_NI;
GO

-- ============================================
-- STEP 4: Create Database Users (Database Level Accounts)
-- ============================================
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'CMPE_MAIN_NI_IAC')
BEGIN
    CREATE USER CMPE_MAIN_NI_IAC FOR LOGIN CMPE_MAIN_NI_IAC;
    PRINT 'User CMPE_MAIN_NI_IAC created successfully';
END
ELSE
BEGIN
    PRINT 'User CMPE_MAIN_NI_IAC already exists';
END
GO

IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'CMPE_MAIN_NI_IAC_DBO')
BEGIN
    CREATE USER CMPE_MAIN_NI_IAC_DBO FOR LOGIN CMPE_MAIN_NI_IAC_DBO;
    PRINT 'User CMPE_MAIN_NI_IAC_DBO created successfully';
END
ELSE
BEGIN
    PRINT 'User CMPE_MAIN_NI_IAC_DBO already exists';
END
GO

-- ============================================
-- STEP 5: Assign Database Roles
-- ============================================
-- Assign DBA user to db_owner role (full database access)
IF NOT EXISTS (SELECT r.name as role_name, m.name as member_name
               FROM sys.database_role_members rm
               INNER JOIN sys.database_principals r ON rm.role_principal_id = r.principal_id
               INNER JOIN sys.database_principals m ON rm.member_principal_id = m.principal_id
               WHERE r.name = 'db_owner' AND m.name = 'CMPE_MAIN_NI_IAC_DBO')
BEGIN
    ALTER ROLE db_owner ADD MEMBER CMPE_MAIN_NI_IAC_DBO;
    PRINT 'User CMPE_MAIN_NI_IAC_DBO added to db_owner role';
END
ELSE
BEGIN
    PRINT 'User CMPE_MAIN_NI_IAC_DBO already has db_owner role';
END
GO

-- Assign application user to db_datawriter role (read/write access)
IF NOT EXISTS (SELECT r.name as role_name, m.name as member_name
               FROM sys.database_role_members rm
               INNER JOIN sys.database_principals r ON rm.role_principal_id = r.principal_id
               INNER JOIN sys.database_principals m ON rm.member_principal_id = m.principal_id
               WHERE r.name = 'db_datawriter' AND m.name = 'CMPE_MAIN_NI_IAC')
BEGIN
    ALTER ROLE db_datawriter ADD MEMBER CMPE_MAIN_NI_IAC;
    PRINT 'User CMPE_MAIN_NI_IAC added to db_datawriter role';
END
ELSE
BEGIN
    PRINT 'User CMPE_MAIN_NI_IAC already has db_datawriter role';
END
GO

-- ============================================
-- STEP 6: Verify Role Assignments
-- ============================================
PRINT '=== Role Assignment Verification ===';
SELECT 
    r.name AS RoleName,
    m.name AS MemberName
FROM sys.database_role_members rm
INNER JOIN sys.database_principals r ON rm.role_principal_id = r.principal_id
INNER JOIN sys.database_principals m ON rm.member_principal_id = m.principal_id
WHERE m.name IN ('CMPE_MAIN_NI_IAC', 'CMPE_MAIN_NI_IAC_DBO')
ORDER BY r.name, m.name;
GO

-- ============================================
-- STEP 7: Final Summary
-- ============================================
PRINT '=== Automation Script Completed ===';
PRINT 'Database: CMPE_MAIN_NI';
PRINT 'Logins created: CMPE_MAIN_NI_IAC, CMPE_MAIN_NI_IAC_DBO';
PRINT 'Users created: CMPE_MAIN_NI_IAC, CMPE_MAIN_NI_IAC_DBO';
PRINT 'Roles assigned: db_owner (CMPE_MAIN_NI_IAC_DBO), db_datawriter (CMPE_MAIN_NI_IAC)';