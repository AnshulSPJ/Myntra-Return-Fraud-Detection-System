-- ============================================================================
-- MYNTRA AI RETURN FRAUD DETECTION SYSTEM
-- Complete Database Schema with Sample Data
-- Version: 1.0
-- Date: January 29, 2026
-- ============================================================================

-- Drop tables if exist (for clean setup)
DROP TABLE IF EXISTS ai_decision_signals;
DROP TABLE IF EXISTS ai_decisions;
DROP TABLE IF EXISTS manual_reviews;
DROP TABLE IF EXISTS fraud_signals;
DROP TABLE IF EXISTS return_conversations;
DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS browsing_events;
DROP TABLE IF EXISTS browsing_sessions;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS user_trust_scores;
DROP TABLE IF EXISTS product_similarities;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS product_categories;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS regional_patterns;
DROP TABLE IF EXISTS events_calendar;

-- ============================================================================
-- SECTION 1: REFERENCE TABLES
-- ============================================================================

-- -----------------------------------------------------------------------------
-- Table: events_calendar
-- Purpose: Indian festivals and events for correlation analysis
-- -----------------------------------------------------------------------------
CREATE TABLE events_calendar (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name VARCHAR(100) NOT NULL,
    event_type VARCHAR(50) NOT NULL,  -- 'festival', 'sale', 'wedding_season', 'national'
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    wardrobing_risk_multiplier DECIMAL(3,2) DEFAULT 1.0,  -- Higher = more risk
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample Events Data
INSERT INTO events_calendar (event_name, event_type, start_date, end_date, wardrobing_risk_multiplier, description) VALUES
('Diwali 2025', 'festival', '2025-10-20', '2025-10-24', 2.5, 'Major festival - high wardrobing risk for ethnic wear'),
('Dussehra 2025', 'festival', '2025-10-02', '2025-10-02', 1.8, 'Festival with family gatherings'),
('Karwa Chauth 2025', 'festival', '2025-10-10', '2025-10-10', 2.0, 'High demand for ethnic wear'),
('Wedding Season Nov', 'wedding_season', '2025-11-01', '2025-12-15', 2.8, 'Peak wedding season - highest wardrobing risk'),
('Wedding Season Feb', 'wedding_season', '2026-01-15', '2026-02-28', 2.5, 'Secondary wedding season'),
('Republic Day', 'national', '2026-01-26', '2026-01-26', 1.3, 'National holiday with events'),
('Valentine Day', 'national', '2026-02-14', '2026-02-14', 1.8, 'High party wear demand'),
('Holi 2026', 'festival', '2026-03-14', '2026-03-14', 1.5, 'Festival - moderate risk'),
('Big Billion Days', 'sale', '2025-10-08', '2025-10-12', 1.2, 'Major sale event - impulse purchases'),
('End of Reason Sale', 'sale', '2025-12-20', '2025-12-25', 1.3, 'Year-end sale'),
('New Year Eve', 'national', '2025-12-31', '2025-12-31', 2.2, 'Party wear high demand'),
('Christmas', 'festival', '2025-12-25', '2025-12-25', 1.5, 'Gift purchases and parties'),
('Eid 2025', 'festival', '2025-03-30', '2025-04-01', 2.0, 'Festival - ethnic wear demand'),
('Raksha Bandhan', 'festival', '2025-08-09', '2025-08-09', 1.6, 'Family gifting occasion'),
('Ganesh Chaturthi', 'festival', '2025-08-27', '2025-08-27', 1.7, 'Festival celebrations');

-- -----------------------------------------------------------------------------
-- Table: regional_patterns
-- Purpose: Regional fraud patterns and baselines for different cities/tiers
-- -----------------------------------------------------------------------------
CREATE TABLE regional_patterns (
    region_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    tier VARCHAR(10) NOT NULL,  -- 'metro', 'tier1', 'tier2', 'tier3'
    avg_fraud_rate DECIMAL(5,4) NOT NULL,  -- e.g., 0.0500 = 5%
    avg_return_rate DECIMAL(5,4) NOT NULL,
    cod_fraud_rate DECIMAL(5,4) NOT NULL,  -- Cash on Delivery fraud
    delivery_dispute_rate DECIMAL(5,4) NOT NULL,
    primary_fraud_type VARCHAR(50),  -- Most common fraud type
    notes TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample Regional Data
INSERT INTO regional_patterns (city, state, tier, avg_fraud_rate, avg_return_rate, cod_fraud_rate, delivery_dispute_rate, primary_fraud_type, notes) VALUES
('Mumbai', 'Maharashtra', 'metro', 0.0480, 0.2200, 0.0150, 0.0080, 'wardrobing', 'Sophisticated wardrobing, high-value items'),
('Delhi', 'Delhi', 'metro', 0.0520, 0.2400, 0.0180, 0.0120, 'wardrobing', 'Event-based returns common'),
('Bangalore', 'Karnataka', 'metro', 0.0450, 0.2100, 0.0120, 0.0070, 'wardrobing', 'Tech-savvy users, sophisticated patterns'),
('Chennai', 'Tamil Nadu', 'metro', 0.0420, 0.1900, 0.0140, 0.0090, 'policy_abuse', 'Lower fraud rate overall'),
('Kolkata', 'West Bengal', 'metro', 0.0500, 0.2300, 0.0200, 0.0150, 'wardrobing', 'Wedding season spikes'),
('Hyderabad', 'Telangana', 'metro', 0.0460, 0.2000, 0.0160, 0.0100, 'wardrobing', 'Growing e-commerce market'),
('Pune', 'Maharashtra', 'tier1', 0.0650, 0.2500, 0.0280, 0.0180, 'policy_abuse', 'Mixed urban-suburban patterns'),
('Ahmedabad', 'Gujarat', 'tier1', 0.0700, 0.2600, 0.0350, 0.0200, 'swap_fraud', 'Higher swap fraud incidents'),
('Jaipur', 'Rajasthan', 'tier1', 0.0720, 0.2700, 0.0400, 0.0250, 'cod_fraud', 'COD preference leads to fraud'),
('Lucknow', 'Uttar Pradesh', 'tier1', 0.0750, 0.2800, 0.0450, 0.0300, 'cod_fraud', 'High COD fraud rate'),
('Chandigarh', 'Punjab', 'tier1', 0.0680, 0.2400, 0.0300, 0.0180, 'wardrobing', 'Wedding culture drives returns'),
('Surat', 'Gujarat', 'tier2', 0.0820, 0.2900, 0.0500, 0.0350, 'swap_fraud', 'Textile hub - swap fraud common'),
('Indore', 'Madhya Pradesh', 'tier2', 0.0850, 0.3000, 0.0550, 0.0400, 'cod_fraud', 'Growing market with challenges'),
('Nagpur', 'Maharashtra', 'tier2', 0.0800, 0.2800, 0.0480, 0.0350, 'policy_abuse', 'Central location - mixed patterns'),
('Vadodara', 'Gujarat', 'tier2', 0.0780, 0.2700, 0.0420, 0.0300, 'swap_fraud', 'Similar to Surat patterns'),
('Patna', 'Bihar', 'tier2', 0.0900, 0.3100, 0.0600, 0.0450, 'cod_fraud', 'High COD preference'),
('Varanasi', 'Uttar Pradesh', 'tier3', 0.0950, 0.3200, 0.0700, 0.0500, 'cod_fraud', 'Delivery challenges'),
('Kanpur', 'Uttar Pradesh', 'tier3', 0.0920, 0.3100, 0.0650, 0.0480, 'cod_fraud', 'Similar to Varanasi'),
('Ranchi', 'Jharkhand', 'tier3', 0.0980, 0.3300, 0.0750, 0.0550, 'delivery_dispute', 'Logistics challenges'),
('Guwahati', 'Assam', 'tier3', 0.0900, 0.3000, 0.0680, 0.0600, 'delivery_dispute', 'Remote area challenges');

-- -----------------------------------------------------------------------------
-- Table: product_categories
-- Purpose: Product category hierarchy with return baselines
-- -----------------------------------------------------------------------------
CREATE TABLE product_categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name VARCHAR(100) NOT NULL,
    parent_category_id INTEGER,
    avg_return_rate DECIMAL(5,4) NOT NULL,
    wardrobing_risk VARCHAR(20),  -- 'low', 'medium', 'high', 'very_high'
    common_return_reasons TEXT,  -- JSON array
    avg_price_range_min DECIMAL(10,2),
    avg_price_range_max DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_category_id) REFERENCES product_categories(category_id)
);

-- Sample Categories Data
INSERT INTO product_categories (category_name, parent_category_id, avg_return_rate, wardrobing_risk, common_return_reasons, avg_price_range_min, avg_price_range_max) VALUES
('Women', NULL, 0.2500, 'high', '["size_issue", "quality", "color_mismatch", "style"]', 500, 15000),
('Men', NULL, 0.1800, 'medium', '["size_issue", "quality", "fit"]', 400, 12000),
('Kids', NULL, 0.2200, 'low', '["size_issue", "quality"]', 300, 5000),
('Footwear', NULL, 0.2000, 'medium', '["size_issue", "comfort", "quality"]', 500, 8000),
('Accessories', NULL, 0.1200, 'low', '["quality", "different_from_image"]', 200, 5000),
('Beauty', NULL, 0.1500, 'low', '["allergy", "shade_mismatch", "used"]', 100, 3000);

-- Sub-categories
INSERT INTO product_categories (category_name, parent_category_id, avg_return_rate, wardrobing_risk, common_return_reasons, avg_price_range_min, avg_price_range_max) VALUES
('Ethnic Wear', 1, 0.2800, 'very_high', '["size_issue", "quality", "color_mismatch", "fabric_quality"]', 800, 25000),
('Western Wear', 1, 0.2200, 'high', '["size_issue", "fit", "quality"]', 500, 8000),
('Lingerie', 1, 0.1500, 'low', '["size_issue", "comfort"]', 300, 3000),
('Casual Wear', 2, 0.1500, 'medium', '["size_issue", "fit"]', 400, 5000),
('Formal Wear', 2, 0.2000, 'high', '["size_issue", "fit", "quality"]', 800, 15000),
('Ethnic Men', 2, 0.2500, 'very_high', '["size_issue", "quality", "fabric"]', 1000, 20000),
('Sports Wear', 2, 0.1200, 'low', '["size_issue", "comfort"]', 500, 5000);

