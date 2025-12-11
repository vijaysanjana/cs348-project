# CS348 Project - Stage 3

Student Management System with Flask and SQLite.

## Features

- Create, read, update, and delete students
- Filter students by age, GPA, and major
- SQL injection protection using parameterized queries
- Database indexes for optimized queries
- Transaction support with SERIALIZABLE isolation level

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Initialize database:
   ```bash
   sqlite3 app.db < schema.sql
   ```

3. Run the application:
   ```bash
   python3 app.py
   ```

   Or with gunicorn (production):
   ```bash
   gunicorn app:app
   ```

## Deployment

This app is configured for deployment on Render. See `render.yaml` for configuration.

## Stage 3 Requirements

- ✅ SQL Injection Protection: All queries use parameterized statements
- ✅ Indexes: 4 indexes on students and majors tables
- ✅ Transactions: Explicit commit/rollback with SERIALIZABLE isolation

