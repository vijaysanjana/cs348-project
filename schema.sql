DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS majors;

CREATE TABLE majors (
  id     INTEGER PRIMARY KEY AUTOINCREMENT,
  name   TEXT NOT NULL UNIQUE
);

CREATE TABLE students (
  id     INTEGER PRIMARY KEY AUTOINCREMENT,
  name   TEXT NOT NULL,
  age    INTEGER CHECK(age >= 0),
  gpa    REAL CHECK(gpa BETWEEN 0.0 AND 4.0),
  major_id INTEGER,
  FOREIGN KEY (major_id) REFERENCES majors(id)
);

-- Stage 3: Indexes for performance optimization
-- Index on major_id: Supports JOIN operations and filtering by major in the report
CREATE INDEX idx_students_major_id ON students(major_id);

-- Index on age: Supports filtering by age range (age_min, age_max) in the report
CREATE INDEX idx_students_age ON students(age);

-- Index on gpa: Supports filtering by GPA range (gpa_min, gpa_max) in the report
CREATE INDEX idx_students_gpa ON students(gpa);

-- Index on majors.name: Supports ordering majors alphabetically in dropdown lists
CREATE INDEX idx_majors_name ON majors(name);

INSERT INTO majors (name) VALUES ('Computer Science'), ('Data Science'), ('Math'), ('Economics');