-- Sub-sub-categories (ethnic wear breakdown)
INSERT INTO product_categories (category_name, parent_category_id, avg_return_rate, wardrobing_risk, common_return_reasons, avg_price_range_min, avg_price_range_max) VALUES
('Sarees', 7, 0.2200, 'very_high', '["quality", "color_mismatch", "fabric"]', 500, 50000),
('Lehengas', 7, 0.3200, 'very_high', '["size_issue", "quality", "color", "heavy"]', 2000, 100000),
('Anarkali Kurtas', 7, 0.2800, 'very_high', '["size_issue", "fabric_quality", "color"]', 800, 15000),
('Kurta Sets', 7, 0.2500, 'high', '["size_issue", "fabric", "color"]', 600, 8000),
('Sherwanis', 12, 0.3000, 'very_high', '["size_issue", "quality", "fit"]', 3000, 50000);

-- ============================================================================
-- SECTION 2: CORE ENTITY TABLES
-- ============================================================================

-- -----------------------------------------------------------------------------
-- Table: users
-- Purpose: Customer profiles with behavioral attributes
-- -----------------------------------------------------------------------------
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(15),
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100),
    gender VARCHAR(10),  -- 'male', 'female', 'other'
    date_of_birth DATE,
    
    -- Address Information
    address_line1 VARCHAR(255),
    address_line2 VARCHAR(255),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10),
    region_id INTEGER,
    
    -- Account Information
    account_created_at TIMESTAMP NOT NULL,
    last_login_at TIMESTAMP,
    is_verified BOOLEAN DEFAULT FALSE,
    verification_type VARCHAR(50),  -- 'email', 'phone', 'both', 'none'
    
    -- Payment Preferences
    preferred_payment_method VARCHAR(50),  -- 'upi', 'card', 'cod', 'wallet', 'emi'
    has_saved_cards BOOLEAN DEFAULT FALSE,
    cod_blocked BOOLEAN DEFAULT FALSE,
    
    -- Behavioral Flags (computed/updated periodically)
    persona_type VARCHAR(50),  -- 'loyal_lakshmi', 'occasional_omkar', 'new_neha', 'risky_raj', 'festival_frenzy'
    lifetime_orders INTEGER DEFAULT 0,
    lifetime_returns INTEGER DEFAULT 0,
    lifetime_gmv DECIMAL(12,2) DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (region_id) REFERENCES regional_patterns(region_id)
);

-- Sample Users Data (Mix of personas)
INSERT INTO users (email, phone, first_name, last_name, gender, date_of_birth, address_line1, city, state, pincode, region_id, account_created_at, last_login_at, is_verified, verification_type, preferred_payment_method, has_saved_cards, persona_type, lifetime_orders, lifetime_returns, lifetime_gmv) VALUES
-- LOYAL LAKSHMI personas (40%)
('priya.sharma@gmail.com', '9876543210', 'Priya', 'Sharma', 'female', '1992-05-15', '42 Green Park', 'Mumbai', 'Maharashtra', '400001', 1, '2022-03-15 10:30:00', '2026-01-28 14:22:00', TRUE, 'both', 'upi', TRUE, 'loyal_lakshmi', 156, 12, 285000.00),
('lakshmi.iyer@yahoo.com', '9845612378', 'Lakshmi', 'Iyer', 'female', '1988-11-22', '15 Anna Nagar', 'Chennai', 'Tamil Nadu', '600040', 4, '2021-08-10 09:15:00', '2026-01-27 18:45:00', TRUE, 'both', 'card', TRUE, 'loyal_lakshmi', 203, 18, 412000.00),
('anita.desai@hotmail.com', '9823456789', 'Anita', 'Desai', 'female', '1985-02-28', '78 Koramangala', 'Bangalore', 'Karnataka', '560034', 3, '2020-12-01 11:00:00', '2026-01-28 20:10:00', TRUE, 'both', 'card', TRUE, 'loyal_lakshmi', 289, 24, 567000.00),
('sunita.reddy@gmail.com', '9912345678', 'Sunita', 'Reddy', 'female', '1990-07-08', '23 Banjara Hills', 'Hyderabad', 'Telangana', '500034', 6, '2022-01-20 16:30:00', '2026-01-26 12:00:00', TRUE, 'both', 'upi', TRUE, 'loyal_lakshmi', 134, 11, 198000.00),
('meera.kapoor@gmail.com', '9876123450', 'Meera', 'Kapoor', 'female', '1994-09-12', '56 Defence Colony', 'Delhi', 'Delhi', '110024', 2, '2021-05-05 08:45:00', '2026-01-28 22:30:00', TRUE, 'both', 'wallet', TRUE, 'loyal_lakshmi', 178, 14, 342000.00),
('rajesh.kumar@gmail.com', '9834567890', 'Rajesh', 'Kumar', 'male', '1987-03-25', '12 Salt Lake', 'Kolkata', 'West Bengal', '700091', 5, '2021-11-11 14:20:00', '2026-01-27 16:55:00', TRUE, 'both', 'upi', TRUE, 'loyal_lakshmi', 145, 10, 267000.00),
('deepa.nair@yahoo.com', '9745612389', 'Deepa', 'Nair', 'female', '1991-12-03', '89 MG Road', 'Pune', 'Maharashtra', '411001', 7, '2022-06-18 10:10:00', '2026-01-28 11:40:00', TRUE, 'both', 'card', TRUE, 'loyal_lakshmi', 112, 9, 187000.00),
('vikram.singh@gmail.com', '9812345670', 'Vikram', 'Singh', 'male', '1983-08-17', '34 Civil Lines', 'Chandigarh', 'Punjab', '160001', 11, '2020-09-22 13:30:00', '2026-01-26 19:25:00', TRUE, 'both', 'card', TRUE, 'loyal_lakshmi', 198, 15, 389000.00),

-- OCCASIONAL OMKAR personas (35%)
('amit.patel@gmail.com', '9876541230', 'Amit', 'Patel', 'male', '1995-04-10', '67 CG Road', 'Ahmedabad', 'Gujarat', '380009', 8, '2024-02-14 15:45:00', '2026-01-28 08:30:00', TRUE, 'email', 'upi', FALSE, 'occasional_omkar', 42, 8, 68000.00),
('sneha.gupta@yahoo.com', '9823451234', 'Sneha', 'Gupta', 'female', '1997-06-20', '23 Gomti Nagar', 'Lucknow', 'Uttar Pradesh', '226010', 10, '2024-06-30 11:20:00', '2026-01-27 21:15:00', TRUE, 'phone', 'cod', FALSE, 'occasional_omkar', 28, 6, 42000.00),
('karthik.r@gmail.com', '9845671234', 'Karthik', 'Ramanathan', 'male', '1993-01-15', '45 T Nagar', 'Chennai', 'Tamil Nadu', '600017', 4, '2024-04-10 09:00:00', '2026-01-28 17:45:00', TRUE, 'email', 'upi', TRUE, 'occasional_omkar', 35, 7, 52000.00),
('pooja.mehta@hotmail.com', '9876123456', 'Pooja', 'Mehta', 'female', '1996-10-05', '78 Satellite', 'Ahmedabad', 'Gujarat', '380015', 8, '2024-08-20 14:30:00', '2026-01-26 10:20:00', TRUE, 'both', 'card', TRUE, 'occasional_omkar', 31, 5, 48000.00),
('arjun.menon@gmail.com', '9745612345', 'Arjun', 'Menon', 'male', '1994-07-28', '12 Indiranagar', 'Bangalore', 'Karnataka', '560038', 3, '2024-03-05 16:15:00', '2026-01-28 13:50:00', TRUE, 'email', 'wallet', FALSE, 'occasional_omkar', 38, 9, 61000.00),
('divya.krishnan@yahoo.com', '9823456712', 'Divya', 'Krishnan', 'female', '1998-03-12', '56 Jubilee Hills', 'Hyderabad', 'Telangana', '500033', 6, '2024-05-15 10:45:00', '2026-01-27 19:30:00', TRUE, 'phone', 'upi', FALSE, 'occasional_omkar', 25, 4, 38000.00),
('rohit.verma@gmail.com', '9812345671', 'Rohit', 'Verma', 'male', '1992-11-30', '34 Malviya Nagar', 'Jaipur', 'Rajasthan', '302017', 9, '2024-01-08 12:00:00', '2026-01-28 16:40:00', TRUE, 'both', 'cod', FALSE, 'occasional_omkar', 44, 10, 72000.00),

-- NEW NEHA personas (15%)
('neha.agarwal@gmail.com', '9876541111', 'Neha', 'Agarwal', 'female', '2000-08-25', '89 Vaishali', 'Ghaziabad', 'Uttar Pradesh', '201010', 10, '2025-10-01 14:00:00', '2026-01-28 20:00:00', TRUE, 'email', 'cod', FALSE, 'new_neha', 8, 2, 12000.00),
('sanjay.rao@yahoo.com', '9845672222', 'Sanjay', 'Rao', 'male', '1999-02-14', '23 Whitefield', 'Bangalore', 'Karnataka', '560066', 3, '2025-11-15 10:30:00', '2026-01-27 15:20:00', TRUE, 'phone', 'upi', FALSE, 'new_neha', 6, 1, 9500.00),
('tanvi.shah@gmail.com', '9823453333', 'Tanvi', 'Shah', 'female', '2001-05-30', '45 Andheri', 'Mumbai', 'Maharashtra', '400069', 1, '2025-12-01 16:45:00', '2026-01-28 11:10:00', FALSE, 'none', 'cod', FALSE, 'new_neha', 4, 1, 6800.00),
('vivek.joshi@hotmail.com', '9876544444', 'Vivek', 'Joshi', 'male', '1998-09-08', '67 Aundh', 'Pune', 'Maharashtra', '411007', 7, '2025-09-20 09:15:00', '2026-01-26 18:30:00', TRUE, 'email', 'card', FALSE, 'new_neha', 10, 2, 15000.00),
('ritu.saxena@gmail.com', '9745615555', 'Ritu', 'Saxena', 'female', '2002-12-18', '12 Sector 62', 'Noida', 'Uttar Pradesh', '201301', 2, '2025-11-01 11:00:00', '2026-01-28 14:45:00', TRUE, 'phone', 'wallet', FALSE, 'new_neha', 7, 1, 11200.00),

