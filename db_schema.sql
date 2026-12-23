CREATE DATABASE IF NOT EXISTS dbms_project;
USE dbms_project;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS personal_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    tel VARCHAR(20),
    dob DATE,
    address TEXT,
    gender VARCHAR(10),
    nationality VARCHAR(50),
    blood_group VARCHAR(5),
    religion VARCHAR(50),
    marital_status VARCHAR(20),
    nid VARCHAR(50),
    nid_file_path VARCHAR(255),
    profile_pic_path VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS professional_profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    experience INT,
    pref_os VARCHAR(50),
    primary_skill VARCHAR(100),
    job_type VARCHAR(50),
    relocate BOOLEAN,
    FOREIGN KEY (applicant_id) REFERENCES personal_details(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS salary_and_role (
    id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    desired_role VARCHAR(50),
    salary_currency VARCHAR(10),
    expected_salary INT,
    negotiable BOOLEAN,
    payment_method VARCHAR(50),
    start_date DATE,
    FOREIGN KEY (applicant_id) REFERENCES personal_details(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS final_submission (
    id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    cover_letter TEXT,
    FOREIGN KEY (applicant_id) REFERENCES personal_details(id) ON DELETE CASCADE
);
