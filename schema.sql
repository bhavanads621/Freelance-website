-- FreelanceHub Database Schema
-- Run: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS freelancehub CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE freelancehub;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    role ENUM('client', 'freelancer', 'admin') DEFAULT 'client',
    full_name VARCHAR(100),
    bio TEXT,
    location VARCHAR(100),
    profile_image VARCHAR(255) DEFAULT 'default_avatar.png',
    hourly_rate DECIMAL(10,2) DEFAULT 0.00,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Skills table
CREATE TABLE IF NOT EXISTS skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User skills (many-to-many)
CREATE TABLE IF NOT EXISTS user_skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency ENUM('beginner', 'intermediate', 'expert') DEFAULT 'intermediate',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_skill (user_id, skill_id)
);

-- Portfolio table
CREATE TABLE IF NOT EXISTS portfolio (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    image VARCHAR(255),
    project_url VARCHAR(500),
    technologies VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Jobs table
CREATE TABLE IF NOT EXISTS jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100),
    budget_min DECIMAL(10,2),
    budget_max DECIMAL(10,2),
    budget_type ENUM('fixed', 'hourly') DEFAULT 'fixed',
    skills_required TEXT,
    deadline DATE,
    status ENUM('open', 'in_progress', 'completed', 'cancelled') DEFAULT 'open',
    views INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Applications table
CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    freelancer_id INT NOT NULL,
    cover_letter TEXT,
    proposed_rate DECIMAL(10,2),
    estimated_days INT,
    status ENUM('pending', 'accepted', 'rejected', 'withdrawn') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (freelancer_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_application (job_id, freelancer_id)
);

-- Reviews table
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reviewer_id INT NOT NULL,
    reviewee_id INT NOT NULL,
    job_id INT,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewee_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE SET NULL
);

-- Messages table
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    content TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    client_id INT NOT NULL,
    freelancer_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    platform_fee DECIMAL(10,2) DEFAULT 0.00,
    status ENUM('pending', 'completed', 'refunded', 'disputed') DEFAULT 'pending',
    payment_method VARCHAR(50) DEFAULT 'card',
    transaction_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (client_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (freelancer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    type ENUM('info', 'success', 'warning', 'error') DEFAULT 'info',
    is_read BOOLEAN DEFAULT FALSE,
    link VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert sample skills
INSERT IGNORE INTO skills (name, category) VALUES
('Python', 'Programming'),
('JavaScript', 'Programming'),
('React', 'Frontend'),
('Node.js', 'Backend'),
('PHP', 'Programming'),
('Laravel', 'Backend'),
('Vue.js', 'Frontend'),
('Angular', 'Frontend'),
('Django', 'Backend'),
('Flask', 'Backend'),
('MySQL', 'Database'),
('PostgreSQL', 'Database'),
('MongoDB', 'Database'),
('AWS', 'Cloud'),
('Docker', 'DevOps'),
('Kubernetes', 'DevOps'),
('UI/UX Design', 'Design'),
('Figma', 'Design'),
('Adobe Photoshop', 'Design'),
('Illustrator', 'Design'),
('Content Writing', 'Writing'),
('SEO', 'Marketing'),
('Social Media Marketing', 'Marketing'),
('Data Analysis', 'Data Science'),
('Machine Learning', 'Data Science'),
('iOS Development', 'Mobile'),
('Android Development', 'Mobile'),
('Flutter', 'Mobile'),
('React Native', 'Mobile'),
('WordPress', 'CMS');

-- Insert admin user (password: admin123)
INSERT IGNORE INTO users (username, email, password_hash, role, full_name, bio, is_active, is_verified) VALUES
('admin', 'admin@freelancehub.com', 'scrypt:32768:8:1$salt$hash', 'admin', 'Admin User', 'Platform Administrator', TRUE, TRUE);

-- Insert sample freelancers
INSERT IGNORE INTO users (username, email, password_hash, role, full_name, bio, location, hourly_rate, is_active, is_verified) VALUES
('john_dev', 'john@example.com', 'scrypt:32768:8:1$salt$hash', 'freelancer', 'John Smith', 'Full-stack developer with 5+ years experience in Python and React.', 'New York, USA', 75.00, TRUE, TRUE),
('sarah_design', 'sarah@example.com', 'scrypt:32768:8:1$salt$hash', 'freelancer', 'Sarah Johnson', 'Creative UI/UX designer specializing in modern web interfaces.', 'London, UK', 60.00, TRUE, TRUE),
('mike_mobile', 'mike@example.com', 'scrypt:32768:8:1$salt$hash', 'freelancer', 'Mike Chen', 'Mobile app developer for iOS and Android with Flutter expertise.', 'Toronto, Canada', 80.00, TRUE, TRUE);

-- Insert sample clients
INSERT IGNORE INTO users (username, email, password_hash, role, full_name, bio, location, is_active, is_verified) VALUES
('techcorp', 'techcorp@example.com', 'scrypt:32768:8:1$salt$hash', 'client', 'Tech Corp', 'Technology company looking for talented freelancers.', 'San Francisco, USA', TRUE, TRUE),
('startup_xyz', 'startup@example.com', 'scrypt:32768:8:1$salt$hash', 'client', 'Startup XYZ', 'Fast-growing startup seeking skilled developers.', 'Austin, USA', TRUE, TRUE);

-- Insert sample jobs
INSERT IGNORE INTO jobs (client_id, title, description, category, budget_min, budget_max, budget_type, skills_required, status) VALUES
(4, 'Build a React E-commerce Website', 'We need a modern e-commerce website built with React and Node.js. Must include product listings, cart, checkout, and payment integration.', 'Web Development', 1500.00, 3000.00, 'fixed', 'React,Node.js,MySQL,CSS', 'open'),
(4, 'Mobile App for Food Delivery', 'Looking for an experienced Flutter developer to build a food delivery app for iOS and Android.', 'Mobile Development', 3000.00, 6000.00, 'fixed', 'Flutter,Firebase,REST API', 'open'),
(5, 'UI/UX Design for SaaS Dashboard', 'Need a talented designer to create a modern dashboard UI for our SaaS product. Figma files required.', 'Design', 500.00, 1200.00, 'fixed', 'Figma,UI/UX Design,Prototyping', 'open'),
(5, 'Python Data Analysis Script', 'Need a Python developer to build data analysis scripts and visualizations for our business data.', 'Data Science', 200.00, 500.00, 'fixed', 'Python,Pandas,Matplotlib,Data Analysis', 'open'),
(4, 'WordPress Website Redesign', 'Redesign our existing WordPress website with a modern look and improved performance.', 'Web Development', 300.00, 800.00, 'fixed', 'WordPress,PHP,CSS,JavaScript', 'open');