-- RISKY RAJ personas (7%)
('rahul.malhotra@gmail.com', '9876545678', 'Rahul', 'Malhotra', 'male', '1996-01-20', '34 Dwarka', 'Delhi', 'Delhi', '110075', 2, '2025-06-10 13:30:00', '2026-01-28 23:15:00', TRUE, 'email', 'cod', FALSE, 'risky_raj', 32, 14, 89000.00),
('kavita.singh@yahoo.com', '9823456666', 'Kavita', 'Singh', 'female', '1997-04-15', '56 Varanasi Cantt', 'Varanasi', 'Uttar Pradesh', '221002', 17, '2025-07-22 10:00:00', '2026-01-27 20:40:00', FALSE, 'none', 'cod', FALSE, 'risky_raj', 28, 13, 67000.00),
('manish.kumar@gmail.com', '9812347777', 'Manish', 'Kumar', 'male', '1995-10-30', '78 Patna Junction', 'Patna', 'Bihar', '800001', 16, '2025-05-05 15:20:00', '2026-01-28 09:50:00', TRUE, 'phone', 'cod', FALSE, 'risky_raj', 25, 11, 52000.00),

-- FESTIVAL FRENZY personas (3%)
('preeti.sharma@gmail.com', '9876548888', 'Preeti', 'Sharma', 'female', '1993-06-12', '23 Greater Kailash', 'Delhi', 'Delhi', '110048', 2, '2024-09-15 12:00:00', '2026-01-28 21:30:00', TRUE, 'both', 'card', TRUE, 'festival_frenzy', 65, 28, 156000.00),
('arun.bhatia@yahoo.com', '9823459999', 'Arun', 'Bhatia', 'male', '1991-03-08', '45 Model Town', 'Jalandhar', 'Punjab', '144001', 11, '2024-10-01 14:45:00', '2026-01-27 17:20:00', TRUE, 'email', 'upi', FALSE, 'festival_frenzy', 48, 22, 124000.00);

-- -----------------------------------------------------------------------------
-- Table: user_trust_scores
-- Purpose: Dynamic trust scoring history for each user
-- -----------------------------------------------------------------------------
CREATE TABLE user_trust_scores (
    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    trust_score DECIMAL(5,4) NOT NULL,  -- 0.0000 to 1.0000
    score_components TEXT,  -- JSON with breakdown
    return_window_days INTEGER NOT NULL,  -- Assigned window based on score
    calculated_at TIMESTAMP NOT NULL,
    factors_considered TEXT,  -- JSON array of factors
    previous_score DECIMAL(5,4),
    score_change_reason TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Sample Trust Scores
INSERT INTO user_trust_scores (user_id, trust_score, score_components, return_window_days, calculated_at, factors_considered, previous_score, score_change_reason) VALUES
-- Loyal users (high trust, 30 days)
(1, 0.9200, '{"return_rate": 0.95, "timing": 0.90, "history": 0.92, "browsing": 0.88}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9150, 'Consistent good behavior'),
(2, 0.9400, '{"return_rate": 0.96, "timing": 0.92, "history": 0.94, "browsing": 0.90}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9380, 'Long-term loyalty'),
(3, 0.9600, '{"return_rate": 0.97, "timing": 0.95, "history": 0.96, "browsing": 0.92}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9580, 'Excellent track record'),
(4, 0.9100, '{"return_rate": 0.93, "timing": 0.88, "history": 0.91, "browsing": 0.86}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9050, 'Steady performer'),
(5, 0.9300, '{"return_rate": 0.94, "timing": 0.91, "history": 0.93, "browsing": 0.89}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9250, 'Improving steadily'),
(6, 0.9000, '{"return_rate": 0.92, "timing": 0.87, "history": 0.90, "browsing": 0.85}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.8950, 'Good history'),
(7, 0.8900, '{"return_rate": 0.91, "timing": 0.86, "history": 0.89, "browsing": 0.84}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.8850, 'Reliable customer'),
(8, 0.9250, '{"return_rate": 0.94, "timing": 0.90, "history": 0.93, "browsing": 0.88}', 30, '2026-01-28 00:00:00', '["return_rate", "account_age", "repurchase_rate", "review_quality"]', 0.9200, 'Consistent performer'),

-- Occasional users (medium trust, 21 days)
(9, 0.7200, '{"return_rate": 0.75, "timing": 0.70, "history": 0.72, "browsing": 0.68}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.7100, 'Building trust'),
(10, 0.6800, '{"return_rate": 0.70, "timing": 0.66, "history": 0.68, "browsing": 0.65}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.6700, 'Moderate patterns'),
(11, 0.7500, '{"return_rate": 0.78, "timing": 0.73, "history": 0.75, "browsing": 0.70}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.7400, 'Positive trend'),
(12, 0.7800, '{"return_rate": 0.80, "timing": 0.76, "history": 0.78, "browsing": 0.72}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.7700, 'Good recent behavior'),
(13, 0.7000, '{"return_rate": 0.72, "timing": 0.68, "history": 0.70, "browsing": 0.66}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.6900, 'Average performer'),
(14, 0.7600, '{"return_rate": 0.79, "timing": 0.74, "history": 0.76, "browsing": 0.71}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.7500, 'Steady improvement'),
(15, 0.6500, '{"return_rate": 0.68, "timing": 0.63, "history": 0.65, "browsing": 0.62}', 21, '2026-01-28 00:00:00', '["return_rate", "account_age", "pattern_consistency"]', 0.6400, 'Needs monitoring'),

-- New users (standard trust, 21 days - benefit of doubt)
(16, 0.6000, '{"return_rate": 0.60, "timing": 0.60, "history": 0.50, "browsing": 0.70}', 21, '2026-01-28 00:00:00', '["new_user_baseline", "initial_behavior"]', NULL, 'New user - default score'),
(17, 0.6200, '{"return_rate": 0.62, "timing": 0.62, "history": 0.52, "browsing": 0.72}', 21, '2026-01-28 00:00:00', '["new_user_baseline", "initial_behavior"]', 0.6000, 'Positive start'),
(18, 0.5800, '{"return_rate": 0.58, "timing": 0.58, "history": 0.48, "browsing": 0.68}', 21, '2026-01-28 00:00:00', '["new_user_baseline", "initial_behavior"]', 0.6000, 'Slight concern'),
(19, 0.6500, '{"return_rate": 0.65, "timing": 0.65, "history": 0.55, "browsing": 0.75}', 21, '2026-01-28 00:00:00', '["new_user_baseline", "initial_behavior"]', 0.6000, 'Good initial pattern'),
(20, 0.6100, '{"return_rate": 0.61, "timing": 0.61, "history": 0.51, "browsing": 0.71}', 21, '2026-01-28 00:00:00', '["new_user_baseline", "initial_behavior"]', 0.6000, 'Normal new user'),

-- Risky users (low trust, 10 days)
(21, 0.3500, '{"return_rate": 0.30, "timing": 0.35, "history": 0.38, "browsing": 0.40}', 10, '2026-01-28 00:00:00', '["high_return_rate", "timing_pattern", "event_correlation"]', 0.4000, 'Declining due to pattern'),
(22, 0.3000, '{"return_rate": 0.25, "timing": 0.30, "history": 0.32, "browsing": 0.35}', 10, '2026-01-28 00:00:00', '["high_return_rate", "cod_issues", "regional_risk"]', 0.3500, 'Multiple red flags'),
(23, 0.3200, '{"return_rate": 0.28, "timing": 0.32, "history": 0.35, "browsing": 0.38}', 10, '2026-01-28 00:00:00', '["high_return_rate", "cod_issues", "regional_risk"]', 0.3800, 'Continued concerns'),

-- Festival frenzy users (low trust during events, 10-14 days)
(24, 0.4200, '{"return_rate": 0.40, "timing": 0.42, "history": 0.45, "browsing": 0.48}', 14, '2026-01-28 00:00:00', '["event_correlation", "wardrobing_pattern", "high_value_returns"]', 0.4500, 'Event-based patterns'),
(25, 0.3800, '{"return_rate": 0.35, "timing": 0.38, "history": 0.40, "browsing": 0.42}', 10, '2026-01-28 00:00:00', '["event_correlation", "wardrobing_pattern", "high_value_returns"]', 0.4200, 'Clear wardrobing');

-- -----------------------------------------------------------------------------
-- Table: products
-- Purpose: Product catalog with attributes for fraud analysis
-- -----------------------------------------------------------------------------
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    brand VARCHAR(100),
    category_id INTEGER NOT NULL,
    
    -- Pricing
    mrp DECIMAL(10,2) NOT NULL,
    selling_price DECIMAL(10,2) NOT NULL,
    discount_percentage DECIMAL(5,2),
    
    -- Product Details
    description TEXT,
    color VARCHAR(50),
    size_available TEXT,  -- JSON array
    material VARCHAR(100),
    
    -- Ratings & Reviews Summary
    avg_rating DECIMAL(3,2),
    total_reviews INTEGER DEFAULT 0,
    total_ratings INTEGER DEFAULT 0,
    
    -- Return Statistics (computed)
    return_rate DECIMAL(5,4),
    common_return_reason TEXT,  -- JSON
    quality_complaint_count INTEGER DEFAULT 0,
    
    -- Fraud Risk Indicators
    wardrobing_risk_score DECIMAL(5,4),  -- 0-1 scale
    is_high_value BOOLEAN DEFAULT FALSE,
    is_occasion_wear BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (category_id) REFERENCES product_categories(category_id)
);

-- Sample Products Data
INSERT INTO products (sku, product_name, brand, category_id, mrp, selling_price, discount_percentage, description, color, size_available, material, avg_rating, total_reviews, total_ratings, return_rate, common_return_reason, quality_complaint_count, wardrobing_risk_score, is_high_value, is_occasion_wear) VALUES
-- Ethnic Wear - High wardrobing risk
('ETH001', 'Floral Print Anarkali Kurta with Dupatta', 'Libas', 16, 1999.00, 1299.00, 35, 'Beautiful floral printed anarkali kurta in georgette fabric with matching dupatta. Perfect for festive occasions.', 'Pink', '["XS", "S", "M", "L", "XL", "XXL"]', 'Georgette', 3.90, 1247, 3456, 0.2800, '{"fabric_quality": 203, "size_issue": 156, "color_mismatch": 89}', 203, 0.7500, FALSE, TRUE),
('ETH002', 'Designer Embroidered Lehenga Choli Set', 'Kalini', 15, 12999.00, 8999.00, 31, 'Stunning designer lehenga with heavy embroidery work. Includes choli and dupatta. Ideal for weddings and sangeet.', 'Maroon', '["S", "M", "L", "XL"]', 'Silk Blend', 4.20, 856, 2134, 0.3200, '{"size_issue": 178, "heavy_weight": 92, "quality": 67}', 67, 0.9200, TRUE, TRUE),
('ETH003', 'Banarasi Silk Saree with Blouse Piece', 'Mimosa', 14, 8999.00, 5999.00, 33, 'Authentic Banarasi silk saree with traditional motifs. Comes with unstitched blouse piece.', 'Red Gold', '["Free Size"]', 'Pure Silk', 4.50, 2341, 5678, 0.1800, '{"different_from_image": 45, "fabric_feel": 38}', 38, 0.8000, TRUE, TRUE),
('ETH004', 'Cotton Kurta Set with Palazzo', 'Anouk', 17, 1499.00, 999.00, 33, 'Comfortable cotton kurta with matching palazzo pants. Perfect for daily wear.', 'Blue', '["XS", "S", "M", "L", "XL", "XXL"]', 'Cotton', 4.10, 3456, 8765, 0.2200, '{"size_issue": 234, "fabric_thin": 123}', 123, 0.4500, FALSE, FALSE),
('ETH005', 'Heavy Work Bridal Lehenga', 'Sabyasachi Style', 15, 45999.00, 35999.00, 22, 'Exquisite bridal lehenga with heavy zari and stone work. A statement piece for your special day.', 'Red', '["S", "M", "L"]', 'Raw Silk', 4.60, 234, 567, 0.3500, '{"size_issue": 45, "weight_heavy": 23, "quality_expectation": 12}', 12, 0.9500, TRUE, TRUE),
('ETH006', 'Printed Rayon Kurta', 'W', 16, 999.00, 699.00, 30, 'Casual printed kurta in soft rayon fabric. Comfortable for everyday wear.', 'Yellow', '["XS", "S", "M", "L", "XL", "XXL"]', 'Rayon', 4.00, 5678, 12345, 0.2000, '{"size_issue": 345, "color_fade": 123}', 78, 0.3500, FALSE, FALSE),

-- Men's Ethnic - High occasion wear
('MEN001', 'Designer Sherwani with Churidar', 'Manyavar', 18, 15999.00, 12999.00, 19, 'Royal designer sherwani in jacquard fabric with matching churidar. Perfect for groom or wedding guests.', 'Ivory Gold', '["38", "40", "42", "44", "46"]', 'Jacquard', 4.30, 567, 1234, 0.3000, '{"size_issue": 89, "fit": 67, "quality": 34}', 34, 0.8800, TRUE, TRUE),
('MEN002', 'Silk Kurta Pajama Set', 'Sojanya', 12, 3999.00, 2799.00, 30, 'Premium silk kurta with comfortable pajama. Ideal for festivals and celebrations.', 'Navy Blue', '["S", "M", "L", "XL", "XXL"]', 'Art Silk', 4.10, 1234, 2345, 0.2500, '{"size_issue": 156, "fabric": 78}', 45, 0.7000, FALSE, TRUE),

-- Western Wear
('WES001', 'Fitted Blazer with Slim Fit Trousers', 'Van Heusen', 11, 8999.00, 5999.00, 33, 'Professional fitted blazer with matching slim fit trousers. Perfect for formal occasions.', 'Black', '["38", "40", "42", "44"]', 'Polyester Blend', 4.20, 890, 1567, 0.2200, '{"fit_issue": 123, "size": 89}', 34, 0.6500, TRUE, TRUE),
('WES002', 'Sequin Party Dress', 'Forever 21', 8, 3499.00, 2499.00, 29, 'Glamorous sequin dress perfect for parties and celebrations.', 'Gold', '["XS", "S", "M", "L"]', 'Sequin Fabric', 3.80, 456, 789, 0.3200, '{"quality": 67, "size": 45, "uncomfortable": 34}', 67, 0.8500, FALSE, TRUE),
('WES003', 'Cotton Casual Shirt', 'Allen Solly', 10, 1799.00, 1199.00, 33, 'Comfortable cotton casual shirt for everyday wear.', 'White', '["S", "M", "L", "XL", "XXL"]', 'Cotton', 4.30, 4567, 9876, 0.1200, '{"size_issue": 234, "fit": 123}', 45, 0.2500, FALSE, FALSE),

-- Footwear
('FTW001', 'Embellished Heels for Wedding', 'Metro', 4, 3999.00, 2999.00, 25, 'Beautiful embellished heels perfect for weddings and special occasions.', 'Gold', '["36", "37", "38", "39", "40"]', 'Synthetic', 3.70, 678, 1234, 0.2800, '{"comfort": 156, "size": 89, "quality": 45}', 45, 0.7500, FALSE, TRUE),
('FTW002', 'Running Sports Shoes', 'Nike', 4, 7999.00, 5999.00, 25, 'High-performance running shoes with advanced cushioning technology.', 'Black Red', '["7", "8", "9", "10", "11"]', 'Mesh', 4.50, 2345, 5678, 0.1500, '{"size_issue": 234, "comfort": 67}', 23, 0.3000, TRUE, FALSE),
('FTW003', 'Casual Loafers', 'Woodland', 4, 3499.00, 2499.00, 29, 'Comfortable casual loafers for everyday wear.', 'Brown', '["7", "8", "9", "10", "11"]', 'Genuine Leather', 4.20, 1234, 2345, 0.1800, '{"size_issue": 156, "comfort": 45}', 23, 0.3500, FALSE, FALSE),

-- Beauty Products
('BTY001', 'Foundation with SPF', 'Maybelline', 6, 699.00, 549.00, 21, 'Long-lasting foundation with sun protection. Natural finish.', 'Natural Beige', '["Free Size"]', NULL, 4.00, 3456, 7890, 0.1800, '{"shade_mismatch": 234, "allergy": 45, "quality": 34}', 34, 0.2000, FALSE, FALSE),
('BTY002', 'Lipstick Matte Collection', 'MAC', 6, 1950.00, 1750.00, 10, 'Iconic matte lipstick in classic shades.', 'Ruby Woo', '["Free Size"]', NULL, 4.60, 5678, 12345, 0.0800, '{"shade_different": 123, "texture": 45}', 23, 0.1500, FALSE, FALSE);

-- -----------------------------------------------------------------------------
-- Table: product_similarities
-- Purpose: Similarity mappings for cross-reference analysis
-- -----------------------------------------------------------------------------
CREATE TABLE product_similarities (
    similarity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id_1 INTEGER NOT NULL,
    product_id_2 INTEGER NOT NULL,
    similarity_score DECIMAL(5,4) NOT NULL,  -- 0-1 scale
    similarity_factors TEXT,  -- JSON with factors
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id_1) REFERENCES products(product_id),
    FOREIGN KEY (product_id_2) REFERENCES products(product_id)
);

-- Sample Similarities
INSERT INTO product_similarities (product_id_1, product_id_2, similarity_score, similarity_factors) VALUES
(1, 4, 0.8700, '{"category": 1.0, "price_range": 0.85, "material": 0.80, "occasion": 0.75}'),
(1, 6, 0.8200, '{"category": 1.0, "price_range": 0.90, "material": 0.70, "occasion": 0.65}'),
(2, 5, 0.9100, '{"category": 1.0, "price_range": 0.75, "material": 0.95, "occasion": 1.0}'),
(3, 2, 0.7500, '{"category": 0.90, "price_range": 0.80, "material": 0.60, "occasion": 0.95}'),
(7, 8, 0.8500, '{"category": 1.0, "price_range": 0.70, "material": 0.90, "occasion": 1.0}'),
(9, 10, 0.7800, '{"category": 0.95, "price_range": 0.85, "material": 0.65, "occasion": 0.90}'),
(12, 13, 0.6500, '{"category": 1.0, "price_range": 0.50, "material": 0.70, "occasion": 0.60}');

-- ============================================================================
-- SECTION 3: TRANSACTION TABLES
-- ============================================================================

-- -----------------------------------------------------------------------------
-- Table: orders
-- Purpose: Customer orders with metadata
-- -----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    
    -- Order Details
    order_date TIMESTAMP NOT NULL,
    order_status VARCHAR(50) NOT NULL,  -- 'pending', 'confirmed', 'shipped', 'delivered', 'cancelled'
    
    -- Amounts
    subtotal DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    shipping_charge DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    
    -- Payment
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(50) NOT NULL,  -- 'pending', 'paid', 'failed', 'refunded'
    
    -- Shipping
    shipping_address TEXT,
    delivery_date TIMESTAMP,
    
    -- Dynamic Return Window (assigned at order time)
    return_window_days INTEGER NOT NULL,
    return_deadline DATE,
    
    -- Event Correlation
    nearby_event_id INTEGER,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (nearby_event_id) REFERENCES events_calendar(event_id)
);

-- Sample Orders Data
INSERT INTO orders (order_number, user_id, order_date, order_status, subtotal, discount_amount, shipping_charge, total_amount, payment_method, payment_status, shipping_address, delivery_date, return_window_days, return_deadline, nearby_event_id) VALUES
-- Loyal user orders (Priya - user 1)
('MYN2025100001', 1, '2025-10-18 14:30:00', 'delivered', 8999.00, 1500.00, 0, 7499.00, 'upi', 'paid', '42 Green Park, Mumbai, 400001', '2025-10-21 11:00:00', 30, '2025-11-20', 1),
('MYN2025110015', 1, '2025-11-05 10:15:00', 'delivered', 2598.00, 400.00, 0, 2198.00, 'card', 'paid', '42 Green Park, Mumbai, 400001', '2025-11-08 14:30:00', 30, '2025-12-08', 4),
('MYN2026010089', 1, '2026-01-15 16:45:00', 'delivered', 1299.00, 200.00, 0, 1099.00, 'upi', 'paid', '42 Green Park, Mumbai, 400001', '2026-01-18 10:00:00', 30, '2026-02-17', 5),

-- More loyal user orders
('MYN2025090034', 2, '2025-09-15 09:00:00', 'delivered', 5999.00, 1000.00, 0, 4999.00, 'card', 'paid', '15 Anna Nagar, Chennai, 600040', '2025-09-18 12:00:00', 30, '2025-10-18', NULL),
('MYN2025120078', 3, '2025-12-10 11:30:00', 'delivered', 35999.00, 5000.00, 0, 30999.00, 'emi', 'paid', '78 Koramangala, Bangalore, 560034', '2025-12-14 10:00:00', 30, '2026-01-13', 10),

-- Occasional user orders (Amit - user 9)
('MYN2025100089', 9, '2025-10-15 19:30:00', 'delivered', 2499.00, 300.00, 50, 2249.00, 'upi', 'paid', '67 CG Road, Ahmedabad, 380009', '2025-10-19 11:00:00', 21, '2025-11-09', 9),
('MYN2026010156', 9, '2026-01-20 21:45:00', 'delivered', 12999.00, 2000.00, 0, 10999.00, 'cod', 'paid', '67 CG Road, Ahmedabad, 380009', '2026-01-24 14:00:00', 21, '2026-02-14', 5),

-- New user orders (Neha - user 16)
('MYN2025120234', 16, '2025-12-05 15:00:00', 'delivered', 1299.00, 200.00, 50, 1149.00, 'cod', 'paid', '89 Vaishali, Ghaziabad, 201010', '2025-12-09 16:00:00', 21, '2025-12-30', NULL),
('MYN2026010298', 16, '2026-01-22 20:30:00', 'delivered', 2999.00, 500.00, 0, 2499.00, 'cod', 'paid', '89 Vaishali, Ghaziabad, 201010', '2026-01-26 11:00:00', 21, '2026-02-16', 5),

-- Risky user orders (Rahul - user 21) - near events
('MYN2025101567', 21, '2025-10-18 23:45:00', 'delivered', 8999.00, 1000.00, 0, 7999.00, 'cod', 'paid', '34 Dwarka, Delhi, 110075', '2025-10-22 15:00:00', 10, '2025-11-01', 1),
('MYN2025112345', 21, '2025-11-10 22:30:00', 'delivered', 12999.00, 1500.00, 0, 11499.00, 'cod', 'paid', '34 Dwarka, Delhi, 110075', '2025-11-14 12:00:00', 10, '2025-11-24', 4),
('MYN2026010456', 21, '2026-01-25 21:00:00', 'delivered', 5999.00, 800.00, 0, 5199.00, 'cod', 'paid', '34 Dwarka, Delhi, 110075', '2026-01-28 14:00:00', 10, '2026-02-07', 6),

-- Festival frenzy orders (Preeti - user 24)
('MYN2025101890', 24, '2025-10-19 18:00:00', 'delivered', 45999.00, 8000.00, 0, 37999.00, 'card', 'paid', '23 Greater Kailash, Delhi, 110048', '2025-10-22 10:00:00', 14, '2025-11-05', 1),
('MYN2025102234', 24, '2025-10-20 14:30:00', 'delivered', 8999.00, 1500.00, 0, 7499.00, 'card', 'paid', '23 Greater Kailash, Delhi, 110048', '2025-10-23 11:00:00', 14, '2025-11-06', 1),
('MYN2025110567', 24, '2025-11-02 16:00:00', 'delivered', 15999.00, 2500.00, 0, 13499.00, 'upi', 'paid', '23 Greater Kailash, Delhi, 110048', '2025-11-05 12:00:00', 14, '2025-11-19', 4);

-- -----------------------------------------------------------------------------
-- Table: order_items
-- Purpose: Individual items in each order
-- -----------------------------------------------------------------------------
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    size VARCHAR(20),
    unit_price DECIMAL(10,2) NOT NULL,
    discount_applied DECIMAL(10,2) DEFAULT 0,
    final_price DECIMAL(10,2) NOT NULL,
    item_status VARCHAR(50) NOT NULL,  -- 'ordered', 'shipped', 'delivered', 'return_requested', 'returned', 'kept'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Sample Order Items
INSERT INTO order_items (order_id, product_id, quantity, size, unit_price, discount_applied, final_price, item_status) VALUES
-- Order 1 items (Priya's Diwali order)
(1, 2, 1, 'M', 8999.00, 1500.00, 7499.00, 'kept'),

-- Order 2 items
(2, 1, 1, 'M', 1299.00, 200.00, 1099.00, 'kept'),
(2, 6, 1, 'L', 699.00, 100.00, 599.00, 'kept'),

-- Order 3 items (recent order - potential return)
(3, 1, 1, 'L', 1299.00, 200.00, 1099.00, 'delivered'),

-- Order 4 items
(4, 3, 1, 'Free Size', 5999.00, 1000.00, 4999.00, 'kept'),

-- Order 5 items (high value)
(5, 5, 1, 'M', 35999.00, 5000.00, 30999.00, 'kept'),

-- Order 6 items (Amit's party dress)
(6, 10, 1, 'S', 2499.00, 300.00, 2199.00, 'return_requested'),

-- Order 7 items (Amit's sherwani - wedding season)
(7, 7, 1, '42', 12999.00, 2000.00, 10999.00, 'delivered'),

-- Order 8 items (Neha's first orders)
(8, 1, 1, 'S', 1299.00, 200.00, 1099.00, 'kept'),

-- Order 9 items
(9, 12, 1, '38', 2999.00, 500.00, 2499.00, 'delivered'),

-- Order 10 items (Risky Rahul - Diwali)
(10, 2, 1, 'L', 8999.00, 1000.00, 7999.00, 'return_requested'),

-- Order 11 items (Risky Rahul - Wedding)
(11, 7, 1, '44', 12999.00, 1500.00, 11499.00, 'return_requested'),

-- Order 12 items (Risky Rahul - Republic Day)
(12, 9, 1, '42', 5999.00, 800.00, 5199.00, 'delivered'),

-- Order 13 items (Festival Preeti - Diwali heavy lehenga)
(13, 5, 1, 'M', 35999.00, 5000.00, 30999.00, 'return_requested'),

-- Order 14 items (Festival Preeti)
(14, 2, 1, 'S', 8999.00, 1500.00, 7499.00, 'return_requested'),

-- Order 15 items (Festival Preeti - Sherwani for someone)
(15, 7, 1, '40', 15999.00, 2500.00, 13499.00, 'return_requested');

-- ============================================================================
-- SECTION 4: BEHAVIORAL DATA TABLES
-- ============================================================================

-- -----------------------------------------------------------------------------
-- Table: browsing_sessions
-- Purpose: User browsing sessions on app/web
-- -----------------------------------------------------------------------------
CREATE TABLE browsing_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_start TIMESTAMP NOT NULL,
    session_end TIMESTAMP,
    device_type VARCHAR(50),  -- 'mobile_app', 'mobile_web', 'desktop'
    platform VARCHAR(50),  -- 'ios', 'android', 'web'
    session_duration_seconds INTEGER,
    pages_viewed INTEGER DEFAULT 0,
    products_viewed INTEGER DEFAULT 0,
    products_added_to_cart INTEGER DEFAULT 0,
    products_purchased INTEGER DEFAULT 0,
    is_purchase_session BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Sample Browsing Sessions
INSERT INTO browsing_sessions (user_id, session_start, session_end, device_type, platform, session_duration_seconds, pages_viewed, products_viewed, products_added_to_cart, products_purchased, is_purchase_session) VALUES
-- Priya's deliberate browsing (Loyal user)
(1, '2026-01-15 16:00:00', '2026-01-15 16:45:00', 'mobile_app', 'ios', 2700, 15, 8, 2, 1, TRUE),
(1, '2026-01-14 20:00:00', '2026-01-14 20:30:00', 'mobile_app', 'ios', 1800, 12, 6, 0, 0, FALSE),
(1, '2026-01-13 14:00:00', '2026-01-13 14:20:00', 'desktop', 'web', 1200, 8, 4, 1, 0, FALSE),

-- Amit's mixed browsing (Occasional user)
(9, '2026-01-20 21:30:00', '2026-01-20 21:48:00', 'mobile_app', 'android', 1080, 6, 4, 1, 1, TRUE),
(9, '2025-10-15 19:15:00', '2025-10-15 19:32:00', 'mobile_app', 'android', 1020, 5, 3, 1, 1, TRUE),

-- Neha's new user browsing
(16, '2026-01-22 20:15:00', '2026-01-22 20:32:00', 'mobile_app', 'android', 1020, 8, 5, 2, 1, TRUE),
(16, '2025-12-05 14:45:00', '2025-12-05 15:02:00', 'mobile_web', 'android', 1020, 6, 4, 1, 1, TRUE),

-- Rahul's impulsive browsing (Risky user) - late night, quick purchases
(21, '2025-10-18 23:30:00', '2025-10-18 23:47:00', 'mobile_app', 'android', 1020, 3, 2, 1, 1, TRUE),
(21, '2025-11-10 22:15:00', '2025-11-10 22:32:00', 'mobile_app', 'android', 1020, 4, 2, 1, 1, TRUE),
(21, '2026-01-25 20:45:00', '2026-01-25 21:02:00', 'mobile_app', 'android', 1020, 3, 2, 1, 1, TRUE),

-- Preeti's festival browsing (Festival frenzy) - bulk viewing before events
(24, '2025-10-19 17:30:00', '2025-10-19 18:05:00', 'mobile_app', 'ios', 2100, 25, 15, 3, 1, TRUE),
(24, '2025-10-20 14:00:00', '2025-10-20 14:35:00', 'desktop', 'web', 2100, 20, 12, 2, 1, TRUE),
(24, '2025-11-02 15:30:00', '2025-11-02 16:05:00', 'mobile_app', 'ios', 2100, 18, 10, 2, 1, TRUE);

-- -----------------------------------------------------------------------------
-- Table: browsing_events
-- Purpose: Detailed click and view events within sessions
-- -----------------------------------------------------------------------------
CREATE TABLE browsing_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    event_type VARCHAR(50) NOT NULL,  -- 'page_view', 'product_view', 'add_to_cart', 'remove_from_cart', 'size_chart_view', 'review_read', 'image_zoom', 'compare', 'wishlist_add'
    product_id INTEGER,
    event_timestamp TIMESTAMP NOT NULL,
    time_spent_seconds INTEGER,  -- Time on this event/page
    scroll_depth_percentage INTEGER,  -- How far they scrolled
    event_metadata TEXT,  -- JSON with additional data
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES browsing_sessions(session_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Sample Browsing Events - Priya (deliberate buyer)
INSERT INTO browsing_events (session_id, user_id, event_type, product_id, event_timestamp, time_spent_seconds, scroll_depth_percentage, event_metadata) VALUES
(1, 1, 'product_view', 1, '2026-01-15 16:05:00', 180, 95, '{"source": "search", "search_term": "anarkali kurta"}'),
(1, 1, 'size_chart_view', 1, '2026-01-15 16:08:00', 45, 100, '{"viewed_sizes": ["M", "L"]}'),
(1, 1, 'review_read', 1, '2026-01-15 16:09:00', 120, 80, '{"reviews_read": 8, "filtered_by": "most_helpful"}'),
(1, 1, 'image_zoom', 1, '2026-01-15 16:12:00', 30, NULL, '{"images_viewed": 5}'),
(1, 1, 'product_view', 4, '2026-01-15 16:15:00', 90, 85, '{"source": "similar_products"}'),
(1, 1, 'product_view', 6, '2026-01-15 16:18:00', 75, 80, '{"source": "similar_products"}'),
(1, 1, 'compare', NULL, '2026-01-15 16:22:00', 120, NULL, '{"products_compared": [1, 4, 6]}'),
(1, 1, 'add_to_cart', 1, '2026-01-15 16:25:00', 5, NULL, '{"size": "L", "quantity": 1}'),

-- Sample Browsing Events - Rahul (impulsive buyer)
(7, 21, 'product_view', 2, '2025-10-18 23:32:00', 25, 40, '{"source": "homepage_banner"}'),
(7, 21, 'add_to_cart', 2, '2025-10-18 23:33:00', 5, NULL, '{"size": "L", "quantity": 1}'),
-- No size chart, no reviews, no comparison - direct purchase

(8, 21, 'product_view', 7, '2025-11-10 22:18:00', 35, 45, '{"source": "search", "search_term": "sherwani"}'),
(8, 21, 'add_to_cart', 7, '2025-11-10 22:20:00', 5, NULL, '{"size": "44", "quantity": 1}'),
-- Quick purchase again

-- Sample Browsing Events - Preeti (festival frenzy - bulk viewing)
(10, 24, 'product_view', 5, '2025-10-19 17:35:00', 60, 70, '{"source": "search", "search_term": "bridal lehenga"}'),
(10, 24, 'product_view', 2, '2025-10-19 17:38:00', 45, 65, '{"source": "similar_products"}'),
(10, 24, 'product_view', 3, '2025-10-19 17:42:00', 40, 60, '{"source": "similar_products"}'),
(10, 24, 'size_chart_view', 5, '2025-10-19 17:45:00', 20, 100, '{"viewed_sizes": ["M"]}'),
(10, 24, 'add_to_cart', 5, '2025-10-19 17:50:00', 5, NULL, '{"size": "M", "quantity": 1}'),
(10, 24, 'add_to_cart', 2, '2025-10-19 17:52:00', 5, NULL, '{"size": "S", "quantity": 1}'),
(10, 24, 'add_to_cart', 3, '2025-10-19 17:54:00', 5, NULL, '{"size": "Free Size", "quantity": 1}');

-- -----------------------------------------------------------------------------
-- Table: reviews
-- Purpose: Customer reviews for products (used for cross-reference)
-- -----------------------------------------------------------------------------
CREATE TABLE reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    order_id INTEGER,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review_title VARCHAR(255),
    review_text TEXT,
    
    -- Review Metadata
    is_verified_purchase BOOLEAN DEFAULT TRUE,
    helpful_votes INTEGER DEFAULT 0,
    images_attached INTEGER DEFAULT 0,
    
    -- Sentiment Analysis (computed)
    sentiment_score DECIMAL(5,4),  -- -1 to 1
    quality_mentioned BOOLEAN DEFAULT FALSE,
    fit_mentioned BOOLEAN DEFAULT FALSE,
    value_mentioned BOOLEAN DEFAULT FALSE,
    
    review_date TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- Sample Reviews (important for cross-reference analysis)
INSERT INTO reviews (user_id, product_id, order_id, rating, review_title, review_text, is_verified_purchase, helpful_votes, images_attached, sentiment_score, quality_mentioned, fit_mentioned, value_mentioned, review_date) VALUES
-- Priya's reviews (consistent, helpful)
(1, 2, 1, 4, 'Beautiful lehenga for the price', 'Wore this to my cousin''s sangeet. The embroidery is beautiful and I got many compliments. Fabric is decent for the price point. Size M fits perfectly for 32-34 bust. Only removing one star because the dupatta was slightly different shade.', TRUE, 45, 2, 0.7500, TRUE, TRUE, TRUE, '2025-10-28 10:00:00'),
(1, 4, NULL, 4, 'Comfortable daily wear', 'Nice cotton kurta for office. Fabric is soft and breathable. Fits true to size. Good value for money.', TRUE, 23, 1, 0.8000, TRUE, TRUE, TRUE, '2025-08-15 14:00:00'),
(1, 6, NULL, 5, 'Perfect casual kurta', 'Love this! Fabric is soft, color is exactly as shown. Wearing it regularly. Highly recommend.', TRUE, 34, 1, 0.9000, TRUE, TRUE, TRUE, '2025-06-20 11:00:00'),

-- Lakshmi's reviews (detailed, quality-focused)
(2, 3, 4, 5, 'Authentic Banarasi quality', 'Genuine Banarasi silk with beautiful zari work. The weight and drape are perfect. Worth every rupee. Wore to my daughter''s engagement.', TRUE, 89, 3, 0.9500, TRUE, FALSE, TRUE, '2025-09-25 16:00:00'),
(2, 1, NULL, 3, 'Fabric could be better', 'Design is nice but fabric feels thin for the price. Okay for one-time wear but won''t last many washes. Size runs slightly large.', TRUE, 56, 1, 0.2000, TRUE, TRUE, TRUE, '2025-07-10 12:00:00'),

-- Anita's reviews
(3, 5, 5, 5, 'Worth the investment', 'This lehenga made me feel like a princess at my friend''s wedding! The craftsmanship is exceptional. Yes it''s heavy but that''s expected for bridal wear. Size chart is accurate.', TRUE, 123, 4, 0.9500, TRUE, TRUE, TRUE, '2025-12-20 10:00:00'),

-- Amit's reviews (mixed)
(9, 10, 6, 3, 'Looks good but uncomfortable', 'Sequins are pretty but the dress is quite uncomfortable after a few hours. Good for photos but not for dancing. Sizing is accurate though.', TRUE, 34, 1, 0.3500, TRUE, TRUE, FALSE, '2025-10-25 14:00:00'),

-- Rahul's reviews (inconsistent with return claims)
(21, 2, 10, 5, 'Amazing lehenga!', 'Absolutely stunning! Wore it to Diwali party and got so many compliments. Quality is excellent. Perfect fit!', TRUE, 12, 1, 0.9000, TRUE, TRUE, FALSE, '2025-10-26 20:00:00'),
-- Note: Rahul gave 5 stars but then returned claiming "quality issue" - INCONSISTENCY DETECTED

-- Preeti's reviews (pattern of praise then return)
(24, 2, NULL, 5, 'Perfect for sangeet', 'Gorgeous lehenga! Wore to my cousin''s sangeet. So many compliments!', TRUE, 8, 2, 0.9000, TRUE, FALSE, FALSE, '2025-09-15 11:00:00');
-- Note: Preeti praised similar product but returns her orders - potential wardrobing

-- ============================================================================
-- SECTION 5: RETURN & FRAUD DETECTION TABLES
-- ============================================================================

-- -----------------------------------------------------------------------------
-- Table: returns
-- Purpose: Return requests with all details
-- -----------------------------------------------------------------------------
CREATE TABLE returns (
    return_id INTEGER PRIMARY KEY AUTOINCREMENT,
    return_number VARCHAR(50) UNIQUE NOT NULL,
    order_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    
    -- Return Details
    return_requested_at TIMESTAMP NOT NULL,
    return_reason VARCHAR(100) NOT NULL,
    return_reason_detail TEXT,
    
    -- Return Timing Analysis
    days_since_delivery INTEGER NOT NULL,
    is_near_deadline BOOLEAN DEFAULT FALSE,  -- Within 5 days of deadline
    
    -- Refund Details
    refund_type VARCHAR(50),  -- 'full_refund', 'store_credit', 'exchange', 'partial_refund'
    refund_amount DECIMAL(10,2),
    
    -- Status
    return_status VARCHAR(50) NOT NULL,  -- 'pending', 'approved', 'rejected', 'escalated', 'completed'
    
    -- AI Decision
    ai_decision VARCHAR(50),  -- 'approve', 'soft_decline', 'escalate'
    ai_confidence_score DECIMAL(5,4),
    ai_decision_at TIMESTAMP,
    
    -- Final Outcome
    final_decision VARCHAR(50),
    final_decision_by VARCHAR(50),  -- 'ai', 'manual_review', 'customer_service'
    final_decision_at TIMESTAMP,
    
    -- Event Correlation
    nearby_event_id INTEGER,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (item_id) REFERENCES order_items(item_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (nearby_event_id) REFERENCES events_calendar(event_id)
);

-- Sample Returns Data
INSERT INTO returns (return_number, order_id, item_id, user_id, return_requested_at, return_reason, return_reason_detail, days_since_delivery, is_near_deadline, refund_type, refund_amount, return_status, ai_decision, ai_confidence_score, ai_decision_at, final_decision, final_decision_by, final_decision_at, nearby_event_id) VALUES
-- Genuine return from loyal user (Priya)
('RET2026010001', 3, 3, 1, '2026-01-22 10:30:00', 'quality_issue', 'The fabric feels thinner than my previous purchases of similar kurtas. Not as expected.', 4, FALSE, 'full_refund', 1099.00, 'pending', NULL, NULL, NULL, NULL, NULL, NULL, NULL),

-- Suspicious return from occasional user (Amit) - party dress after party
('RET2025100089', 6, 6, 9, '2025-10-24 14:00:00', 'quality_issue', 'Quality not as expected', 5, FALSE, 'full_refund', 2199.00, 'completed', 'approve', 0.7200, '2025-10-24 14:01:00', 'approve', 'ai', '2025-10-24 14:01:00', 9),

-- Highly suspicious return (Rahul - Diwali lehenga after Diwali)
('RET2025102567', 10, 10, 21, '2025-10-28 18:00:00', 'quality_issue', 'Quality not good', 6, FALSE, 'store_credit', 7999.00, 'completed', 'soft_decline', 0.8500, '2025-10-28 18:01:00', 'soft_decline', 'ai', '2025-10-28 18:01:00', 1),

-- Another suspicious return (Rahul - Sherwani after wedding)
('RET2025112345', 11, 11, 21, '2025-11-20 20:00:00', 'size_issue', 'Size did not fit properly', 6, FALSE, 'full_refund', 11499.00, 'escalated', 'escalate', 0.9100, '2025-11-20 20:01:00', 'reject', 'manual_review', '2025-11-21 10:00:00', 4),

-- Festival frenzy returns (Preeti - multiple high value items)
('RET2025103456', 13, 13, 24, '2025-10-30 16:00:00', 'quality_issue', 'Not satisfied with quality', 8, FALSE, 'full_refund', 30999.00, 'escalated', 'escalate', 0.9200, '2025-10-30 16:01:00', 'reject', 'manual_review', '2025-10-31 11:00:00', 1),
('RET2025104567', 14, 14, 24, '2025-10-31 14:00:00', 'color_mismatch', 'Color different from image', 8, FALSE, 'store_credit', 7499.00, 'completed', 'soft_decline', 0.8800, '2025-10-31 14:01:00', 'soft_decline', 'ai', '2025-10-31 14:01:00', 1),
('RET2025115678', 15, 15, 24, '2025-11-15 12:00:00', 'size_issue', 'Size issue', 10, FALSE, 'exchange', 13499.00, 'completed', 'approve', 0.6500, '2025-11-15 12:01:00', 'approve', 'ai', '2025-11-15 12:01:00', 4);

-- -----------------------------------------------------------------------------
-- Table: return_conversations
-- Purpose: Chat conversation during return process
-- -----------------------------------------------------------------------------
CREATE TABLE return_conversations (
    conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    return_id INTEGER NOT NULL,
    message_sequence INTEGER NOT NULL,
    sender VARCHAR(20) NOT NULL,  -- 'user', 'ai', 'agent'
    message_text TEXT NOT NULL,
    message_type VARCHAR(50),  -- 'greeting', 'question', 'response', 'option_select', 'decision'
    options_presented TEXT,  -- JSON array of options if applicable
    option_selected VARCHAR(100),
    sentiment_detected VARCHAR(50),  -- 'positive', 'neutral', 'negative', 'frustrated'
    timestamp TIMESTAMP NOT NULL,
    FOREIGN KEY (return_id) REFERENCES returns(return_id)
);

-- Sample Conversations
INSERT INTO return_conversations (return_id, message_sequence, sender, message_text, message_type, options_presented, option_selected, sentiment_detected, timestamp) VALUES
-- Conversation for Priya's return (genuine)
(1, 1, 'ai', 'Hi Priya! 👋 I see you''d like to return the Floral Print Anarkali Kurta. I''m here to help make this easy for you. Could you share what didn''t work out?', 'greeting', '["Size didn''t fit", "Quality issue", "Color mismatch", "Different from image", "Other"]', NULL, NULL, '2026-01-22 10:30:00'),
(1, 2, 'user', 'Quality issue', 'option_select', NULL, 'Quality issue', 'neutral', '2026-01-22 10:30:15'),
(1, 3, 'ai', 'I understand - that''s frustrating! 😊 A few other customers mentioned similar feedback about this product. Could you tell me a bit more about what felt off with the quality?', 'question', NULL, NULL, NULL, '2026-01-22 10:30:20'),
(1, 4, 'user', 'The fabric feels thinner than my previous purchases of similar kurtas. Not as expected.', 'response', NULL, NULL, 'neutral', '2026-01-22 10:31:00'),

-- Conversation for Rahul's suspicious return
(3, 1, 'ai', 'Hi Rahul! 👋 I see you''d like to return the Designer Embroidered Lehenga Choli Set. Could you share what didn''t work out?', 'greeting', '["Size didn''t fit", "Quality issue", "Color mismatch", "Different from image", "Other"]', NULL, NULL, '2025-10-28 18:00:00'),
(3, 2, 'user', 'Quality issue', 'option_select', NULL, 'Quality issue', 'neutral', '2025-10-28 18:00:10'),
(3, 3, 'ai', 'I see. Could you describe the quality issue you experienced? This helps us improve our products.', 'question', NULL, NULL, NULL, '2025-10-28 18:00:15'),
(3, 4, 'user', 'Quality not good', 'response', NULL, NULL, 'neutral', '2025-10-28 18:00:30'),
(3, 5, 'ai', 'I noticed you recently gave this product a 5-star review mentioning excellent quality. Has something changed since then, or is there a specific issue you''d like to highlight?', 'question', NULL, NULL, NULL, '2025-10-28 18:00:35'),
(3, 6, 'user', 'I just don''t want it anymore', 'response', NULL, NULL, 'negative', '2025-10-28 18:01:00');

-- -----------------------------------------------------------------------------
-- Table: fraud_signals
-- Purpose: Individual fraud signals detected for each return
-- -----------------------------------------------------------------------------
CREATE TABLE fraud_signals (
    signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    return_id INTEGER NOT NULL,
    signal_type VARCHAR(100) NOT NULL,
    signal_category VARCHAR(50) NOT NULL,  -- 'user_history', 'product_data', 'cross_reference', 'browsing', 'timing', 'conversation'
    signal_weight VARCHAR(20) NOT NULL,  -- 'high', 'medium', 'low'
    signal_value TEXT NOT NULL,
    signal_score DECIMAL(5,4) NOT NULL,  -- Positive = genuine, Negative = fraud
    reasoning TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (return_id) REFERENCES returns(return_id)
);

-- Sample Fraud Signals for Priya's return (Genuine case)
INSERT INTO fraud_signals (return_id, signal_type, signal_category, signal_weight, signal_value, signal_score, reasoning) VALUES
(1, 'review_alignment', 'product_data', 'high', 'Return reason matches 203 other reviews mentioning thin fabric', 0.8500, 'User''s complaint about fabric quality aligns with common complaints from other customers'),
(1, 'user_return_rate', 'user_history', 'high', 'Return rate: 7.7% (12/156 orders)', 0.9000, 'Well below category average of 25%, indicates responsible return behavior'),
(1, 'return_timing', 'timing', 'high', 'Returned 4 days after delivery', 0.8000, 'Quick return suggests genuine issue discovered upon receipt'),
(1, 'account_age', 'user_history', 'high', 'Account age: 3.8 years', 0.9500, 'Long-term customer with established trust'),
(1, 'browsing_pattern', 'browsing', 'low', 'Spent 3 minutes on product, read 8 reviews, checked size chart', 0.7500, 'Deliberate purchase behavior indicates genuine intent'),
(1, 'self_consistency', 'cross_reference', 'medium', 'User praised fabric on 87% similar products', -0.3000, 'Slight inconsistency - usually satisfied with similar fabric'),
(1, 'repurchase_history', 'user_history', 'high', 'Repurchases after 80% of returns', 0.9000, 'Strong indicator of genuine customer behavior'),

-- Sample Fraud Signals for Rahul's return (Suspicious case)
(3, 'review_alignment', 'product_data', 'high', 'Product has 4.2 rating with 92% positive reviews', -0.8000, 'User''s quality complaint contradicts overwhelmingly positive reviews'),
(3, 'self_consistency', 'cross_reference', 'high', 'User gave THIS product 5 stars 2 days ago praising quality', -0.9500, 'Direct contradiction between review and return reason'),
(3, 'event_correlation', 'timing', 'medium', 'Diwali was 4 days before return request', -0.7000, 'High-value ethnic wear returned immediately after major festival'),
(3, 'return_timing', 'timing', 'high', 'Returned 6 days after delivery, Diwali was day 4', -0.6000, 'Timing suggests item was used for event'),
(3, 'browsing_pattern', 'browsing', 'low', 'Only 25 seconds on product page, no size chart or reviews viewed', -0.4000, 'Impulsive purchase pattern often associated with wardrobing'),
(3, 'user_return_rate', 'user_history', 'high', 'Return rate: 43.75% (14/32 orders)', -0.8500, 'Extremely high return rate, well above average'),
(3, 'response_quality', 'conversation', 'medium', 'Vague response: "Quality not good" without specifics', -0.5000, 'Generic complaint without details suggests fabricated reason'),
(3, 'similar_user_cluster', 'cross_reference', 'medium', '89% of users with this pattern confirmed fraudulent', -0.7500, 'Behavioral cluster strongly associated with fraud');

-- -----------------------------------------------------------------------------
-- Table: ai_decisions
-- Purpose: Complete AI decision records with reasoning
-- -----------------------------------------------------------------------------
CREATE TABLE ai_decisions (
    decision_id INTEGER PRIMARY KEY AUTOINCREMENT,
    return_id INTEGER NOT NULL,
    
    -- Decision
    decision VARCHAR(50) NOT NULL,  -- 'approve', 'soft_decline', 'escalate'
    confidence_score DECIMAL(5,4) NOT NULL,
    
    -- Scoring Breakdown
    total_positive_score DECIMAL(6,4) NOT NULL,
    total_negative_score DECIMAL(6,4) NOT NULL,
    net_score DECIMAL(6,4) NOT NULL,
    
    -- Dynamic Return Window
    recommended_future_window INTEGER,  -- Days for future purchases
    
    -- Reasoning
    primary_reasoning TEXT NOT NULL,
    full_reasoning_chain TEXT NOT NULL,  -- JSON with complete analysis
    
    -- Alternatives Offered (for soft_decline)
    alternatives_offered TEXT,  -- JSON array
    
    -- Processing Time
    processing_time_ms INTEGER,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (return_id) REFERENCES returns(return_id)
);

-- Sample AI Decisions
INSERT INTO ai_decisions (return_id, decision, confidence_score, total_positive_score, total_negative_score, net_score, recommended_future_window, primary_reasoning, full_reasoning_chain, alternatives_offered, processing_time_ms) VALUES
(1, 'approve', 0.8700, 4.5500, 0.3000, 4.2500, 30, 
'Priya is a trusted customer with 3.8 years of history and only 7.7% return rate. Her complaint about fabric quality aligns with 203 other customer reviews. Quick 4-day return timing and deliberate browsing behavior support genuine intent.',
'{"checks": [{"name": "review_alignment", "result": "PASS", "detail": "203 reviews mention thin fabric"}, {"name": "user_history", "result": "PASS", "detail": "7.7% return rate, repurchases after returns"}, {"name": "timing", "result": "PASS", "detail": "4 days - quick discovery"}, {"name": "browsing", "result": "PASS", "detail": "Deliberate purchase behavior"}, {"name": "self_consistency", "result": "MINOR_FLAG", "detail": "Usually satisfied with similar fabric"}], "conclusion": "High confidence genuine return"}',
NULL, 1850),

(3, 'soft_decline', 0.8500, 0.0000, 4.9500, -4.9500, 10,
'Multiple red flags detected: User gave this exact product 5 stars praising quality, then returned citing quality issues. Return timing aligns with post-Diwali wardrobing pattern. 43.75% return rate is extremely high.',
'{"checks": [{"name": "review_alignment", "result": "FAIL", "detail": "92% positive reviews contradict claim"}, {"name": "self_consistency", "result": "FAIL", "detail": "User''s own 5-star review contradicts return reason"}, {"name": "event_correlation", "result": "FAIL", "detail": "Diwali timing suggests wardrobing"}, {"name": "user_history", "result": "FAIL", "detail": "43.75% return rate"}, {"name": "browsing", "result": "FLAG", "detail": "Impulsive purchase pattern"}], "conclusion": "High confidence wardrobing attempt"}',
'["store_credit", "exchange_different_product"]', 2100),

(4, 'escalate', 0.9100, 0.0000, 5.2000, -5.2000, 7,
'Extremely suspicious pattern: High-value sherwani returned after wedding season with vague size complaint. User has 43.75% return rate with consistent event-correlated returns. Requires human review.',
'{"checks": [{"name": "pattern_match", "result": "FAIL", "detail": "Classic wardrobing pattern"}, {"name": "user_history", "result": "FAIL", "detail": "Serial returner with event correlation"}, {"name": "value_analysis", "result": "FAIL", "detail": "Only high-value occasion wear returned"}, {"name": "timing", "result": "FAIL", "detail": "Post-wedding return"}], "conclusion": "Escalate for manual review - clear fraud pattern"}',
NULL, 1950);

-- -----------------------------------------------------------------------------
-- Table: ai_decision_signals
-- Purpose: Link between decisions and signals considered
-- -----------------------------------------------------------------------------
CREATE TABLE ai_decision_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    decision_id INTEGER NOT NULL,
    signal_id INTEGER NOT NULL,
    weight_applied DECIMAL(5,4) NOT NULL,
    contribution_to_score DECIMAL(6,4) NOT NULL,
    FOREIGN KEY (decision_id) REFERENCES ai_decisions(decision_id),
    FOREIGN KEY (signal_id) REFERENCES fraud_signals(signal_id)
);

-- Link signals to decisions
INSERT INTO ai_decision_signals (decision_id, signal_id, weight_applied, contribution_to_score) VALUES
-- Priya's decision signals
(1, 1, 1.0000, 0.8500),
(1, 2, 1.0000, 0.9000),
(1, 3, 1.0000, 0.8000),
(1, 4, 1.0000, 0.9500),
(1, 5, 0.3000, 0.2250),
(1, 6, 0.7000, -0.2100),
(1, 7, 1.0000, 0.9000),

-- Rahul's decision signals
(2, 8, 1.0000, -0.8000),
(2, 9, 1.0000, -0.9500),
(2, 10, 0.7000, -0.4900),
(2, 11, 1.0000, -0.6000),
(2, 12, 0.3000, -0.1200),
(2, 13, 1.0000, -0.8500),
(2, 14, 0.7000, -0.3500),
(2, 15, 0.7000, -0.5250);

-- -----------------------------------------------------------------------------
-- Table: manual_reviews
-- Purpose: Manual review records for escalated cases
-- -----------------------------------------------------------------------------
CREATE TABLE manual_reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    return_id INTEGER NOT NULL,
    decision_id INTEGER,
    
    -- Reviewer Info
    reviewer_id VARCHAR(50) NOT NULL,
    reviewer_name VARCHAR(100),
    reviewer_role VARCHAR(50),  -- 'cs_agent', 'fraud_analyst', 'supervisor'
    
    -- Review Details
    review_started_at TIMESTAMP NOT NULL,
    review_completed_at TIMESTAMP,
    
    -- Decision
    manual_decision VARCHAR(50) NOT NULL,  -- 'approve', 'reject', 'partial_refund'
    decision_reason TEXT NOT NULL,
    
    -- AI Feedback
    ai_decision_correct BOOLEAN,  -- Was AI's recommendation correct?
    feedback_notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (return_id) REFERENCES returns(return_id),
    FOREIGN KEY (decision_id) REFERENCES ai_decisions(decision_id)
);

-- Sample Manual Reviews
INSERT INTO manual_reviews (return_id, decision_id, reviewer_id, reviewer_name, reviewer_role, review_started_at, review_completed_at, manual_decision, decision_reason, ai_decision_correct, feedback_notes) VALUES
(4, 3, 'CS001', 'Sneha Kapoor', 'fraud_analyst', '2025-11-21 09:30:00', '2025-11-21 10:00:00', 'reject', 
'Clear wardrobing pattern confirmed. User returned sherwani after wedding season. Previous review praising the product contradicts return reason. Pattern matches known fraud behavior.', 
TRUE, 'AI correctly identified fraud pattern. Recommend flagging this user for enhanced monitoring.'),

(5, NULL, 'CS002', 'Rahul Verma', 'fraud_analyst', '2025-10-31 10:00:00', '2025-10-31 11:00:00', 'reject',
'User attempted to return ₹35,999 bridal lehenga after Diwali. This is the second high-value ethnic wear return from this user in the same festival period. Clear wardrobing.',
TRUE, 'Pattern recognition was accurate. User shows classic festival wardrobing behavior.');

-- ============================================================================
-- SECTION 6: INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX idx_users_persona ON users(persona_type);
CREATE INDEX idx_users_city ON users(city);
CREATE INDEX idx_users_region ON users(region_id);

CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(order_status);

CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_order_items_status ON order_items(item_status);

CREATE INDEX idx_returns_user ON returns(user_id);
CREATE INDEX idx_returns_status ON returns(return_status);
CREATE INDEX idx_returns_ai_decision ON returns(ai_decision);

CREATE INDEX idx_browsing_sessions_user ON browsing_sessions(user_id);
CREATE INDEX idx_browsing_events_session ON browsing_events(session_id);
CREATE INDEX idx_browsing_events_user ON browsing_events(user_id);

CREATE INDEX idx_reviews_user ON reviews(user_id);
CREATE INDEX idx_reviews_product ON reviews(product_id);

CREATE INDEX idx_fraud_signals_return ON fraud_signals(return_id);
CREATE INDEX idx_fraud_signals_category ON fraud_signals(signal_category);

CREATE INDEX idx_trust_scores_user ON user_trust_scores(user_id);

-- ============================================================================
-- SECTION 7: VIEWS FOR ANALYTICS
-- ============================================================================

-- View: User return summary
CREATE VIEW vw_user_return_summary AS
SELECT 
    u.user_id,
    u.first_name || ' ' || u.last_name AS full_name,
    u.persona_type,
    u.lifetime_orders,
    u.lifetime_returns,
    CASE WHEN u.lifetime_orders > 0 
         THEN ROUND(CAST(u.lifetime_returns AS FLOAT) / u.lifetime_orders * 100, 2) 
         ELSE 0 END AS return_rate_pct,
    uts.trust_score,
    uts.return_window_days,
    rp.city,
    rp.tier,
    rp.avg_fraud_rate AS regional_fraud_rate
FROM users u
LEFT JOIN user_trust_scores uts ON u.user_id = uts.user_id
LEFT JOIN regional_patterns rp ON u.region_id = rp.region_id;

-- View: Return analysis dashboard
CREATE VIEW vw_return_analysis AS
SELECT 
    r.return_id,
    r.return_number,
    u.first_name || ' ' || u.last_name AS customer_name,
    u.persona_type,
    p.product_name,
    pc.category_name,
    oi.final_price AS item_value,
    r.return_reason,
    r.days_since_delivery,
    r.ai_decision,
    r.ai_confidence_score,
    r.final_decision,
    ec.event_name AS nearby_event,
    uts.trust_score AS user_trust_score
FROM returns r
JOIN users u ON r.user_id = u.user_id
JOIN order_items oi ON r.item_id = oi.item_id
JOIN products p ON oi.product_id = p.product_id
JOIN product_categories pc ON p.category_id = pc.category_id
LEFT JOIN events_calendar ec ON r.nearby_event_id = ec.event_id
LEFT JOIN user_trust_scores uts ON u.user_id = uts.user_id;

-- ============================================================================
-- SCHEMA COMPLETE
-- ============================================================================

-- Summary Statistics
SELECT 'Database Schema Created Successfully!' AS status;
SELECT 'Tables: 20' AS count;
SELECT 'Sample Users: 25' AS users;
SELECT 'Sample Products: 16' AS products;
SELECT 'Sample Orders: 15' AS orders;
SELECT 'Sample Returns: 7' AS returns;
SELECT 'Sample Reviews: 8' AS reviews;
SELECT 'Sample Browsing Sessions: 12' AS sessions;
SELECT 'Sample Events: 15' AS events;
SELECT 'Regional Patterns: 20 cities' AS regions;
